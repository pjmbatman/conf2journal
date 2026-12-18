"""Writing-quality checks that apply in every register (the "quality" family).

These checks concern the basic craft of scientific writing rather than the
difference between conference and journal style: connection between paragraphs
and sections, repetition and redundancy, consistency of terms, abbreviations,
spelling and units, clarity of reference, and the order of figure citations.
They are heuristics: findings are prompts for revision, and the LLM review
rubric covers what cannot be measured reliably.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict

from .doc import Document, WORD, content_words, parse, stem
from .lint import Adjuster, Collector, Finding
from .profiles import get_profile, resolve_settings

QUALITY_RULES: dict[str, tuple[str, str]] = {
    "paragraph-disconnect": ("info", "cohesion"),
    "section-disconnect": ("info", "cohesion"),
    "repeated-phrase": ("info", "redundancy"),
    "near-duplicate-sentence": ("warning", "redundancy"),
    "repeated-opener": ("info", "redundancy"),
    "word-echo": ("info", "redundancy"),
    "undefined-abbreviation": ("info", "consistency"),
    "abbreviation-redefined": ("warning", "consistency"),
    "abbreviation-late-definition": ("warning", "consistency"),
    "abbreviation-unused": ("info", "consistency"),
    "mixed-spelling": ("warning", "consistency"),
    "spelling-target": ("info", "consistency"),
    "variant-forms": ("info", "consistency"),
    "unit-format-mixed": ("info", "consistency"),
    "long-sentence": ("info", "clarity"),
    "bare-demonstrative": ("info", "clarity"),
    "figure-order": ("info", "references"),
}

TRANSITIONS = re.compile(
    r"^(However|In addition|Additionally|Furthermore|Moreover|In contrast|By contrast|Conversely|Similarly|Likewise|"
    r"Consequently|Therefore|Thus|Hence|Accordingly|As a result|To (test|examine|determine|investigate|assess|evaluate|"
    r"confirm|understand|address|clarify|identify|quantify|explore)|Next|Finally|First|Second|Third|Then|Subsequently|"
    r"Despite|Although|Because|Since|Given|On the other hand|Nevertheless|Nonetheless|Taken together|Overall|In summary|"
    r"These|This|Such|The (above|same|latter|former|results?|observations?|data|findings)|Here|In this|Building on|"
    r"Following|After|Before|Beyond|Notably|Importantly|In particular|Specifically|For example|For instance|To this end|"
    r"With|Under|At|In the)\b"
)
CONNECTIVES = re.compile(
    r"\b(because|since|owing to|due to|as a result|therefore|thus|hence|consequently|accordingly|which|whereas|"
    r"while|although|though|despite|however|provided that|unless|if|so that|such that|in contrast|by contrast|"
    r"whereby|thereby|in turn|indicating|suggesting|implying|leading to|resulting in)\b",
    re.I,
)

# American / British spelling pairs (American first).
SPELLING_PAIRS = [
    ("analyze", "analyse"), ("analyzed", "analysed"), ("analyzing", "analysing"), ("color", "colour"),
    ("behavior", "behaviour"), ("modeling", "modelling"), ("modeled", "modelled"), ("labeled", "labelled"),
    ("labeling", "labelling"), ("center", "centre"), ("fiber", "fibre"), ("liter", "litre"), ("meter", "metre"),
    ("sulfur", "sulphur"), ("aluminum", "aluminium"), ("catalyze", "catalyse"), ("catalyzed", "catalysed"),
    ("characterize", "characterise"), ("characterized", "characterised"), ("characterization", "characterisation"),
    ("optimize", "optimise"), ("optimized", "optimised"), ("optimization", "optimisation"),
    ("stabilize", "stabilise"), ("stabilized", "stabilised"), ("stabilization", "stabilisation"),
    ("polymerization", "polymerisation"), ("crystallization", "crystallisation"), ("ionization", "ionisation"),
    ("organization", "organisation"), ("normalized", "normalised"), ("normalization", "normalisation"),
    ("utilize", "utilise"), ("utilized", "utilised"), ("synthesize", "synthesise"), ("synthesized", "synthesised"),
    ("hydrolyze", "hydrolyse"), ("electrolyze", "electrolyse"), ("favorable", "favourable"), ("vapor", "vapour"),
    ("gray", "grey"), ("tumor", "tumour"), ("estrogen", "oestrogen"), ("anemia", "anaemia"), ("program", "programme"),
    ("defense", "defence"), ("license", "licence"), ("artifact", "artefact"), ("cesium", "caesium"),
]
VARIANT_GROUPS = [
    ("dataset", "data set", "data-set"), ("in situ", "in-situ"), ("ex situ", "ex-situ"),
    ("cross-linking", "crosslinking", "cross linking"), ("nanoparticle", "nano-particle"), ("pre-treatment", "pretreatment"),
    ("x-ray", "x ray"), ("lifetime", "life-time", "life time"), ("well-defined", "well defined"),
    ("state of the art", "state-of-the-art"), ("on-line", "online"), ("non-linear", "nonlinear"),
    ("time scale", "timescale", "time-scale"), ("first-principles", "first principles"),
]
METHODS_SECTION = re.compile(
    r"method|experimental|materials|procedure|protocol|synthes[ie]s of|preparation|characteri[sz]ation techniques|"
    r"instrument|statistical analys|data (collection|analysis|availability)|reagents|key resources|"
    r"supplementary|ethic|acknowledg|contribution|funding|declaration|competing|reference", re.I)


def _in_methods(b) -> bool:
    return bool(METHODS_SECTION.search(f"{b.top_section} || {b.section}"))


# Summaries that restate the main text by design: repeating a sentence of the
# abstract (or of a significance statement) in the body is not redundancy.
SUMMARY_SECTION = re.compile(
    r"abstract|summary|broader context|significance|highlights|synopsis|in brief|etoc|toc entry", re.I)

# Back matter: grant and programme names are proper nouns and keep their own spelling.
BACK_MATTER_SECTION = re.compile(
    r"acknowledg|funding|financial support|author contributions?|contributions|declaration|competing|"
    r"conflicts? of interest|references|bibliography", re.I)


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def _in_summary(b) -> bool:
    return bool(SUMMARY_SECTION.search(f"{b.top_section} || {b.section}"))


COMMON_ACRONYMS = {
    "DNA", "RNA", "mRNA", "PCR", "UV", "IR", "NMR", "pH", "USA", "UK", "EU", "CPU", "GPU", "SI", "AI", "ID", "OK",
    "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII", "ATP", "ADP", "NADH", "NADPH", "TV", "PDF", "HTML",
    "LaTeX", "ORCID", "DOI", "URL", "AC", "DC", "CI", "SD", "SEM", "IQR", "OR", "HR", "RR", "ANOVA", "CEO", "NA", "N/A",
    "GHz", "MHz", "kHz", "Hz", "eV", "keV", "MeV", "TEM", "XRD",
}


class QualityChecker:
    def __init__(self, journal: str | None = None, field: str | None = None, voice: str | None = None,
                 spelling: str | None = None, min_severity: str = "info") -> None:
        self.journal = get_profile("journal", journal)
        self.field = get_profile("field", field)
        self.voice, self.spelling = resolve_settings(self.journal, self.field, voice, spelling)
        self.adj = Adjuster(self.journal, self.field, min_severity)

    def check(self, text: str, doc: Document | None = None) -> tuple[list[Finding], dict]:
        doc = doc or parse(text)
        col = Collector(text, self.adj, "quality")
        metrics: dict = {}
        self._cohesion(doc, col, metrics)
        self._redundancy(doc, col, metrics)
        self._abbreviations(doc, col)
        self._consistency(doc, col)
        self._clarity(doc, col, metrics)
        self._figures(doc, col)
        metrics.update(self._evidence_metrics(doc))
        return sorted(col.findings, key=lambda f: (f.line, f.column, f.rule)), metrics

    # --------------------------------------------------------------- cohesion

    def _cohesion(self, doc: Document, col: Collector, metrics: dict) -> None:
        overlaps = []
        prev = None
        prev_section = None
        for b in doc.blocks:
            if b.kind == "heading":
                prev_section = b.text
                continue
            if b.kind != "paragraph" or not b.sentences:
                continue
            words = {stem(w) for w in content_words(doc.masked[b.start:b.end])}
            if prev is not None and prev[1] == b.section and len(words) >= 8 and len(prev[2]) >= 8:
                first = {stem(w) for w in content_words(b.sentences[0].text)}
                ov = len(first & prev[2]) / max(1, len(first))
                overlaps.append(ov)
                if ov == 0 and not TRANSITIONS.match(b.sentences[0].text.lstrip("*_ ")):
                    col.add("paragraph-disconnect", "cohesion", "info", b.sentences[0].start, b.sentences[0].end,
                            "This paragraph's first sentence shares no key term with the previous paragraph and has no "
                            "transition. Readers cannot see how it follows from what came before.",
                            ["Open with a sentence that links to the previous point (topic continuity or a logical connective)."])
            prev = (b, b.section, words)
            prev_section = None
        metrics["adjacent_paragraph_overlap"] = round(sum(overlaps) / len(overlaps), 2) if overlaps else None

        # Section-level: first paragraph of a section vs the previous section's text
        sections: list[tuple[str, int, set]] = []
        for b in doc.blocks:
            if b.kind == "heading":
                sections.append((b.text if not _in_methods(b) else "Methods: " + b.text, b.start, set()))
            elif b.kind == "paragraph" and sections:
                sections[-1][2].update(stem(w) for w in content_words(doc.masked[b.start:b.end]))
        for (prev_t, _, prev_words), (t, start, words) in zip(sections, sections[1:]):
            if re.search(r"abstract|highlight|keyword|reference|acknowledg|method|experimental|materials|supplementary|"
                         r"availability|contribution|declaration|funding", t + prev_t, re.I):
                continue
            if len(prev_words) >= 15 and len(words) >= 15:
                j = len(prev_words & words) / len(prev_words | words)
                if j < 0.03:
                    col.add("section-disconnect", "cohesion", "info", start, start + len(t),
                            f"Section '{t}' shares almost no vocabulary with the preceding section '{prev_t}'. Check "
                            "that it opens by linking to the question or result that motivates it.",
                            ["Open the section with its purpose in relation to the previous section or the study aim."])

    # ------------------------------------------------------------- redundancy

    def _redundancy(self, doc: Document, col: Collector, metrics: dict) -> None:
        sents = doc.sentences
        # repeated n-grams (n=4) across different sentences
        grams: dict[tuple, list] = defaultdict(list)
        for s in sents:
            toks = [w.lower() for w in WORD.findall(s.text)]
            seen = set()
            for i in range(len(toks) - 3):
                g = tuple(toks[i:i + 4])
                if g in seen or sum(1 for w in g if w not in _STOP_SMALL) < 2:
                    continue
                if any(w in ("figure", "fig", "table", "eq", "section", "supplementary") for w in g):
                    continue
                seen.add(g)
                grams[g].append(s)
        repeated = {g: ss for g, ss in grams.items() if len(ss) >= 3}
        # keep maximal phrases only (drop 4-grams contained in an already reported longer chain)
        reported = 0
        for g, ss in sorted(repeated.items(), key=lambda kv: -len(kv[1])):
            if reported >= 10:
                break
            col.add("repeated-phrase", "redundancy", "info", ss[1].start, ss[1].end,
                    f"The phrase '{' '.join(g)}' occurs in {len(ss)} sentences. Repeated phrasing makes the text "
                    "read as formulaic; vary it or remove the repetition.", ["(rephrase or merge)"])
            reported += 1
        words_total = sum(len(WORD.findall(s.text)) for s in sents) or 1
        metrics["repeated_4grams_per_1000_words"] = round(1000 * len(repeated) / words_total, 2)

        # near-duplicate sentences
        skip = {id(s) for b in doc.blocks if b.kind in ("paragraph", "item") and (_in_methods(b) or _in_summary(b))
                for s in b.sentences}
        sets = [(s, {stem(w) for w in content_words(s.text)}) for s in sents if id(s) not in skip]
        sets = [(s, w) for s, w in sets if len(w) >= 6]
        for i in range(len(sets)):
            for k in range(i + 1, len(sets)):
                a, b = sets[i][1], sets[k][1]
                jac = len(a & b) / len(a | b)
                contain = len(a & b) / min(len(a), len(b))
                if jac >= 0.7 or (contain >= 0.85 and min(len(a), len(b)) >= 5):
                    # Parallel sentences that report different values ("lowers the range from
                    # 18.7-fold to 3.3-fold" / "from 11.4-fold to 6.9-fold") are not repetitions.
                    na, nb = _numbers(sets[i][0].text), _numbers(sets[k][0].text)
                    if na and nb and not (na & nb):
                        continue
                    col.add("near-duplicate-sentence", "redundancy", "warning", sets[k][0].start, sets[k][0].end,
                            f"Nearly repeats an earlier sentence (overlap {max(jac, contain):.0%}): '{sets[i][0].text[:80]}...'",
                            ["Delete the repetition or refer back to the earlier statement."])

        # repeated sentence openers within a paragraph
        for b in doc.blocks:
            if b.kind != "paragraph":
                continue
            run = []
            for s in b.sentences + [None]:
                first = WORD.findall(s.text)[:1] if s else None
                key = first[0].lower() if first else None
                if run and key == run[-1][0]:
                    run.append((key, s))
                    continue
                if len(run) >= 3 and run[0][0] not in ("the", "a", "an"):
                    col.add("repeated-opener", "redundancy", "info", run[0][1].start, run[-1][1].end,
                            f"{len(run)} consecutive sentences begin with '{run[0][0].capitalize()}'.",
                            ["Vary the sentence openings, e.g. by making the result or the condition the subject."])
                run = [(key, s)] if key else []

        # word echo: same content word (>=6 letters) three times within a 2-sentence window
        for b in doc.blocks:
            if b.kind != "paragraph":
                continue
            ss = b.sentences
            for i in range(len(ss) - 1):
                window = [w.lower() for w in WORD.findall(ss[i].text + " " + ss[i + 1].text)]
                c = Counter(w for w in window if len(w) >= 6 and w not in _STOP_SMALL and not w.isupper())
                for w, n in c.items():
                    if n >= 4:
                        col.add("word-echo", "redundancy", "info", ss[i].start, ss[i + 1].end,
                                f"'{w}' appears {n} times in two consecutive sentences.",
                                ["Use a pronoun, merge the sentences, or remove the repetition (keep technical terms consistent)."])
                        break

    # ---------------------------------------------------------- abbreviations

    def _abbreviations(self, doc: Document, col: Collector) -> None:
        prose = [(b.start, doc.masked[b.start:b.end]) for b in doc.blocks if b.kind in ("paragraph", "item")]
        methods_spans = [(b.start, b.end) for b in doc.blocks if b.kind in ("paragraph", "item") and _in_methods(b)]
        abstract_spans = [(b.start, b.end) for b in doc.blocks if b.kind in ("paragraph", "item")
                          and re.search(r"abstract|summary", f"{b.top_section} {b.section}", re.I)]
        in_spans = lambda p, spans: any(a <= p < e for a, e in spans)
        definitions: dict[str, list[int]] = defaultdict(list)
        uses: dict[str, list[int]] = defaultdict(list)
        acro = re.compile(r"\b([A-Z][A-Za-z]*[A-Z][A-Za-z0-9]*|[A-Z]{2,}[0-9]*)s?\b")
        define = re.compile(r"(?<=[A-Za-z,] )\(([A-Z][A-Za-z0-9\-]*[A-Z][A-Za-z0-9\-]*s?|[A-Z]{2,}s?)\)(?![\w(])")
        for base, txt in prose:
            for m in define.finditer(txt):
                key = m.group(1).rstrip("s") if m.group(1).endswith("s") and m.group(1)[:-1].isupper() else m.group(1)
                definitions[key].append(base + m.start())
            for m in acro.finditer(txt):
                tok = m.group(1)
                if len(tok) < 2 or tok in COMMON_ACRONYMS or re.fullmatch(r"[IVXLC]+", tok):
                    continue
                if re.fullmatch(r"([A-Z][a-z]?\d*){1,4}", tok) and any(ch.isdigit() for ch in tok):
                    continue  # chemical formulas such as LiF, TiO2 with digits
                # skip chemical formulas made only of element symbols (e.g. LiF, NaCl, MoS)
                if re.fullmatch(r"([A-Z][a-z]?){1,4}", tok) and _looks_like_formula(tok):
                    continue
                uses[tok].append(base + m.start())
        for tok, pos in uses.items():
            if tok in definitions:
                first_def = min(definitions[tok])
                before = [p for p in pos if p < first_def - 1 and not _inside_parens_at(doc.masked, p)]
                if before:
                    col.add("abbreviation-late-definition", "consistency", "warning", before[0], before[0] + len(tok),
                            f"'{tok}' is used before it is defined.", ["Define it at its first use."])
            elif len(tok) >= 2 and tok.isupper() and not any(ch.isdigit() for ch in tok) and \
                    not all(in_spans(p, methods_spans) for p in pos):
                pos = [p for p in pos if not in_spans(p, methods_spans)]
                col.add("undefined-abbreviation", "consistency", "info", pos[0], pos[0] + len(tok),
                        f"Abbreviation '{tok}' is not defined in this text.",
                        ["Spell it out at first use, followed by the abbreviation in parentheses (if not defined earlier in the manuscript)."])
        for tok, defs in definitions.items():
            plain = tok.replace("-", "").isupper() and not any(ch.isdigit() for ch in tok)
            main_defs = [d for d in defs if not in_spans(d, abstract_spans)]
            if len(main_defs) > 1 and plain:
                defs = main_defs
                col.add("abbreviation-redefined", "consistency", "warning", defs[1], defs[1] + len(tok) + 2,
                        f"'{tok}' is defined more than once.", ["Define it once, at first use (abstract and main text may each define it)."])
            n_uses = len([p for p in uses.get(tok, []) if not any(abs(p - d) <= 2 for d in defs)])
            if n_uses == 0 and plain:
                col.add("abbreviation-unused", "consistency", "info", defs[0], defs[0] + len(tok) + 2,
                        f"'{tok}' is defined but not used again in this text.",
                        ["Omit the abbreviation and use the full term."])

    # ------------------------------------------------------------ consistency

    def _consistency(self, doc: Document, col: Collector) -> None:
        prose = " ".join(doc.masked[b.start:b.end] for b in doc.blocks if b.kind != "heading")
        lower = prose.lower()
        # Spelling is checked on ordinary words only: back matter (grant names) and
        # capitalised words inside a sentence (proper nouns such as 'Development
        # Program', 'Center for ...') keep the spelling of their owners.
        spell_blocks = [b for b in doc.blocks if b.kind != "heading"
                        and not BACK_MATTER_SECTION.search(f"{b.top_section} || {b.section}")]

        def common_uses(word):
            pat = re.compile(r"\b" + word + r"(s|d)?\b", re.I)
            out = []
            for b in spell_blocks:
                text = doc.masked[b.start:b.end]
                for m in pat.finditer(text):
                    before = text[:m.start()].rstrip(" \"'(\u201c\u2018")
                    if m.group(0)[0].isupper() and before and before[-1] not in ".!?:":
                        continue  # capitalised mid-sentence: proper noun
                    out.append(b.start + m.start())
            return out

        def first_pos(word):
            uses = common_uses(word)
            if uses:
                return uses[0]
            m = re.search(r"\b" + re.escape(word) + r"\b", doc.masked, re.I)
            return m.start() if m else 0

        us_found, uk_found = [], []
        for us, uk in SPELLING_PAIRS:
            has_us = bool(common_uses(us))
            has_uk = bool(common_uses(uk))
            if has_us:
                us_found.append(us)
            if has_uk:
                uk_found.append(uk)
            if has_us and has_uk:
                p = first_pos(uk)
                col.add("mixed-spelling", "consistency", "warning", p, p + len(uk),
                        f"Both '{us}' and '{uk}' occur. Use one spelling convention consistently.", [us, uk])
        if self.spelling == "american" and uk_found:
            p = first_pos(uk_found[0])
            col.add("spelling-target", "consistency", "info", p, p + len(uk_found[0]),
                    f"British spelling ({', '.join(uk_found[:4])}) but the target uses American spelling.", [])
        if self.spelling == "british" and us_found and not uk_found:
            p = first_pos(us_found[0])
            col.add("spelling-target", "consistency", "info", p, p + len(us_found[0]),
                    f"American spelling ({', '.join(us_found[:4])}) but the target uses British (Oxford) spelling; "
                    "-ize forms are acceptable in Oxford spelling.", [])

        for group in VARIANT_GROUPS:
            present = [v for v in group if re.search(r"\b" + re.escape(v) + r"s?\b", lower)]
            if len(present) > 1:
                p = first_pos(present[1])
                col.add("variant-forms", "consistency", "info", p, p + len(present[1]),
                        f"Variant forms used: {', '.join(repr(v) for v in present)}. Choose one.", list(present))
        fig_forms = {f for f in re.findall(r"\b(Figure|Fig\.|Figs\.|fig\.)\s*S?\d", prose)}
        if "Figure" in fig_forms and fig_forms & {"Fig.", "fig."}:
            p = first_pos("Fig")
            col.add("variant-forms", "consistency", "info", p, p + 4,
                    "Both 'Figure' and 'Fig.' are used for figure citations; follow the journal's style consistently.",
                    ["Figure", "Fig."])
        slash = re.search(r"\b\d[\d.]*\s?(mAh|mA|W|Wh|mol|g|A|S|J)\s?/\s?(g|cm2|cm\^?2|kg|L|m2|mg|h|s)\b", prose)
        neg = re.search(r"\b\d[\d.]*\s?(mAh|mA|W|Wh|mol|g|A|S|J)\s(g|cm|kg|L|m|mg|h|s)(\^?\{?[−-]\d\}?|[−-]\d|⁻\S)", prose)
        if slash and neg:
            p = first_pos(slash.group(0))
            col.add("unit-format-mixed", "consistency", "info", p, p + len(slash.group(0)),
                    "Unit notation is mixed (solidus 'mAh/g' and negative exponents 'mAh g−1'). Use one form, as the journal specifies.",
                    ["mAh g−1"])

    # ---------------------------------------------------------------- clarity

    def _clarity(self, doc: Document, col: Collector, metrics: dict) -> None:
        lengths = []
        for s in doc.sentences:
            n = len(WORD.findall(s.text))
            lengths.append(n)
            if n > 45:
                col.add("long-sentence", "clarity", "warning" if n > 65 else "info", s.start, s.end,
                        f"Sentence of {n} words. Long sentences are hard to follow; journal style does not require them.",
                        ["Split it at a clause boundary, keeping the causal link explicit."])
            m = re.match(r"(This|These|That|Those)\s+(is|was|are|were|shows?|showed|suggests?|indicates?|means?|"
                         r"leads?|led|results?|resulted|can|could|may|might|allows?|enables?|demonstrates?|confirms?|"
                         r"implies|implied|highlights?|explains?|makes?|made|provides?|reflects?|has|have|had)\b", s.text)
            if m:
                col.add("bare-demonstrative", "clarity", "info", s.start, s.start + len(m.group(0)),
                        f"'{m.group(1)}' without a noun: the reader must infer what it refers to.",
                        [f"{m.group(1)} result ...", f"{m.group(1)} increase ...", f"{m.group(1)} observation ..."])
        if lengths:
            mean = sum(lengths) / len(lengths)
            var = sum((x - mean) ** 2 for x in lengths) / len(lengths)
            metrics["sentence_length_sd"] = round(var ** 0.5, 1)
            metrics["long_sentence_share"] = round(sum(1 for x in lengths if x > 45) / len(lengths), 2)
        conn = sum(len(CONNECTIVES.findall(s.text)) for s in doc.sentences)
        metrics["connectives_per_sentence"] = round(conn / len(doc.sentences), 2) if doc.sentences else 0.0

    # ---------------------------------------------------------------- figures

    def _figures(self, doc: Document, col: Collector) -> None:
        for kind, pat in (("Figure", r"\b(?:Figure|Fig\.|Figs\.)\s*(\d+)"), ("Table", r"\bTables?\s*(\d+)")):
            seen: list[int] = []
            for m in re.finditer(pat, doc.text):
                n = int(m.group(1))
                if n in seen:
                    continue
                if seen and n < max(seen) and n not in seen:
                    col.add("figure-order", "references", "info", m.start(), m.end(),
                            f"{kind} {n} is first cited after {kind} {max(seen)}. Journals number figures and tables "
                            "in the order of first citation.", [f"Renumber or reorder the {kind.lower()}s."])
                seen.append(n)

    # ---------------------------------------------------------- evidence stats

    def _evidence_metrics(self, doc: Document) -> dict:
        prose = " ".join(s.text for s in doc.sentences)
        values = re.findall(r"\b\d+(?:\.\d+)?\s?(?:%|[a-zA-Zµμ°Ω]{1,4}\b)", prose)
        with_unc = re.findall(r"\d\s?(?:±|\+/-|\\pm)\s?\d|\b(?:SD|s\.d\.|SEM|s\.e\.m\.)\b|\d+%\s?(?:CI|confidence interval)|\bn\s?=\s?\d", prose)
        return {"quantities": len(values), "uncertainty_ratio": round(len(with_unc) / len(values), 2) if values else None}


_STOP_SMALL = frozenset("the a an of in on at to for and or with by from as is are was were be been this that these "
                        "those it its which we our their than then also can may".split())
_ELEMENTS = set(
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb "
    "Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg "
    "Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu".split())


def _looks_like_formula(tok: str) -> bool:
    parts = re.findall(r"[A-Z][a-z]?", tok)
    return "".join(parts) == tok and all(p in _ELEMENTS for p in parts) and len(parts) >= 2 and any(len(p) == 2 for p in parts)


def _inside_parens_at(text: str, pos: int) -> bool:
    return text.rfind("(", max(0, pos - 3), pos) != -1


def check_quality(text: str, journal: str | None = None, field: str | None = None, voice: str | None = None,
                  spelling: str | None = None, min_severity: str = "info") -> tuple[list[Finding], dict]:
    return QualityChecker(journal, field, voice, spelling, min_severity).check(text)
