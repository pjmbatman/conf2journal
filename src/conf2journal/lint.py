"""Deterministic checks for conference-register features (the "register" family).

Lexicon matches come from ``data/lexicon.toml``; structural rules are
implemented here. Writing-quality checks independent of register live in
``quality.py`` and source/output comparisons in ``integrity.py``. All of them
produce ``Finding`` objects and use the same profile-based severity adjustment.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from .doc import Document, excerpt, line_col, parse
from .profiles import SEVERITIES, Profile, Term, get_profile, kept_features, lexicon, resolve_settings

# Structural rules implemented in code: id -> (default severity, category).
STRUCTURAL_RULES: dict[str, tuple[str, str]] = {
    "contribution-list": ("error", "structure"),
    "contribution-bullets": ("error", "structure"),
    "roadmap": ("warning", "structure"),
    "run-in-heading": ("warning", "slide-formatting"),
    "main-text-bullets": ("info", "slide-formatting"),
    "colon-reveal": ("warning", "punctuation"),
    "rhetorical-question": ("info", "punctuation"),
    "exclamation": ("warning", "punctuation"),
    "em-dash": ("info", "punctuation"),
    "em-dash-density": ("warning", "punctuation"),
    "fragmented-sentences": ("info", "sentence"),
    "one-sentence-paragraph": ("info", "sentence"),
    "significant-without-statistics": ("info", "claim"),
    "we-subject-density": ("info", "voice"),
    "method-as-agent": ("info", "voice"),
    "pitch-opening": ("warning", "structure"),
    "related-work-section": ("info", "headings"),
    "conference-section-name": ("warning", "headings"),
    "heading-question": ("warning", "headings"),
    "heading-rhetorical": ("warning", "headings"),
    "title-style": ("warning", "headings"),
    "heading-title-case": ("info", "headings"),
    "present-tense-narration": ("warning", "tense"),
    "contrast-template-density": ("warning", "rhetorical-template"),
}

# Verbs that narrate the authors' own procedures or observations.
NARRATION_VERBS = (
    "use|train|evaluate|find|observe|measure|prepare|synthesi[sz]e|compare|set|perform|apply|obtain|see|run|conduct|"
    "test|fix|select|collect|follow|adopt|employ|compute|calculate|analy[sz]e|investigate|examine|construct|design|"
    "build|implement|record|vary|fabricate|anneal|deposit|incubate|treat|stain|isolate|sequence|simulate|fit|sample|"
    "randomi[sz]e|recruit|assess|estimate|report|note|notice|identify|characteri[sz]e|quantify|monitor|determine"
)
WE_PRESENT = re.compile(rf"\bwe (?:also |then |first |further |additionally |next |now |again )?(?:{NARRATION_VERBS})s?\b", re.I)
WE_PAST = re.compile(r"\bwe (?:also |then |first |further |additionally |next |subsequently )?(?:[a-z]+ed|found|ran|set|chose|made|took|saw|built|wrote|sought|kept|held|gave|got|undertook)\b", re.I)
NARRATION_SECTIONS = re.compile(
    r"result|method|experiment|material|procedure|protocol|synthesis|characteri[sz]ation|evaluation|setup|"
    r"implementation|stud(y|ies) design|participants|statistical|measurement|data collection", re.I)
SMALL_WORDS = {"a", "an", "the", "and", "or", "but", "nor", "of", "in", "on", "at", "to", "for", "by", "with", "from",
               "as", "via", "vs", "versus", "into", "onto", "per", "upon", "than", "under", "over", "between", "during"}
CONTRAST_TEMPLATES = {"not-x-but-y", "not-just", "not-only-but-also"}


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
    family: str = "register"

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


class Adjuster:
    """Severity adjustment from journal and field profiles."""

    def __init__(self, journal: Profile, field: Profile, min_severity: str = "info") -> None:
        self.relax = set(journal.relax) | set(field.relax)
        self.ignore = set(journal.ignore) | set(field.ignore)
        kept = kept_features(journal, field)
        if kept:
            from .catalog import catalog  # local import: catalog imports nothing from lint
            for fid in kept:
                self.ignore |= set(catalog().features[fid].lint_ids)
        self.strict = set(journal.strict) | set(field.strict)
        self.min_severity = min_severity

    def severity(self, rule: str, category: str, base: str) -> str | None:
        if rule in self.ignore or category in self.ignore:
            return None
        idx = SEVERITIES.index(base)
        if rule in self.relax or category in self.relax:
            idx -= 1
        if rule in self.strict or category in self.strict:
            idx += 1
        if idx < 0:
            return None
        sev = SEVERITIES[min(idx, len(SEVERITIES) - 1)]
        if SEVERITIES.index(sev) < SEVERITIES.index(self.min_severity):
            return None
        return sev


class Collector:
    def __init__(self, text: str, adjuster: Adjuster, family: str) -> None:
        self.text = text
        self.adj = adjuster
        self.family = family
        self.findings: list[Finding] = []

    def add(self, rule, category, base, start, end, message, suggestions=()):
        sev = self.adj.severity(rule, category, base)
        if sev is None:
            return
        line, col = line_col(self.text, start)
        self.findings.append(Finding(rule, category, sev, line, col, excerpt(self.text, start, end), message,
                                     list(suggestions), self.family))


def _dedupe(findings: list[Finding]) -> list[Finding]:
    """Keep one lexicon finding per position (the most severe)."""
    best: dict[tuple[int, int], Finding] = {}
    for f in findings:
        key = (f.line, f.column)
        cur = best.get(key)
        if cur is None or SEVERITIES.index(f.severity) > SEVERITIES.index(cur.severity):
            best[key] = f
    return list(best.values())


ALLOWED_LIST_SECTION = re.compile(
    r"highlights?|key points|key findings|graphical abstract|keywords|index terms|in brief|etoc|toc|"
    r"bigger picture|context ?& ?scale|reporting summary|references|bibliography|acknowledg|author contributions|"
    r"data availability|materials|reagents|key resources|supplementary|checklist|revision notes|author checklist|"
    r"declaration|funding|abbreviations|nomenclature",
    re.I,
)
BACK_MATTER = re.compile(
    r"(?:^|\|\| )[\W\d]*(references|bibliography|acknowledg\w*|author contributions?|contributions|funding|competing interests|"
    r"conflicts? of interest|declaration\w*|data availability|code availability|ethics\w*)\b", re.I | re.M)
CONFERENCE_SECTIONS = re.compile(
    r"^\s*(?:\d+(?:\.\d+)*\.?\s+)?(experiments|experimental results|experimental setup|evaluation|our (approach|method)|"
    r"proposed (method|approach|framework)|the proposed \w+|method|approach|preliminaries|problem (formulation|setup|statement|setting)|"
    r"broader impacts?( statement)?|ethics statement|reproducibility statement|impact statement|limitations and future work|"
    r"ablations?( studies| study)?|analysis|main results|setup|implementation details)\s*$",
    re.I,
)
RELATED_WORK = re.compile(r"^\s*(?:\d+(?:\.\d+)*\.?\s+)?(related work|prior work|background and related work|related literature)\s*$", re.I)
RHETORICAL_HEADING = re.compile(
    r"\b(all you need|is all|meets?|strikes back|revisited|the good, the bad|unleash|unlock|demystif|"
    r"made (easy|simple)|in the wild|for free|done right|matters?|the devil|secret|recipe|magic|"
    r"putting it (all )?together|a closer look|deep dive|lessons learned|what('s| is) next|beyond|towards?|"
    r"why (does|do|is|it)|how (does|do|to|far|well)|when (does|do))\b",
    re.I,
)


class Linter:
    def __init__(self, journal: str | None = None, field: str | None = None, voice: str | None = None,
                 min_severity: str = "info") -> None:
        self.journal: Profile = get_profile("journal", journal)
        self.field: Profile = get_profile("field", field)
        self.voice, _ = resolve_settings(self.journal, self.field, voice, None)
        self.adj = Adjuster(self.journal, self.field, min_severity)
        self._compiled: list[tuple[Term, list[re.Pattern]]] = []
        for term in lexicon():
            flags = 0 if term.case_sensitive else re.IGNORECASE
            self._compiled.append((term, [re.compile(p, flags) for p in term.patterns]))

    def lint(self, text: str, doc: Document | None = None) -> Report:
        doc = doc or parse(text)
        col = Collector(text, self.adj, "register")
        self._lexicon(doc, col)
        col.findings = _dedupe(col.findings)
        self._contrast_density(doc, col)
        self._structure(doc, col)
        self._headings(doc, col)
        findings = sorted(col.findings, key=lambda f: (f.line, f.column, f.rule))
        return Report(findings, register_stats(doc), self.journal.id, self.field.id, self.voice)

    # ---------------------------------------------------------------- lexicon

    def _lexicon(self, doc: Document, col: Collector) -> None:
        sents = doc.sentences
        starts = {s.start for s in sents}
        # Lexicon terms apply to prose: paragraphs and list items, not headings.
        spans = [(b.start, b.end) for b in doc.blocks if b.kind in ("paragraph", "item")
                 and not BACK_MATTER.search(f"{b.top_section} || {b.section}")]
        for term, pats in self._compiled:
            for start, end in spans:
                region = doc.masked[start:end]
                for pat in pats:
                    for m in pat.finditer(region):
                        pos = start + m.start()
                        if term.sentence_initial:
                            pre = doc.masked[:pos]
                            k = len(pre.rstrip(" \t*_\"'([")) if pre else 0
                            if pos not in starts and k not in starts and not any(
                                s.start <= pos <= s.start + 3 and not re.search(r"\w", doc.masked[s.start:pos])
                                for s in sents
                            ):
                                continue
                        if term.id == "soft-opener" and m.group(0).lower().startswith("significantly"):
                            continue
                        col.add(term.id, term.category, term.severity, pos, start + m.end(),
                                f"'{m.group(0).strip()}': {term.note}", term.alternatives)

    def _contrast_density(self, doc: Document, col: Collector) -> None:
        spans = [(b.start, b.end) for b in doc.blocks if b.kind in ("paragraph", "item")
                 and not BACK_MATTER.search(f"{b.top_section} || {b.section}")]
        hits: list[tuple[int, int]] = []
        for term, pats in self._compiled:
            if term.id not in CONTRAST_TEMPLATES:
                continue
            for start, end in spans:
                region = doc.masked[start:end]
                for pat in pats:
                    hits.extend((start + m.start(), start + m.end()) for m in pat.finditer(region))
        hits = sorted(set(hits))
        words = len(re.findall(r"\w+", " ".join(doc.masked[a:b] for a, b in spans))) or 1
        rate = len(hits) / words * 1000
        # Human prose of both registers: about 0.25 per 1000 words (corpus study).
        if len(hits) >= 2 and rate > 1.5:
            col.add("contrast-template-density", "rhetorical-template", "warning", hits[0][0], hits[0][1],
                    f"{len(hits)} contrast or amplification templates (not X but Y, not just, not only ... but also) "
                    f"in {words} words ({rate:.1f} per 1000 words; human conference and journal prose: about 0.25). "
                    "Repeated antithesis is an LLM habit.",
                    ["Keep at most one, for a real contrast; state the other claims directly."])

    # -------------------------------------------------------------- structure

    def _structure(self, doc: Document, col: Collector) -> None:
        text, masked = doc.text, doc.masked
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
            r"(We (propose|introduce|present|show|demonstrate|develop|design|release|provide|establish|achieve|conduct)"
            r"|A (novel|new) |Our )",
            re.I,
        )
        run_in = re.compile(r"^\s*(\*\*[^*\n]{2,80}?\*\*|__[^_\n]{2,80}?__|\\textbf\{[^}]{2,80}\}|\\paragraph\{[^}]{2,80}\}|\*[^*\n]{2,60}?\*)\s*[.:]?\s+\S")

        # A list run belongs to a contribution list if one of its items is a contribution statement or the
        # paragraph before it announces the contributions.
        contrib_runs: set[int] = set()
        run: list = []
        prev_par = None
        for b in doc.blocks + [None]:
            if b is not None and b.kind == "item":
                run.append(b)
                continue
            if run and (any(contrib_item.match(x.text) for x in run)
                        or (prev_par is not None and contrib_intro.search(doc.masked[prev_par.start:prev_par.end]))):
                contrib_runs |= {id(x) for x in run}
            run = []
            if b is not None and b.kind == "paragraph":
                prev_par = b
        for b in doc.blocks:
            if b.kind == "item" and not ALLOWED_LIST_SECTION.search(b.section):
                if id(b) in contrib_runs:
                    col.add("contribution-bullets", "structure", "error", b.start, b.end,
                            "Bulleted contribution statement. Journals expect the aim and principal findings in "
                            "continuous prose at the end of the Introduction.",
                            ["Merge the items into one closing paragraph: aim, approach, principal finding."])
                else:
                    col.add("main-text-bullets", "slide-formatting", "info", b.start, b.end,
                            "Bullet list in the main text. Most journals expect continuous prose outside Highlights, "
                            "Key points or Methods lists.", ["Convert to prose unless the section explicitly uses lists."])
            if b.kind == "paragraph":
                m = run_in.match(b.text)
                if m:
                    col.add("run-in-heading", "slide-formatting", "warning", b.start, b.start + m.end(1),
                            "Bold or italic run-in label used as a paragraph headline (conference style).",
                            ["Remove the label and open the paragraph with a topic sentence."])
                if (len(b.sentences) == 1 and len(re.findall(r"\w+", b.sentences[0].text)) >= 4
                        and not ALLOWED_LIST_SECTION.search(b.section) and not b.text.lstrip().startswith(("\\", "|", "!", "<"))):
                    col.add("one-sentence-paragraph", "sentence", "info", b.start, b.end,
                            "One-sentence paragraph. Journal paragraphs develop one point from a topic sentence "
                            "through evidence to interpretation.", ["Merge it with the paragraph it belongs to."])

        for m in contrib_intro.finditer(masked):
            col.add("contribution-list", "structure", "error", m.start(), m.end(),
                    "Explicit contribution list. Journals in most fields state the aim and findings in prose "
                    "without enumerating 'contributions'.",
                    ["Here we ...", "In this study, the effect of X on Y was examined ...", "This work examines ..."])

        for m in re.finditer(
            r"\b(the )?(rest|remainder) of (this|the) (paper|article|manuscript|work) is (organi[sz]ed|structured|arranged)"
            r"|\bthis (paper|article) is (organi[sz]ed|structured) as follows",
            masked, re.I,
        ):
            col.add("roadmap", "structure", "warning", m.start(), m.end(),
                    "Paper roadmap paragraph; uncommon in science journals outside computing and engineering.",
                    ["(delete)"])

        for m in re.finditer(
            r"\b(the (answer|key|catch|idea|insight|trick|takeaway|upshot|punchline|result)|our (answer|insight|key idea|solution)"
            r"|in short|bottom line|tl;?dr|the short answer)\s*(is)?\s*:",
            masked, re.I,
        ):
            col.add("colon-reveal", "punctuation", "warning", m.start(), m.end(),
                    "Colon reveal used for dramatic effect.", ["State the finding in a full sentence with its basis."])

        # Introduction opening
        intro_pars = [b for b in doc.paragraphs if re.search(r"introduction", b.top_section or b.section, re.I)]
        if intro_pars and intro_pars[0].sentences:
            first = intro_pars[0].sentences[0]
            if re.match(r"(In this (paper|work|study|article)|We |Our |This (paper|work) )", first.text):
                col.add("pitch-opening", "structure", "warning", first.start, first.end,
                        "The Introduction opens with the paper's own claim. Journal introductions open with the "
                        "broad, referenced context and narrow to the gap.",
                        ["Start with the general context of the problem, with references."])

        # Sentence-level rules
        for b in doc.blocks:
            if b.kind not in ("paragraph", "item"):
                continue
            short_run: list = []
            for s in b.sentences + [None]:
                if s is not None:
                    body = s.text
                    if body.endswith("?"):
                        col.add("rhetorical-question", "punctuation", "info", s.start, s.end,
                                "Question in the main text; journals usually state the research question declaratively.",
                                ["The question addressed here is whether ...", "It remains unclear whether ..."])
                    if re.search(r"\bsignifican(t|tly|ce)\b", body, re.I) and not re.search(
                        r"\b[pP]\s*[<>=≤≥]|\b[pP][- ]?values?\b|statistic|confidence interval|\bCI\b|ANOVA|t-test|\bt\s*=|"
                        r"χ2|chi-squared|Wilcoxon|Mann|Kruskal|Fisher|Bonferroni|FDR|q\s*<|\bn\s*=|two-sided|one-sided|"
                        r"test(ed)?\b|\u00b1|s\.d\.|s\.e\.m\.|SEM\b|SD\b|significance level|alpha|α|not significant",
                        body,
                    ):
                        m = re.search(r"\bsignifican(t|tly|ce)\b", body, re.I)
                        st = s.start + m.start()
                        col.add("significant-without-statistics", "claim", "info", st, st + len(m.group(0)),
                                "'significant' without a statistical test in the sentence. Journals reserve it for "
                                "statistical significance.",
                                ["substantial", "marked", "appreciable", "(give the value)", "(report the test and P value)"])
                    if re.match(r"\s*(Our|The proposed|This) (method|model|approach|framework|system|algorithm|pipeline)\b"
                                r".{0,40}\b(learns?|understands?|knows?|thinks?|discovers?|empowers?|enables? (users|researchers|us))\b",
                                body, re.I):
                        col.add("method-as-agent", "voice", "info", s.start, s.end,
                                "Method described as an agent with intentions.",
                                ["(make the result or measured quantity the subject)"])
                    nwords = len(re.findall(r"\w+", body))
                    if 0 < nwords <= 8:
                        short_run.append(s)
                        continue
                if len(short_run) >= 3:
                    col.add("fragmented-sentences", "sentence", "info", short_run[0].start, short_run[-1].end,
                            f"{len(short_run)} consecutive very short sentences; conference prose often uses punchy "
                            "fragments where journals state the causal link.",
                            ["Combine them with because, whereas, which, so that, although."])
                short_run = []

        for m in re.finditer(r"!(?!\[)(?=\s|$)", masked):
            if any(b.start <= m.start() < b.end for b in doc.blocks if b.kind != "heading"):
                col.add("exclamation", "punctuation", "warning", m.start(), m.end(),
                        "Exclamation mark in scientific prose.", ["."])

        dashes = [d for d in re.finditer(r"\u2014|(?<!-)---(?!-)|(?<=\s)--(?=\s)", masked)
                  if any(b.start <= d.start() < b.end for b in doc.blocks if b.kind != "heading")]
        for d in dashes:
            col.add("em-dash", "punctuation", "info", d.start(), d.end(),
                    "Em dash. Frequent em-dash asides are characteristic of conference and LLM prose.",
                    ["( ... )", ", which ...", "(split into two sentences)"])
        words = len(re.findall(r"\w+", masked)) or 1
        if dashes and len(dashes) / words * 1000 > 6:
            col.add("em-dash-density", "punctuation", "warning", dashes[0].start(), dashes[0].end(),
                    f"{len(dashes)} em dashes in {words} words ({len(dashes) / words * 1000:.1f} per 1000 words).",
                    ["Keep em dashes for rare asides; use commas, parentheses or subordinate clauses."])

        sents = doc.sentences
        if len(sents) >= 5:
            ratio = sum(1 for s in sents if re.match(r"(?:[\"'(\[]\s*)?We\b", s.text)) / len(sents)
            limit = {"active": 0.45, "balanced": 0.3, "passive": 0.12}[self.voice]
            if ratio > limit:
                base = "warning" if self.voice == "passive" else "info"
                col.add("we-subject-density", "voice", base, sents[0].start, sents[0].end,
                        f"{ratio:.0%} of sentences begin with 'We' (target voice: {self.voice}, guideline <= {limit:.0%}). "
                        "Make results and phenomena the subject where natural.",
                        ["The yield increased ...", "Figure 2 shows ...", "X was attributed to ..."])

        self._tense(doc, col)

    def _tense(self, doc: Document, col: Collector) -> None:
        by_section: dict[str, list] = {}
        for b in doc.blocks:
            if b.kind in ("paragraph", "item"):
                names = f"{b.top_section} {b.section}"
                if NARRATION_SECTIONS.search(names) and not re.search(r"discussion|conclusion", names, re.I):
                    by_section.setdefault(b.section or b.top_section, []).extend(b.sentences)
        for sec, sents in by_section.items():
            present = [s for s in sents if WE_PRESENT.search(s.text)]
            n_present = sum(len(WE_PRESENT.findall(s.text)) for s in sents)
            past = sum(len(WE_PAST.findall(s.text)) + len(re.findall(r"\b(was|were)\b", s.text)) for s in sents)
            if n_present >= 3 and n_present > past:
                first = present[0]
                m = WE_PRESENT.search(first.text)
                col.add("present-tense-narration", "tense", "warning", first.start + m.start(), first.start + m.end(),
                        f"'{sec.strip()}' narrates the authors' procedures in the present tense ({n_present} instances "
                        f"such as '{m.group(0)}', {past} in the past). Journals report what was done and observed in the "
                        "past tense (corpus: 63% of verbs after 'we' are past tense in journal articles, 6% in conference papers).",
                        ["We trained ... / The model was trained ...", "We found that ...", "The samples were annealed ..."])

    # --------------------------------------------------------------- headings

    def _headings(self, doc: Document, col: Collector) -> None:
        heads = doc.headings
        if not heads:
            return
        title_levels = [h for h in heads if h.level <= 1]
        title = heads[0] if heads[0].level == 0 or (title_levels and heads[0] is title_levels[0] and
                                                     not re.match(r"(\d+\.?\s*)?(abstract|introduction)", heads[0].text, re.I)
                                                     and heads[0].level == min(h.level for h in heads)
                                                     and sum(1 for h in heads if h.level == heads[0].level) == 1) else None
        for h in heads:
            t = re.sub(r"[*_`]", "", h.text).strip()
            if h is title:
                if re.match(r"^[A-Z][A-Za-z0-9-]*[A-Z][A-Za-z0-9-]*\s*:", t) or RHETORICAL_HEADING.search(t) or t.endswith(("?", "!")):
                    col.add("title-style", "headings", "warning", h.start, h.end,
                            "Conference-style title (acronym or brand name before a colon, or a catchy or rhetorical "
                            "phrase). Journal titles describe the subject or the finding.",
                            ["Describe the system and the finding, e.g. 'In situ formation of a LiF-rich interphase "
                             "stabilizes lithium-metal anodes'."])
                continue
            if RELATED_WORK.match(t):
                col.add("related-work-section", "headings", "info", h.start, h.end,
                        "Separate Related Work section. In natural- and life-science journals prior work is integrated "
                        "into the Introduction and Discussion.", ["Move the material into the Introduction and Discussion."])
            elif CONFERENCE_SECTIONS.match(t):
                col.add("conference-section-name", "headings", "warning", h.start, h.end,
                        f"Section name typical of conference papers ('{t}'). Use the section structure of the target journal.",
                        ["Results and discussion", "Results", "Methods", "Experimental section", "Materials and methods"])
            words = [w for w in re.findall(r"[A-Za-z][A-Za-z'-]*", re.sub(r"^\s*[\dIVX.]+\s+", "", t))]
            content = [w for w in words[1:] if w.lower() not in SMALL_WORDS and not w.isupper()
                       and not re.search(r"[A-Z].*[A-Z]|\d", w)]
            if len(words) >= 3 and len(content) >= 2 and all(w[0].isupper() for w in content) and not t.isupper():
                col.add("heading-title-case", "headings", "info", h.start, h.end,
                        f"Title Case heading ('{t}'). Most science journals use sentence case for headings "
                        "(corpus: Title Case in 69% of conference headings, 17% of journal headings).",
                        [_sentence_case(t)])
            if t.endswith("?"):
                col.add("heading-question", "headings", "warning", h.start, h.end,
                        "Question as a heading. Journal headings are descriptive or state the finding.",
                        ["(descriptive noun phrase, e.g. 'Origin of the improved stability')"])
            elif RHETORICAL_HEADING.search(t) or re.search(r"[!:]\s*$", t):
                col.add("heading-rhetorical", "headings", "warning", h.start, h.end,
                        f"Rhetorical or catchy heading ('{t}'). Journal headings are descriptive or state the finding "
                        "plainly.", ["(descriptive noun phrase or plain declarative finding)"])


def _sentence_case(t: str) -> str:
    """Lower-case capitalised ordinary words after the first; keep acronyms, formulae and names with digits."""
    out = []
    for i, w in enumerate(t.split(" ")):
        if i > 0 and re.fullmatch(r"[A-Z][a-z'-]+[,:;]?", w):
            w = w[0].lower() + w[1:]
        out.append(w)
    return " ".join(out)


def register_stats(doc: Document) -> dict:
    sents = doc.sentences
    words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", " ".join(s.text for s in sents)))
    we = sum(1 for s in sents if re.match(r"(?:[\"'(\[]\s*)?We\b", s.text))
    we_any = sum(1 for s in sents if re.search(r"\bwe\b", s.text, re.I))
    we_present = sum(len(WE_PRESENT.findall(s.text)) for s in sents)
    we_past = sum(len(WE_PAST.findall(s.text)) for s in sents)
    short = sum(1 for s in sents if 0 < len(re.findall(r"\w+", s.text)) < 10)
    par_words = [len(re.findall(r"\w+", b.text)) for b in doc.paragraphs]
    return {
        "words": words,
        "sentences": len(sents),
        "paragraphs": len(doc.paragraphs),
        "mean_sentence_length": round(words / len(sents), 1) if sents else 0.0,
        "we_initial_sentence_ratio": round(we / len(sents), 2) if sents else 0.0,
        "we_sentence_share": round(we_any / len(sents), 2) if sents else 0.0,
        "we_past_share": round(we_past / (we_past + we_present), 2) if (we_past + we_present) else None,
        "short_sentence_share": round(short / len(sents), 2) if sents else 0.0,
        "mean_paragraph_words": round(sum(par_words) / len(par_words), 1) if par_words else 0.0,
    }


def lint_text(text: str, journal: str | None = None, field: str | None = None, voice: str | None = None,
              min_severity: str = "info") -> Report:
    return Linter(journal, field, voice, min_severity).lint(text)


def format_findings(findings: list[Finding], path: str = "<text>") -> list[str]:
    lines = []
    for f in findings:
        sug = f" -> {', '.join(f.suggestions[:3])}" if f.suggestions else ""
        lines.append(f"{path}:{f.line}:{f.column}: {f.severity} [{f.rule}] {f.message}{sug}\n    | {f.excerpt}")
    return lines


def format_report(report: Report, path: str = "<text>") -> str:
    lines = format_findings(report.findings, path)
    c = report.counts()
    st = report.stats
    lines.append(
        f"\n{path}: {c['error']} error(s), {c['warning']} warning(s), {c['info']} info "
        f"| {st['words']} words, {st['sentences']} sentences, mean {st['mean_sentence_length']} words/sentence, "
        f"'We'-initial {st['we_initial_sentence_ratio']:.0%} "
        f"| profile: journal={report.journal}, field={report.field}, voice={report.voice}"
    )
    return "\n".join(lines)


# Backwards-compatible re-exports
from .doc import split_sentences  # noqa: E402,F401
