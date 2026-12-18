"""Deterministic detection of conference-register features.

The linter does not rewrite anything. It finds wording and structural habits
that the style guide asks a writer (or a model) to remove, so that a rewrite
can be checked before and after. It is deliberately conservative: matches are
reported with a severity, and profiles can relax or ignore rules for fields in
which a term is legitimate (for example "end-to-end" in computing journals).
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from .profiles import SEVERITIES, Profile, Term, get_profile, lexicon, resolve_settings

# Structural rules implemented in code; ids can be relaxed/ignored by profiles
# exactly like lexicon term ids.
STRUCTURAL_RULES: dict[str, tuple[str, str]] = {
    "contribution-list": ("error", "structure"),
    "contribution-bullets": ("error", "structure"),
    "roadmap": ("warning", "structure"),
    "run-in-heading": ("warning", "structure"),
    "main-text-bullets": ("info", "structure"),
    "colon-reveal": ("warning", "structure"),
    "rhetorical-question": ("info", "structure"),
    "exclamation": ("warning", "informal"),
    "em-dash": ("info", "punctuation"),
    "em-dash-density": ("warning", "punctuation"),
    "fragmented-sentences": ("info", "sentence"),
    "significant-without-statistics": ("warning", "claim"),
    "we-subject-density": ("info", "voice"),
    "method-as-agent": ("info", "voice"),
}


@dataclass
class Finding:
    rule: str
    category: str
    severity: str
    line: int
    column: int
    excerpt: str
    message: str
    suggestions: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Report:
    findings: list[Finding]
    stats: dict
    journal: str
    field: str
    voice: str

    def counts(self) -> dict[str, int]:
        out = {s: 0 for s in SEVERITIES}
        for f in self.findings:
            out[f.severity] += 1
        return out

    def to_dict(self) -> dict:
        return {
            "journal": self.journal,
            "field": self.field,
            "voice": self.voice,
            "counts": self.counts(),
            "stats": self.stats,
            "findings": [f.to_dict() for f in self.findings],
        }


# ------------------------------------------------------------------ masking

_MASK_PATTERNS = [
    re.compile(r"(?s)```.*?```"),                       # fenced code
    re.compile(r"`[^`\n]*`"),                            # inline code
    re.compile(r"(?s)\$\$.*?\$\$"),                      # display math
    re.compile(r"(?<!\\)\$[^$\n]*(?<!\\)\$"),            # inline math
    re.compile(r"\\(cite[a-zA-Z]*|ref|eqref|label|url|href|includegraphics|input|bibliography[a-z]*)\*?(\[[^\]]*\])*\{[^}]*\}"),
    re.compile(r"https?://\S+"),
    re.compile(r"(?s)<!--.*?-->"),                       # HTML comments
]
_LATEX_COMMENT = re.compile(r"(?m)(?<!\\)%.*$")
_LATEX_HINT = re.compile(r"\\(documentclass|begin\{|section\*?\{|subsection|cite|ref\{|label\{|textbf|emph)")


def _mask(text: str) -> str:
    """Blank out code, math, citations, URLs and comments, preserving offsets."""

    def blank(m: re.Match) -> str:
        return "".join("\n" if ch == "\n" else " " for ch in m.group(0))

    pats = list(_MASK_PATTERNS)
    if _LATEX_HINT.search(text):
        pats.append(_LATEX_COMMENT)
    for pat in pats:
        text = pat.sub(blank, text)
    return text


# --------------------------------------------------------------- sentences

_ABBREVIATIONS = (
    "e.g", "i.e", "et al", "Fig", "Figs", "Eq", "Eqs", "Ref", "Refs", "ca", "vs",
    "cf", "approx", "Dr", "Prof", "No", "Vol", "Sect", "Sec", "Tab", "resp", "Suppl",
    "etc", "Mr", "Ms", "St", "wt", "vol", "min", "max", "Ch", "pp",
)
_SENT_END = re.compile(r"[.!?](?=[\"')\]]*\s+[\"'(\[]?[A-Z0-9\\])|[.!?]\s*$|\n\s*\n")


@dataclass
class Sentence:
    start: int
    end: int
    text: str


def split_sentences(text: str) -> list[Sentence]:
    sentences: list[Sentence] = []
    start = 0
    for m in _SENT_END.finditer(text):
        end = m.end()
        candidate = text[start:end]
        stripped = candidate.rstrip()
        if stripped.endswith("."):
            last = re.search(r"([A-Za-z]+)\.$", stripped)
            if last and last.group(1) in {a.split(".")[-1] for a in _ABBREVIATIONS}:
                continue
            if re.search(r"\b[A-Z]\.$", stripped):  # initials such as "J."
                continue
        if candidate.strip():
            lead = len(candidate) - len(candidate.lstrip())
            sentences.append(Sentence(start + lead, end, candidate.strip()))
        start = end
    if text[start:].strip():
        lead = len(text[start:]) - len(text[start:].lstrip())
        sentences.append(Sentence(start + lead, len(text), text[start:].strip()))
    return sentences


def _dedupe(findings: list["Finding"]) -> list["Finding"]:
    """Keep one lexicon finding per position (the most severe)."""
    best: dict[tuple[int, int], Finding] = {}
    for f in findings:
        key = (f.line, f.column)
        cur = best.get(key)
        if cur is None or SEVERITIES.index(f.severity) > SEVERITIES.index(cur.severity):
            best[key] = f
    return list(best.values())


def _line_col(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    col = offset - (text.rfind("\n", 0, offset) + 1) + 1
    return line, col


def _excerpt(text: str, start: int, end: int, width: int = 40) -> str:
    a = max(0, start - width)
    b = min(len(text), end + width)
    s = text[a:b].replace("\n", " ")
    return ("..." if a > 0 else "") + s.strip() + ("..." if b < len(text) else "")


# ------------------------------------------------------------------ linter


class Linter:
    def __init__(
        self,
        journal: str | None = None,
        field: str | None = None,
        voice: str | None = None,
        min_severity: str = "info",
    ) -> None:
        self.journal: Profile = get_profile("journal", journal)
        self.field: Profile = get_profile("field", field)
        self.voice, _ = resolve_settings(self.journal, self.field, voice, None)
        self.min_severity = min_severity
        self.relax = set(self.journal.relax) | set(self.field.relax)
        self.ignore = set(self.journal.ignore) | set(self.field.ignore)
        self.strict = set(self.journal.strict) | set(self.field.strict)
        self._compiled: list[tuple[Term, list[re.Pattern]]] = []
        for term in lexicon():
            flags = 0 if term.case_sensitive else re.IGNORECASE
            self._compiled.append((term, [re.compile(p, flags) for p in term.patterns]))

    # -- severity adjustment -------------------------------------------------

    def _severity(self, rule: str, category: str, base: str) -> str | None:
        if rule in self.ignore or category in self.ignore:
            return None
        idx = SEVERITIES.index(base)
        if rule in self.relax or category in self.relax:
            idx -= 1
        if rule in self.strict or category in self.strict:
            idx += 1
        if idx < 0:
            return None
        idx = min(idx, len(SEVERITIES) - 1)
        sev = SEVERITIES[idx]
        if SEVERITIES.index(sev) < SEVERITIES.index(self.min_severity):
            return None
        return sev

    def _add(self, out, text, rule, category, base, start, end, message, suggestions=()):
        sev = self._severity(rule, category, base)
        if sev is None:
            return
        line, col = _line_col(text, start)
        out.append(
            Finding(rule, category, sev, line, col, _excerpt(text, start, end), message, list(suggestions))
        )

    # -- main entry ------------------------------------------------------------

    def lint(self, text: str) -> Report:
        masked = _mask(text)
        sentences = split_sentences(masked)
        out: list[Finding] = []
        self._lexicon(text, masked, sentences, out)
        out = _dedupe(out)
        self._structure(text, masked, sentences, out)
        out.sort(key=lambda f: (f.line, f.column, f.rule))
        words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", masked))
        we_sent = sum(1 for s in sentences if re.match(r"(?:[\"'(\[]\s*)?We\b", s.text))
        stats = {
            "words": words,
            "sentences": len(sentences),
            "mean_sentence_length": round(words / len(sentences), 1) if sentences else 0.0,
            "we_initial_sentence_ratio": round(we_sent / len(sentences), 2) if sentences else 0.0,
            "findings_per_100_words": round(100 * len(out) / words, 2) if words else 0.0,
        }
        return Report(out, stats, self.journal.id, self.field.id, self.voice)

    def _lexicon(self, text, masked, sentences, out):
        starts = {s.start for s in sentences}
        for term, pats in self._compiled:
            for pat in pats:
                for m in pat.finditer(masked):
                    if term.sentence_initial:
                        # Allow leading quotes/brackets/markup before the word.
                        pre = masked[: m.start()]
                        k = len(pre.rstrip(" \t*_\"'([")) if pre else 0
                        if m.start() not in starts and k not in starts and not any(
                            s.start <= m.start() <= s.start + 3 for s in sentences
                        ):
                            continue
                    if term.id == "soft-opener" and m.group(0).lower().startswith("significantly"):
                        continue  # handled by the statistics rule
                    self._add(
                        out, text, term.id, term.category, term.severity, m.start(), m.end(),
                        f"'{m.group(0).strip()}': {term.note}", term.alternatives,
                    )

    # -- structural rules ----------------------------------------------------

    def _structure(self, text, masked, sentences, out):
        lines = masked.split("\n")
        offsets = []
        pos = 0
        for ln in lines:
            offsets.append(pos)
            pos += len(ln) + 1

        # Section context: bullets are fine under Highlights / Key points etc.
        allowed_list_section = re.compile(
            r"highlights?|key points|key findings|graphical abstract|keywords|index terms|"
            r"in brief|etoc|toc|bigger picture|context ?& ?scale|reporting summary|references|"
            r"bibliography|acknowledg|author contributions|data availability|materials|reagents|"
            r"supplementary|checklist|revision notes|author checklist",
            re.I,
        )
        heading = re.compile(r"^\s*(#{1,6}\s+(.*)|\\(?:sub)*section\*?\{([^}]*)\}|([A-Z][A-Za-z &]{2,40}):?\s*$)")
        bullet = re.compile(r"^\s*(?:[-*\u2022\u25aa\u2023]|\d+[.)]|\([a-z0-9]+\)|\\item)\s+")
        contrib_intro = re.compile(
            r"\b(our|the) (main |key |primary |principal |major )?contributions? (of this (paper|work) )?(are|is|include)"
            r"|\bwe (make|offer|provide) the following (\w+ )?contributions"
            r"|\bcontributions? (are|is) (as follows|summari[sz]ed|threefold|twofold|fourfold)"
            r"|\bwe summari[sz]e our contributions"
            r"|\bour contributions?\s*:",
            re.I,
        )
        contrib_item = re.compile(
            r"^\s*(?:[-*\u2022]|\d+[.)]|\\item)\s+(\*\*[^*]+\*\*\s*[:.]?\s*)?"
            r"(We (propose|introduce|present|show|demonstrate|develop|design|release|provide|establish|achieve)"
            r"|A (novel|new) |Our )",
            re.I,
        )

        section = ""
        prev_blank = True
        for i, ln in enumerate(lines):
            raw_line = text.split("\n")[i] if i < len(text.split("\n")) else ln
            h = heading.match(raw_line)
            if h and (h.group(2) or h.group(3) or (h.group(4) and prev_blank)):
                section = (h.group(2) or h.group(3) or h.group(4) or "").strip()
            in_allowed = bool(allowed_list_section.search(section))
            off = offsets[i]

            if bullet.match(raw_line) and not in_allowed:
                if contrib_item.match(raw_line):
                    self._add(out, text, "contribution-bullets", "structure", "error", off, off + len(ln),
                              "Bulleted contribution statement. Journals expect the aim and principal findings "
                              "in continuous prose at the end of the Introduction.",
                              ["Merge the items into one closing paragraph: aim, approach, principal finding."])
                else:
                    self._add(out, text, "main-text-bullets", "structure", "info", off, off + len(ln),
                              "Bullet list in the main text. Most journals expect continuous prose outside "
                              "Highlights, Key points or Methods lists.",
                              ["Convert to prose unless the journal or section explicitly uses lists."])

            m = re.match(r"^\s*(\*\*[^*\n]{2,80}?\*\*|__[^_\n]{2,80}?__|\\textbf\{[^}]{2,80}\}|\\paragraph\{[^}]{2,80}\}|\*[^*\n]{2,60}?\*)\s*[.:]?\s+\S", raw_line)
            if m and prev_blank and not bullet.match(raw_line):
                self._add(out, text, "run-in-heading", "structure", "warning", off, off + m.end(1),
                          "Bold or italic run-in label used as a paragraph headline (conference style).",
                          ["Remove the label and open the paragraph with a topic sentence."])
            prev_blank = not raw_line.strip()

        for m in contrib_intro.finditer(masked):
            self._add(out, text, "contribution-list", "structure", "error", m.start(), m.end(),
                      "Explicit contribution list. Journals in most fields state the aim and findings in prose "
                      "without enumerating 'contributions'.",
                      ["Here we ...", "In this study, the effect of X on Y was examined ...",
                       "This work examines ..."])

        for m in re.finditer(
            r"\b(the )?(rest|remainder) of (this|the) (paper|article|manuscript|work) is (organi[sz]ed|structured|arranged)"
            r"|\bthis (paper|article) is (organi[sz]ed|structured) as follows",
            masked, re.I,
        ):
            self._add(out, text, "roadmap", "structure", "warning", m.start(), m.end(),
                      "Paper roadmap paragraph; uncommon in science journals outside computing and engineering.",
                      ["(delete)"])

        for m in re.finditer(
            r"\b(the (answer|key|catch|idea|insight|trick|takeaway|upshot|punchline|result)|our (answer|insight|key idea|solution)"
            r"|in short|bottom line|tl;?dr|the short answer)\s*(is)?\s*:",
            masked, re.I,
        ):
            self._add(out, text, "colon-reveal", "structure", "warning", m.start(), m.end(),
                      "Colon reveal used for dramatic effect.",
                      ["State the finding in a full sentence with its basis."])

        # Sentence-level rules
        short_run: list[Sentence] = []
        for s in sentences:
            body = s.text
            if body.endswith("?") and not body.lstrip().startswith(("#", "\\")):
                self._add(out, text, "rhetorical-question", "structure", "info", s.start, s.end,
                          "Question in the main text; journals usually state the research question declaratively.",
                          ["The question addressed here is whether ...", "It remains unclear whether ..."])
            nwords = len(re.findall(r"\w+", body))
            if 0 < nwords <= 8 and not re.match(r"\s*(#|\\|\*\*)", body):
                short_run.append(s)
            else:
                if len(short_run) >= 3:
                    self._add(out, text, "fragmented-sentences", "sentence", "info",
                              short_run[0].start, short_run[-1].end,
                              f"{len(short_run)} consecutive very short sentences; conference prose often uses "
                              "punchy fragments where journals state the causal link.",
                              ["Combine them with because, whereas, which, so that, although."])
                short_run = []

            if re.search(r"\bsignifican(t|tly|ce)\b", body, re.I) and not re.search(
                r"\b[pP]\s*[<>=≤≥]|\b[pP][- ]?values?\b|statistic|confidence interval|\bCI\b|ANOVA|t-test|\bt\s*=|"
                r"χ2|chi-squared|Wilcoxon|Mann|Kruskal|Fisher|Bonferroni|FDR|q\s*<|\bn\s*=|two-sided|one-sided|"
                r"test(ed)?\b|\u00b1|s\.d\.|s\.e\.m\.|SEM\b|SD\b|significance level|alpha|α|not significant",
                body,
            ):
                m = re.search(r"\bsignifican(t|tly|ce)\b", body, re.I)
                st = s.start + m.start()
                self._add(out, text, "significant-without-statistics", "claim", "warning", st, st + len(m.group(0)),
                          "'significant' without a statistical test in the sentence. Journals reserve it for "
                          "statistical significance.",
                          ["substantial", "marked", "appreciable", "(give the value)",
                           "(report the test and P value)"])

            if re.match(r"\s*(Our|The proposed|This) (method|model|approach|framework|system|algorithm|pipeline)\b"
                        r".{0,40}\b(learns?|understands?|knows?|thinks?|discovers?|empowers?|enables? (users|researchers|us))\b",
                        body, re.I):
                self._add(out, text, "method-as-agent", "voice", "info", s.start, s.end,
                          "Method described as an agent with intentions.",
                          ["(make the result or measured quantity the subject)"])
        if len(short_run) >= 3:
            self._add(out, text, "fragmented-sentences", "sentence", "info", short_run[0].start, short_run[-1].end,
                      f"{len(short_run)} consecutive very short sentences.",
                      ["Combine them with explicit causal or conditional links."])

        for m in re.finditer(r"!(?!\[)(?=\s|$)", masked):
            self._add(out, text, "exclamation", "informal", "warning", m.start(), m.end(),
                      "Exclamation mark in scientific prose.", ["."])

        dashes = list(re.finditer(r"\u2014|(?<!-)---(?!-)|(?<=\s)--(?=\s)", masked))
        for d in dashes:
            self._add(out, text, "em-dash", "punctuation", "info", d.start(), d.end(),
                      "Em dash. Frequent em-dash asides are characteristic of conference and LLM prose.",
                      ["( ... )", ", which ...", "(split into two sentences)"])
        words = len(re.findall(r"\w+", masked)) or 1
        if dashes and len(dashes) / words * 1000 > 6:
            self._add(out, text, "em-dash-density", "punctuation", "warning", dashes[0].start(), dashes[0].end(),
                      f"{len(dashes)} em dashes in {words} words ({len(dashes) / words * 1000:.1f} per 1000 words).",
                      ["Keep em dashes for ranges or rare asides; use commas, parentheses or subordinate clauses."])

        if sentences:
            ratio = sum(1 for s in sentences if re.match(r"(?:[\"'(\[]\s*)?We\b", s.text)) / len(sentences)
            limit = {"active": 0.45, "balanced": 0.3, "passive": 0.12}[self.voice]
            if ratio > limit and len(sentences) >= 5:
                base = "warning" if self.voice == "passive" else "info"
                self._add(out, text, "we-subject-density", "voice", base, sentences[0].start, sentences[0].end,
                          f"{ratio:.0%} of sentences begin with 'We' (target voice: {self.voice}, guideline "
                          f"<= {limit:.0%}). Make results and phenomena the subject where natural.",
                          ["The yield increased ...", "Figure 2 shows ...", "X was attributed to ..."])


def lint_text(
    text: str,
    journal: str | None = None,
    field: str | None = None,
    voice: str | None = None,
    min_severity: str = "info",
) -> Report:
    return Linter(journal, field, voice, min_severity).lint(text)


def format_report(report: Report, path: str = "<text>") -> str:
    lines = []
    for f in report.findings:
        sug = f" -> {', '.join(f.suggestions[:3])}" if f.suggestions else ""
        lines.append(f"{path}:{f.line}:{f.column}: {f.severity} [{f.rule}] {f.message}{sug}\n    | {f.excerpt}")
    c = report.counts()
    st = report.stats
    lines.append(
        f"\n{path}: {c['error']} error(s), {c['warning']} warning(s), {c['info']} info "
        f"| {st['words']} words, {st['sentences']} sentences, mean {st['mean_sentence_length']} words/sentence, "
        f"'We'-initial {st['we_initial_sentence_ratio']:.0%} "
        f"| profile: journal={report.journal}, field={report.field}, voice={report.voice}"
    )
    return "\n".join(lines)
