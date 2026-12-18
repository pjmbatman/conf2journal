"""Build the conference corpus (C) from arXiv.

1. Query the arXiv API for papers whose author comment names a main-track
   NeurIPS / ICML / ICLR 2023-2025 acceptance (workshops excluded).
2. Draw a seeded random sample stratified by venue x year.
3. Download the LaTeXML HTML rendering (arxiv.org/html, fallback ar5iv) and
   extract the main body (abstract kept separately; bibliography and appendix
   dropped) into the normalised document format (see common.py).

Usage: python3 -I fetch_conf.py [per_cell]
Raw files are cached under $C2J_CORPUS_DIR/raw_conf (outside the repo).
"""
import os
import random
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CORPUS_DIR, Node, clean, drop_admin, fetch, parse_dom, save_doc, word_count  # noqa: E402

VENUES = ["NeurIPS", "ICML", "ICLR"]
YEARS = [2023, 2024, 2025]
CATS = "(cat:cs.LG OR cat:cs.CL OR cat:cs.CV OR cat:stat.ML)"
RAW = os.path.join(CORPUS_DIR, "raw_conf")
BAD_COMMENT = re.compile(
    r"workshop|\bws\b|@|tiny ?paper|blog ?post|findings|submitted|under review|"
    r"datasets and benchmarks|d&b|position paper|extended abstract|short paper",
    re.I,
)

MATH_MAP = {
    r"\times": "×", r"\sim": "~", r"\approx": "≈", r"\rightarrow": "→",
    r"\to": "→", r"\uparrow": "↑", r"\downarrow": "↓", r"\%": "%",
    r"\leftarrow": "←", r"\Rightarrow": "⇒", r"\geq": "≥", r"\leq": "≤",
    r"\pm": "±", r"\checkmark": "✓",
}


def list_candidates():
    import xml.etree.ElementTree as ET

    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    cands = {}
    for v in VENUES:
        for y in YEARS:
            q = f'co:"{v} {y}" AND {CATS}'
            url = (
                "https://export.arxiv.org/api/query?"
                + urllib.parse.urlencode(
                    {"search_query": q, "start": 0, "max_results": 200,
                     "sortBy": "relevance"}
                )
            )
            xml = fetch(url, os.path.join(RAW, f"api_{v}_{y}.xml"), sleep=3.5)
            root = ET.fromstring(xml)
            n = 0
            for e in root.findall("a:entry", ns):
                aid = e.find("a:id", ns).text.rsplit("/", 1)[-1]
                aid = re.sub(r"v\d+$", "", aid)
                com = (e.findtext("x:comment", "", ns) or "").strip()
                if f"{v} {y}" not in com.replace("\n", " ") or BAD_COMMENT.search(com):
                    continue
                title = clean(e.findtext("a:title", "", ns))
                prim = e.find("x:primary_category", ns).attrib.get("term")
                cands.setdefault((v, y), []).append(
                    {"aid": aid, "comment": com, "title": title, "primary": prim,
                     "published": e.findtext("a:published", "", ns)[:10]}
                )
                n += 1
            print(v, y, "candidates:", n, file=sys.stderr)
    return cands


# ---------------------------------------------------------------- extraction
SECTION_CLASSES = {
    "ltx_section": 1, "ltx_subsection": 2, "ltx_subsubsection": 3,
    "ltx_paragraph": 4, "ltx_subparagraph": 4,
}
SKIP_CLASSES = {
    "ltx_bibliography", "ltx_appendix", "ltx_TOC", "ltx_authors",
    "ltx_title_document", "ltx_page_navbar", "ltx_page_logo", "ltx_dates",
    "ltx_keywords", "ltx_classification", "ltx_figure", "ltx_table",
    "ltx_float", "ltx_acknowledgements", "ltx_acknowledgement",
    "ltx_page_footer", "ltx_page_header",
}
LIST_CLASSES = {"ltx_itemize": "ul", "ltx_enumerate": "ol", "ltx_description": "ul"}


def render_inline(node, st):
    if isinstance(node, str):
        return node
    cls = node.cls.split()
    if node.tag in ("math",) or "ltx_Math" in cls:
        st["n_math"] += 1
        alt = (node.attrs.get("alttext") or "").strip()
        alt2 = alt.replace(" ", "")
        for k, sym in MATH_MAP.items():
            if alt2 == k:
                return sym
        m = re.fullmatch(r"([\d.]+)\\times", alt2)
        if m:
            return m.group(1) + "×"
        m = re.fullmatch(r"\\sim([\d.]+\\?%?)", alt2)
        if m:
            return "~" + m.group(1).replace("\\", "")
        return " [MATH] "
    if "ltx_note" in cls:
        st["n_footnote"] += 1
        return ""
    if "ltx_cite" in cls:
        st["n_cite"] += 1
        if "ltx_citemacro_citet" in cls or "ltx_citemacro_citeauthor" in cls:
            return "".join(render_inline(c, st) for c in node.children)
        return " [CIT] "
    if node.tag == "table" and any(c.startswith("ltx_equation") for c in cls):
        return " [EQ] "
    if node.tag in ("figure", "img", "svg", "script", "style", "button"):
        return ""
    if any(c in SKIP_CLASSES for c in cls) or "ltx_ERROR" in cls:
        return ""
    if node.tag == "br":
        return " "
    inner = "".join(render_inline(c, st) for c in node.children)
    if "ltx_font_bold" in cls or node.tag in ("b", "strong"):
        st["n_bold"] += 1
        st["bold"].append(clean(inner)[:80])
    if "ltx_font_italic" in cls or "ltx_emph" in cls or node.tag in ("i", "em"):
        st["n_italic"] += 1
    if node.tag in ("p", "div") and inner:
        inner = inner + " "
    return inner


def new_stats():
    return {"n_bold": 0, "n_italic": 0, "bold": [], "n_cite": 0,
            "n_footnote": 0, "n_math": 0}


def emit_para(node, blocks, item=None):
    buf, st = [], new_stats()

    def flush():
        nonlocal buf, st
        text = clean("".join(buf))
        if text and len(text.split()) >= 1:
            b = {"type": "para", "text": text, "item": item}
            b.update(st)
            blocks.append(b)
        buf, st = [], new_stats()

    for ch in node.children:
        if isinstance(ch, Node):
            lc = [LIST_CLASSES[c] for c in ch.cls.split() if c in LIST_CLASSES]
            if ch.tag in ("ul", "ol", "dl") and lc:
                flush()
                for li in ch.children:
                    if not isinstance(li, Node) or li.tag not in ("li", "dd", "dt"):
                        continue
                    paras = [c for c in li.children if isinstance(c, Node)
                             and c.has_class("ltx_para")]
                    if paras:
                        for p in paras:
                            emit_para(p, blocks, item=lc[0])
                    else:
                        emit_para(li, blocks, item=lc[0])
                continue
            if ch.has_class("ltx_tag") and item:
                continue
            if ch.has_class("ltx_para"):
                flush()
                emit_para(ch, blocks, item)
                continue
        buf.append(render_inline(ch, st))
    flush()


def heading_text(h):
    st = new_stats()
    parts = []
    for c in h.children:
        if isinstance(c, Node) and c.has_class("ltx_tag"):
            continue
        parts.append(render_inline(c, st))
    return clean("".join(parts))


def walk(node, blocks, out):
    for ch in node.children:
        if not isinstance(ch, Node):
            continue
        cls = ch.cls.split()
        if any(c in SKIP_CLASSES for c in cls) or ch.tag in ("nav", "header", "footer"):
            continue
        if "ltx_abstract" in cls:
            st = new_stats()
            out["abstract"] = clean(" ".join(
                render_inline(c, st) for c in ch.children
                if not (isinstance(c, Node) and c.tag.startswith("h"))))
            continue
        lvl = next((SECTION_CLASSES[c] for c in cls if c in SECTION_CLASSES), None)
        if lvl and ch.tag == "section":
            h = ch.first(lambda n: n.tag in ("h1", "h2", "h3", "h4", "h5", "h6")
                         and n.has_class("ltx_title"))
            if h is not None:
                blocks.append({"type": "heading", "level": lvl,
                               "text": heading_text(h), "runin": lvl == 4})
                h.parent.children = [c for c in h.parent.children if c is not h]
            walk(ch, blocks, out)
            continue
        if "ltx_para" in cls:
            emit_para(ch, blocks)
            continue
        walk(ch, blocks, out)


def extract(html_text):
    root = parse_dom(html_text)
    blocks, out = [], {"abstract": ""}
    art = root.first(lambda n: n.tag == "article" or n.has_class("ltx_document"))
    walk(art or root, blocks, out)
    return blocks, out["abstract"]


def main():
    per_cell = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    cands = list_candidates()
    rng = random.Random(20241218)
    kept = []
    for (v, y), lst in sorted(cands.items()):
        lst = sorted(lst, key=lambda d: d["aid"])
        rng.shuffle(lst)
        got = 0
        for c in lst:
            if got >= per_cell:
                break
            aid = c["aid"]
            src = None
            for url in (f"https://arxiv.org/html/{aid}",
                        f"https://ar5iv.labs.arxiv.org/html/{aid}"):
                cache = os.path.join(RAW, re.sub(r"[^\w.]", "_", url.split("//")[1]))
                try:
                    txt = fetch(url, cache, sleep=2.0)
                except RuntimeError as exc:
                    print("  fail", exc, file=sys.stderr)
                    txt = None
                if txt and "ltx_document" in txt:
                    src = url
                    break
            if not src:
                print("  no html", aid, file=sys.stderr)
                continue
            blocks, abstract = extract(txt)
            wc = word_count(drop_admin(blocks))
            nsec = sum(1 for b in blocks if b["type"] == "heading" and b["level"] == 1)
            if wc < 2500 or nsec < 3:
                print("  skip (short/unstructured)", aid, wc, nsec, file=sys.stderr)
                continue
            doc = {"id": f"arXiv:{aid}", "corpus": "C", "venue": v, "year": y,
                   "journal": f"{v} {y}", "family": v, "field": c["primary"],
                   "title": c["title"], "url": src, "comment": c["comment"],
                   "abstract": abstract, "blocks": blocks}
            save_doc(doc, "conf")
            kept.append(doc["id"])
            got += 1
            print(f"  ok {aid} {v} {y} words={wc}", file=sys.stderr)
    print("kept", len(kept))


if __name__ == "__main__":
    main()
