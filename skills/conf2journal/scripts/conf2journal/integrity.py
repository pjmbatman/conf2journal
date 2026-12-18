"""Comparison of an output with its source: numbers, citations, cross-references, placeholders.

In rewrite mode nothing may be lost or added; in draft mode the source is the
research material, so the output may omit numbers but must not introduce
numbers or citations that the material does not contain.
"""

from __future__ import annotations

import re
from collections import Counter

from .doc import excerpt, line_col, mask
from .lint import Finding

INTEGRITY_RULES: dict[str, tuple[str, str]] = {
    "number-missing": ("error", "integrity"),
    "number-added": ("error", "integrity"),
    "citation-missing": ("error", "integrity"),
    "citation-added": ("error", "integrity"),
    "number-repeated": ("warning", "integrity"),
    "citation-repeated": ("warning", "integrity"),
    "crossref-missing": ("warning", "integrity"),
    "crossref-added": ("warning", "integrity"),
    "latex-key-changed": ("error", "integrity"),
    "placeholder": ("info", "integrity"),
}

PLACEHOLDER = re.compile(r"\[(CITATION NEEDED|AUTHOR:[^\]]*|VALUE[^\]]*|REF[^\]]*|TODO[^\]]*)\]")
_NUMERIC_CITE = re.compile(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]")
_SUPER_CITE = re.compile(r"\^\{?(\d+(?:[-–,]\d+)*)\}?")
_TEX_CITE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}")
_AUTHOR_YEAR = re.compile(r"\b([A-Z][A-Za-z'\-]+(?: et al\.?| and [A-Z][A-Za-z'\-]+)?),? \(?((?:19|20)\d{2}[a-z]?)\)?")
_CROSSREF = re.compile(
    r"\b(Figure|Fig\.|Figs\.|Figures|Table|Tables|Eq\.|Eqs\.|Equation|Scheme|Note|Movie|Section|Sec\.)\s*"
    r"(\(?S?\d+[a-z]?\)?(?:\s*[-–,and&]+\s*S?\d*[a-z]?)*)",
)
_TEX_KEYS = re.compile(r"\\(label|ref|eqref|autoref|cref|Cref)\{([^}]*)\}")
_NUMBER = re.compile(r"(?<![\w.])[-−+]?\d+(?:[.,]\d+)*(?![\d])")


def _expand_numeric(group: str) -> list[str]:
    out = []
    for part in re.split(r"\s*,\s*", group):
        m = re.match(r"(\d+)\s*[-–]\s*(\d+)$", part)
        if m and int(m.group(2)) - int(m.group(1)) < 200:
            out += [str(i) for i in range(int(m.group(1)), int(m.group(2)) + 1)]
        elif part.strip():
            out.append(part.strip())
    return out


def citations(text: str) -> Counter:
    c: Counter = Counter()
    for m in _TEX_CITE.finditer(text):
        for key in m.group(1).split(","):
            if key.strip():
                c["cite:" + key.strip()] += 1
    for m in _NUMERIC_CITE.finditer(text):
        for n in _expand_numeric(m.group(1)):
            c["ref:" + n] += 1
    for m in _AUTHOR_YEAR.finditer(text):
        c["ay:" + m.group(1).split()[0] + " " + m.group(2)] += 1
    return c


def crossrefs(text: str) -> Counter:
    c: Counter = Counter()
    norm = {"Fig.": "Figure", "Figs.": "Figure", "Figures": "Figure", "Tables": "Table", "Eqs.": "Eq.",
            "Equation": "Eq.", "Sec.": "Section"}
    for m in _CROSSREF.finditer(text):
        kind = norm.get(m.group(1), m.group(1))
        for ident in re.findall(r"S?\d+", m.group(2)):
            c[f"{kind} {ident}"] += 1
    for m in _TEX_KEYS.finditer(text):
        c[f"\\{m.group(1)}{{{m.group(2)}}}"] += 1
    return c


def numbers(text: str) -> Counter:
    """Numbers in prose, excluding citations, cross-references, list markers and placeholders."""
    t = PLACEHOLDER.sub(" ", text)
    t = _TEX_CITE.sub(" ", t)
    t = _NUMERIC_CITE.sub(" ", t)
    t = _CROSSREF.sub(" ", t)
    t = _TEX_KEYS.sub(" ", t)
    t = re.sub(r"(?m)^\s*(#{1,6}\s+)?(\d+(\.\d+)*[.)])\s+", " ", t)  # list markers and numbered headings
    t = re.sub(r"(?m)^\s*#{1,6}\s+.*$", " ", t)  # headings
    t = re.sub(r"\\(sub)*section\*?\{[^}]*\}", " ", t)
    t = re.sub(r"\(\d+\)|\(\w\)|\([ivx]+\)", " ", t)  # enumerations such as (1), (a), (ii)
    t = re.sub(r"(?<=[A-Za-z])\d+", " ", t)  # digits inside formulas and names (TiO2, H2O, Li6PS5Cl)
    t = re.sub(r"(?<=[A-Za-z]-)\d+|\b\d+(?=[A-Z][A-Za-z])|\b\d+(?=D\b)", " ", t)  # Me-4PACz, 4PACz, 3D
    out: Counter = Counter()
    for m in _NUMBER.finditer(t):
        v = m.group(0).replace("−", "-").replace(",", "") if re.fullmatch(r"[-−+]?\d{1,3}(,\d{3})+", m.group(0)) \
            else m.group(0).replace("−", "-").replace(",", ".")
        v = v.lstrip("+")
        out[v] += 1
    return out


def check_integrity(source: str, output: str, mode: str = "rewrite") -> list[Finding]:
    findings: list[Finding] = []

    def add(rule, message, needle=None, suggestions=()):
        sev, cat = INTEGRITY_RULES[rule]
        pos = output.find(needle) if needle else -1
        if pos < 0:
            line, col, ex = 0, 0, ""
        else:
            line, col = line_col(output, pos)
            ex = excerpt(output, pos, pos + len(needle))
        findings.append(Finding(rule, cat, sev, line, col, ex, message, list(suggestions), "integrity"))

    def compare(kind_missing, kind_added, kind_repeated, src: Counter, out: Counter, label, fmt=lambda k: k):
        if mode == "rewrite":
            for k, n in (src - out).items():
                add(kind_missing, f"{label} '{fmt(k)}' occurs {n} time(s) fewer in the output than in the source.",
                    None, ["Restore it unless it was part of a deleted roadmap or list marker."])
        for k in out:
            needle = fmt(k)
            if k not in src:
                add(kind_added, f"{label} '{needle}' appears in the output but not in the source (possible invention).",
                    needle, ["Remove it or replace it with a placeholder such as [CITATION NEEDED] or [AUTHOR: ...]."])
            elif mode == "rewrite" and out[k] > src[k]:
                add(kind_repeated, f"{label} '{needle}' occurs more often in the output ({out[k]}) than in the source "
                    f"({src[k]}). Check that it is not attached to a new claim.", needle, [])

    src_m, out_m = mask_math_only(source), mask_math_only(output)
    compare("number-missing", "number-added", "number-repeated", numbers(src_m), numbers(out_m), "Number")
    compare("citation-missing", "citation-added", "citation-repeated", citations(source), citations(output), "Citation",
            fmt=lambda k: k.split(":", 1)[1])
    cs, co = crossrefs(source), crossrefs(output)
    tex_s = Counter({k: v for k, v in cs.items() if k.startswith("\\")})
    tex_o = Counter({k: v for k, v in co.items() if k.startswith("\\")})
    if mode == "rewrite" and (set(tex_s) != set(tex_o)):
        for k in set(tex_s) ^ set(tex_o):
            add("latex-key-changed", f"LaTeX key {k} differs between source and output.", k if k in tex_o else None)
    cs_plain = Counter({k: v for k, v in cs.items() if not k.startswith("\\") and not k.startswith("Section")})
    co_plain = Counter({k: v for k, v in co.items() if not k.startswith("\\") and not k.startswith("Section")})
    if mode == "rewrite":
        for k in set(cs_plain) - set(co_plain):
            add("crossref-missing", f"Cross-reference '{k}' from the source is missing in the output.", None)
    for k in set(co_plain) - set(cs_plain):
        add("crossref-added", f"Cross-reference '{k}' is not in the source.", k)
    for m in PLACEHOLDER.finditer(output):
        add("placeholder", f"Placeholder for the authors: {m.group(0)}", m.group(0))
    return findings


def mask_math_only(text: str) -> str:
    """Keep numbers in math (they are data) but drop LaTeX comments and code."""
    return re.sub(r"(?s)```.*?```", " ", re.sub(r"(?m)(?<!\\)%.*$", "", text)) if "\\" in text else text


__all__ = ["check_integrity", "numbers", "citations", "crossrefs", "INTEGRITY_RULES", "PLACEHOLDER", "mask"]
