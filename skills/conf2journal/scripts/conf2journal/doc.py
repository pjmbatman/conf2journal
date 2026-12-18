"""Light-weight document model for Markdown, LaTeX and plain text.

Splits a manuscript into headings, paragraphs and list items with character
offsets, assigns paragraphs to sections, and splits paragraphs into sentences.
Code, math, citation commands, URLs and comments are masked (replaced by spaces
of the same length) so that offsets in the masked text equal offsets in the
original text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# ------------------------------------------------------------------ masking

_MASK_PATTERNS = [
    re.compile(r"(?s)```.*?```"),
    re.compile(r"`[^`\n]*`"),
    re.compile(r"(?s)\$\$.*?\$\$"),
    re.compile(r"(?s)\\begin\{(equation|align|eqnarray|gather|multline|figure|table|tabular)\*?\}.*?\\end\{\1\*?\}"),
    re.compile(r"(?<!\\)\$[^$\n]*(?<!\\)\$"),
    re.compile(r"\\(cite[a-zA-Z]*|ref|eqref|autoref|cref|Cref|label|url|href|includegraphics|input|include|bibliography[a-z]*)\*?(\[[^\]]*\])*\{[^}]*\}"),
    re.compile(r"https?://\S+"),
    re.compile(r"(?s)<!--.*?-->"),
    re.compile(r"\[(CITATION NEEDED|AUTHOR:[^\]]*|VALUE[^\]]*|REF[^\]]*|TODO[^\]]*)\]"),  # placeholders
]
_LATEX_COMMENT = re.compile(r"(?m)(?<!\\)%.*$")
LATEX_HINT = re.compile(r"\\(documentclass|begin\{|section\*?\{|subsection|cite|ref\{|label\{|textbf|emph)")


def mask(text: str) -> str:
    """Blank out code, math, citations, URLs and comments, preserving offsets."""

    def blank(m: re.Match) -> str:
        return "".join("\n" if ch == "\n" else " " for ch in m.group(0))

    pats = list(_MASK_PATTERNS)
    if LATEX_HINT.search(text):
        pats.append(_LATEX_COMMENT)
    for pat in pats:
        text = pat.sub(blank, text)
    return text


# --------------------------------------------------------------- sentences

_ABBREV_LAST = {
    "e.g", "i.e", "al", "Fig", "Figs", "Eq", "Eqs", "Ref", "Refs", "ca", "vs", "cf", "approx", "Dr", "Prof",
    "No", "Vol", "Sect", "Sec", "Tab", "resp", "Suppl", "etc", "Mr", "Ms", "St", "wt", "vol", "min", "max",
    "Ch", "pp", "g", "e", "i", "Nos", "Corp", "Inc", "Ltd", "approx", "sp", "spp", "var", "Co",
}
_SENT_END = re.compile(r"[.!?](?=[\"')\]]*\s+[\"'(\[]?[A-Z0-9\\])|[.!?]\s*$|\n\s*\n")


@dataclass
class Sentence:
    start: int
    end: int
    text: str


def split_sentences(text: str, base: int = 0) -> list[Sentence]:
    sentences: list[Sentence] = []
    start = 0
    for m in _SENT_END.finditer(text):
        end = m.end()
        candidate = text[start:end]
        stripped = candidate.rstrip()
        if stripped.endswith("."):
            last = re.search(r"([A-Za-z.]+)\.$", stripped)
            if last and last.group(1).split(".")[-1] in _ABBREV_LAST:
                continue
            if re.search(r"(^|\s)[A-Z]\.$", stripped):  # initials such as "J."
                continue
        if candidate.strip():
            lead = len(candidate) - len(candidate.lstrip())
            sentences.append(Sentence(base + start + lead, base + end, candidate.strip()))
        start = end
    rest = text[start:]
    if rest.strip():
        lead = len(rest) - len(rest.lstrip())
        sentences.append(Sentence(base + start + lead, base + len(text), rest.strip()))
    return sentences


# ------------------------------------------------------------------- blocks

_MD_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_TEX_HEADING = re.compile(r"^\s*\\(part|chapter|section|subsection|subsubsection|paragraph)\*?\{(.*)\}\s*$")
_TEX_TITLE = re.compile(r"^\s*\\title\{(.*)\}\s*$")
_BULLET = re.compile(r"^\s*(?:[-*\u2022\u25aa\u2023]|\d+[.)]|\([a-z0-9]+\)|\\item)\s+")
_SETEXT = re.compile(r"^\s*(=+|-+)\s*$")
_TEX_LEVEL = {"part": 0, "chapter": 1, "section": 1, "subsection": 2, "subsubsection": 3, "paragraph": 4}
_SKIP_LINE = re.compile(r"^\s*\\(begin|end|maketitle|documentclass|usepackage|author|date|affiliation|keywords|bibliographystyle|newcommand|renewcommand|centering|caption)\b")
_PLAIN_HEADING = re.compile(
    r"^\s*(?:\d+(?:\.\d+)*\.?\s+)?(abstract|introduction|background|related work|methods?|materials and methods|"
    r"experimental( section| methods| procedures)?|results?( and discussion)?|discussion|conclusions?|"
    r"summary|limitations( of the study)?|acknowledg(e)?ments?|references|highlights|keywords|"
    r"significance( statement)?|broader context|supporting information)\s*:?\s*$",
    re.I,
)


@dataclass
class Block:
    kind: str  # "heading" | "paragraph" | "item"
    start: int
    end: int
    text: str  # original text of the block
    level: int = 0  # heading level
    section: str = ""  # title of the enclosing section (nearest heading)
    top_section: str = ""  # title of the enclosing level-1/2 section
    sentences: list[Sentence] = field(default_factory=list)


@dataclass
class Document:
    text: str
    masked: str
    blocks: list[Block]
    is_latex: bool

    @property
    def headings(self) -> list[Block]:
        return [b for b in self.blocks if b.kind == "heading"]

    @property
    def paragraphs(self) -> list[Block]:
        return [b for b in self.blocks if b.kind == "paragraph"]

    @property
    def sentences(self) -> list[Sentence]:
        return [s for b in self.blocks if b.kind in ("paragraph", "item") for s in b.sentences]


def parse(text: str) -> Document:
    masked = mask(text)
    is_latex = bool(LATEX_HINT.search(text))
    lines = text.split("\n")
    offsets, pos = [], 0
    for ln in lines:
        offsets.append(pos)
        pos += len(ln) + 1

    blocks: list[Block] = []
    para_start: int | None = None
    para_end = 0
    min_level = 1

    def flush():
        nonlocal para_start
        if para_start is not None:
            body = text[para_start:para_end]
            if body.strip():
                blocks.append(Block("paragraph", para_start, para_end, body))
            para_start = None

    i = 0
    while i < len(lines):
        ln, off = lines[i], offsets[i]
        mline = masked[off: off + len(ln)]
        if not ln.strip():
            flush()
            i += 1
            continue
        h = _MD_HEADING.match(ln)
        t = _TEX_HEADING.match(ln)
        tt = _TEX_TITLE.match(ln)
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        prev_blank = i == 0 or not lines[i - 1].strip()
        if h or t or tt:
            flush()
            if h:
                level, title = len(h.group(1)), h.group(2)
            elif t:
                level, title = _TEX_LEVEL[t.group(1)], t.group(2)
            else:
                level, title = 0, tt.group(1)
            blocks.append(Block("heading", off, off + len(ln), title.strip(), level=level))
            i += 1
            continue
        if _SETEXT.match(nxt) and prev_blank and ln.strip() and not _BULLET.match(ln) and len(ln) < 120:
            flush()
            level = 1 if nxt.strip().startswith("=") else 2
            blocks.append(Block("heading", off, off + len(ln), ln.strip(), level=level))
            i += 2
            continue
        if prev_blank and (not nxt.strip()) and _PLAIN_HEADING.match(ln):
            flush()
            blocks.append(Block("heading", off, off + len(ln), ln.strip().rstrip(":"), level=1))
            i += 1
            continue
        if _SKIP_LINE.match(ln) or not mline.strip():
            flush()
            i += 1
            continue
        if _BULLET.match(ln):
            flush()
            end = off + len(ln)
            j = i + 1
            # continuation lines of a list item (indented, non-bullet, non-blank)
            while j < len(lines) and lines[j].strip() and not _BULLET.match(lines[j]) and lines[j].startswith((" ", "\t")):
                end = offsets[j] + len(lines[j])
                j += 1
            blocks.append(Block("item", off, end, text[off:end]))
            i = j
            continue
        if para_start is None:
            para_start = off
        para_end = off + len(ln)
        i += 1
    flush()

    if any(b.kind == "heading" for b in blocks):
        min_level = min(b.level for b in blocks if b.kind == "heading" and b.level > 0) if any(
            b.level > 0 for b in blocks if b.kind == "heading") else 1
        heads = [b for b in blocks if b.kind == "heading"]
        top_level = min_level
        # A single heading at the top level that opens the document is the title: sections are one level down.
        if (sum(1 for h in heads if h.level == min_level) == 1 and heads[0].level == min_level
                and any(h.level > min_level for h in heads)):
            top_level = min(h.level for h in heads if h.level > min_level)
    else:
        top_level = 1
    section = top = ""
    for b in blocks:
        if b.kind == "heading":
            section = b.text
            if b.level <= top_level:
                top = b.text
            b.section, b.top_section = section, top
            continue
        b.section, b.top_section = section, top
        b.sentences = split_sentences(masked[b.start:b.end], base=b.start)
    return Document(text, masked, blocks, is_latex)


def line_col(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    col = offset - (text.rfind("\n", 0, offset) + 1) + 1
    return line, col


def excerpt(text: str, start: int, end: int, width: int = 40) -> str:
    a = max(0, start - width)
    b = min(len(text), end + width)
    s = text[a:b].replace("\n", " ")
    return ("..." if a > 0 else "") + s.strip() + ("..." if b < len(text) else "")


WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")

STOPWORDS = frozenset(
    """a about above after again against all also although am an and any are as at be because been before being
    below between both but by can could did do does doing down during each either few for from further had has have
    having he her here hers herself him himself his how however i if in into is it its itself just less may me
    might more most must my myself neither no nor not of off on once only or other our ours ourselves out over own
    same she should so some such than that the their theirs them themselves then there these they this those through
    thus to too under until up upon very via was we were what when where whereas which while who whom why will with
    within without would you your yours yourself yourselves therefore hence moreover furthermore respectively also
    using used use shown show shows showed figure fig table eq et al ie eg one two three first second new however
    whether across among per both each well""".split()
)


def content_words(s: str) -> list[str]:
    return [w.lower() for w in WORD.findall(s) if w.lower() not in STOPWORDS and len(w) > 2]


def stem(w: str) -> str:
    """Crude stemmer for overlap measures (no dependencies)."""
    w = w.lower()
    for suf in ("ization", "isation", "ations", "ation", "ments", "ment", "ness", "ities", "ity", "ings", "ing",
                "ies", "ied", "ers", "er", "ed", "es", "ly", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w
