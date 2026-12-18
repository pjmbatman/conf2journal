"""The feature catalogue: what distinguishes conference from journal register,
what basic writing quality requires, and how each feature is checked.

The catalogue (``data/features.toml``) is the hub of the harness:
- the rules given to the model are generated from it (``rules_markdown``);
- every deterministic finding is mapped to a feature (``feature_for_finding``),
  so check results are reported per feature (``scorecard``);
- features that cannot be checked deterministically carry a question for the
  LLM reviewer (``review_prompt``).
"""

from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache

from .profiles import read_text

FAMILY_TITLES = {
    "register": "Register: conference style versus journal style",
    "quality": "Writing quality (applies in every register)",
    "integrity": "Integrity invariants",
}


@dataclass(frozen=True)
class Dimension:
    id: str
    family: str
    title: str
    title_ko: str
    summary: str


@dataclass(frozen=True)
class Feature:
    id: str
    dimension: str
    title: str
    title_ko: str
    conference: str
    journal: str
    rule: str
    examples: tuple[tuple[str, str], ...] = ()
    variation: str = ""
    evidence: str = ""
    checks: tuple[str, ...] = ()
    judge: str = ""
    modes: tuple[str, ...] = ("draft", "rewrite")
    family: str = ""

    def applies(self, mode: str) -> bool:
        return mode in self.modes

    @property
    def lint_ids(self) -> tuple[str, ...]:
        return tuple(c.split(":", 1)[1] for c in self.checks if c.startswith("lint:"))

    @property
    def integrity_ids(self) -> tuple[str, ...]:
        return tuple(c.split(":", 1)[1] for c in self.checks if c.startswith("integrity:"))

    @property
    def metrics(self) -> tuple[str, ...]:
        return tuple(c.split(":", 1)[1] for c in self.checks if c.startswith("metric:"))


@dataclass
class Catalog:
    dimensions: dict[str, Dimension]
    features: dict[str, Feature]
    _index: dict[str, list[str]] = field(default_factory=dict)

    def by_dimension(self, family: str | None = None) -> list[tuple[Dimension, list[Feature]]]:
        out = []
        for d in self.dimensions.values():
            if family and d.family != family:
                continue
            out.append((d, [f for f in self.features.values() if f.dimension == d.id]))
        return out


INTEGRITY_GROUPS = {
    "numbers": ("number-missing", "number-added", "number-repeated"),
    "citations": ("citation-missing", "citation-added", "citation-repeated"),
    "crossrefs": ("crossref-missing", "crossref-added", "latex-key-changed"),
    "placeholders": ("placeholder",),
}


@lru_cache(maxsize=1)
def catalog() -> Catalog:
    raw = tomllib.loads(read_text("features.toml"))
    dims = {d["id"]: Dimension(d["id"], d["family"], d["title"], d.get("title_ko", ""), d["summary"])
            for d in raw["dimension"]}
    feats = {}
    for f in raw["feature"]:
        feats[f["id"]] = Feature(
            id=f["id"], dimension=f["dimension"], title=f["title"], title_ko=f.get("title_ko", ""),
            conference=f.get("conference", ""), journal=f.get("journal", ""), rule=f["rule"],
            examples=tuple(tuple(e) for e in f.get("examples", ())), variation=f.get("variation", ""),
            evidence=f.get("evidence", ""), checks=tuple(f.get("checks", ())), judge=f.get("judge", ""),
            modes=tuple(f.get("modes", ("draft", "rewrite"))), family=dims[f["dimension"]].family,
        )
    cat = Catalog(dims, feats)
    # index: check id (rule id or category) -> feature ids
    for f in feats.values():
        for cid in f.lint_ids:
            cat._index.setdefault(cid, []).append(f.id)
        for group in f.integrity_ids:
            for rid in INTEGRITY_GROUPS[group]:
                cat._index.setdefault(rid, []).append(f.id)
    return cat


def features_for_finding(rule: str, category: str) -> list[str]:
    idx = catalog()._index
    return idx.get(rule) or idx.get(category) or []


# ----------------------------------------------------------------- prompts


def rules_markdown(mode: str = "rewrite", examples: bool = True, families=("register", "quality", "integrity")) -> str:
    """The catalogue as instructions for a model, grouped by family and dimension."""
    cat = catalog()
    out = []
    for fam in families:
        out.append(f"# {FAMILY_TITLES[fam]}")
        if fam == "register":
            out.append("Each rule lists the conference habit to avoid and the journal convention to follow. "
                       "Feature identifiers in brackets are used by the automatic checks and the reviewer.")
        for dim, feats in cat.by_dimension(fam):
            feats = [f for f in feats if f.applies(mode)]
            if not feats:
                continue
            out.append(f"## {dim.title}\n{dim.summary}")
            for f in feats:
                lines = [f"- **{f.title}** [{f.id}]: {f.rule}"]
                if fam == "register" and f.conference and f.conference != "-":
                    lines.append(f"  Avoid: {f.conference}")
                if f.variation:
                    lines.append(f"  Varies: {f.variation}")
                if examples and f.examples and fam != "integrity":
                    a, b = f.examples[0]
                    lines.append(f"  Example: \"{a}\" -> \"{b}\"")
                out.append("\n".join(lines))
    return "\n\n".join(out)


def review_prompt(text: str, source: str | None = None, mode: str = "rewrite", target: str = "",
                  keep: set[str] | frozenset = frozenset()) -> str:
    """A rubric prompt asking an LLM to score the features that need judgement.

    Features in ``keep`` are conventions the target keeps (for example IEEE contribution lists); they are
    not scored."""
    cat = catalog()
    items = [f for f in cat.features.values() if f.judge and f.applies(mode) and f.id not in keep]
    rubric = "\n".join(f"- {f.id}: {f.judge}" for f in items)
    src = f"\n\n# Source given to the writer\n\n<source>\n{source}\n</source>" if source else ""
    return f"""You are reviewing a scientific manuscript excerpt for a traditional journal. {target}

Score each feature below on this scale: 2 = no problem; 1 = minor problem; 0 = clear problem. A feature that does not apply to the excerpt (for example a heading rule when there are no headings) scores 2 with evidence "n/a". For every score below 2, quote the offending words (at most 20 words) as evidence and give a one-sentence fix.

# Features
{rubric}{src}

# Text to review

<text>
{text}
</text>

Return only JSON, with no other text, in this form:
{{"scores": [{{"id": "<feature id>", "score": 0, "evidence": "...", "fix": "..."}}], "summary": "<two sentences>"}}"""


def parse_review(reply: str) -> dict:
    m = re.search(r"\{.*\}", reply, re.S)
    if not m:
        raise ValueError("reviewer reply contains no JSON object")
    data = json.loads(m.group(0))
    valid = set(catalog().features)
    data["scores"] = [s for s in data.get("scores", []) if s.get("id") in valid]
    return data


# --------------------------------------------------------------- scorecard


def scorecard(findings, metrics: dict, review: dict | None = None, mode: str = "rewrite",
              has_source: bool = True, keep: set[str] | frozenset = frozenset()) -> list[dict]:
    """Per-feature status from deterministic findings, metrics and an optional review."""
    cat = catalog()
    per: dict[str, list] = {fid: [] for fid in cat.features}
    for f in findings:
        for fid in features_for_finding(f.rule, f.category):
            per[fid].append(f)
    reviewed = {s["id"]: s for s in (review or {}).get("scores", [])}
    rows = []
    for fid, feat in cat.features.items():
        if not feat.applies(mode):
            continue
        fs = per[fid]
        counts = {s: sum(1 for x in fs if x.severity == s) for s in ("error", "warning", "info")}
        if counts["error"] or counts["warning"]:
            status = "fail"
        elif counts["info"]:
            status = "note"
        elif feat.checks and any(not c.startswith("metric:") for c in feat.checks):
            status = "pass"
        else:
            status = "review"
        if feat.family == "integrity" and not has_source and not fs:
            status = "n/a"
        r = reviewed.get(fid)
        if fid in keep:
            status, r = "kept", None
        elif r is not None:
            if r.get("score") == 0:
                status = "fail"
            elif r.get("score") == 1 and status in ("pass", "review"):
                status = "note"
            elif status in ("review", "n/a"):
                status = "pass"
        rows.append({
            "id": fid, "family": feat.family, "dimension": feat.dimension, "title": feat.title,
            "title_ko": feat.title_ko, "status": status, **counts,
            "metrics": {m: metrics.get(m) for m in feat.metrics},
            "review": r,
        })
    return rows


def features_markdown() -> str:
    """Human-readable catalogue (docs/features.md)."""
    cat = catalog()
    out = ["# Feature catalogue",
           "Generated from `src/conf2journal/data/features.toml`. Each feature lists what conference-register text "
           "does, what journal-register text does instead, the rule given to the model, and how the harness checks "
           "it (`lint:` deterministic rule or lexicon category, `integrity:` source/output comparison, `metric:` "
           "reported statistic, `review`: LLM rubric question). 'Corpus evidence' lines give rates measured in a corpus of "
           "63 ML conference papers and 74 journal articles (rates per 10,000 words; see "
           "[research/corpus_study/report.md](../research/corpus_study/report.md)).", ""]
    n = len(cat.features)
    out.append(f"{len(cat.dimensions)} dimensions, {n} features.\n")
    out.append("| Family | Dimension | Feature | 한국어 | Checks |")
    out.append("| --- | --- | --- | --- | --- |")
    for dim, feats in cat.by_dimension():
        for f in feats:
            checks = ", ".join(f"`{c}`" for c in f.checks) + (", review" if f.judge else "")
            out.append(f"| {dim.family} | {dim.title} | [{f.title}](#{f.id}) | {f.title_ko} | {checks} |")
    for fam in ("register", "quality", "integrity"):
        out.append(f"\n## {FAMILY_TITLES[fam]}")
        for dim, feats in cat.by_dimension(fam):
            out.append(f"\n### {dim.title} ({dim.title_ko})\n\n{dim.summary}")
            for f in feats:
                out.append(f"\n<a id=\"{f.id}\"></a>\n#### {f.title} — {f.title_ko} (`{f.id}`)\n")
                if f.conference and f.conference != "-":
                    out.append(f"- Conference: {f.conference}")
                if f.journal and f.journal != "-":
                    out.append(f"- Journal: {f.journal}")
                out.append(f"- Rule: {f.rule}")
                if f.variation:
                    out.append(f"- Varies by target: {f.variation}")
                if f.evidence:
                    ev = f.evidence[len("Corpus: "):] if f.evidence.startswith("Corpus: ") else f.evidence
                    out.append(f"- Corpus evidence: {ev}")
                for a, b in f.examples:
                    out.append(f"- Example: “{a}” → “{b}”")
                if f.checks:
                    out.append("- Checks: " + ", ".join(f"`{c}`" for c in f.checks))
                if f.judge:
                    out.append(f"- Review question: {f.judge}")
    return "\n".join(out) + "\n"
