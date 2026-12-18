"""Build the journal corpus (J) from Europe PMC (open-access, 2019-2022).

Strata are (field, journal, optional topic query, n). For every stratum the
script pulls candidate research articles year by year (2019-2022), shuffles
them with a fixed seed, downloads the JATS full text
(NCBI E-utilities efetch db=pmc; Europe PMC's fullTextXML endpoint
returned HTTP 500 throughout) and extracts the body into
the normalised document format (see common.py). Back matter (references,
acknowledgements) is not part of <body> and is therefore excluded.

Usage: python3 -I fetch_journal.py
Raw XML is cached under $C2J_CORPUS_DIR/raw_journal (outside the repo).
"""
import json
import os
import random
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CORPUS_DIR, Node, clean, drop_admin, fetch, parse_dom, save_doc, word_count  # noqa: E402

RAW = os.path.join(CORPUS_DIR, "raw_journal")
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

# field, journal (Europe PMC JOURNAL: abbreviation), family, topic query, n
STRATA = [
    ("chemistry", "Chem Sci", "RSC", "(synthesis OR catalysis OR reaction)", 4),
    ("chemistry", "ACS Cent Sci", "ACS", "", 4),
    ("chemistry", "RSC Adv", "RSC", "(synthesis OR catalyst OR reaction)", 3),
    ("chemistry", "ACS Omega", "ACS", "(synthesis OR catalyst OR reaction)", 3),
    ("materials", "Nat Commun", "Nature", '("metal-organic framework" OR "two-dimensional" OR alloy OR polymer)', 4),
    ("materials", "Adv Sci (Weinh)", "Wiley", "(nanostructure OR alloy OR polymer OR film)", 3),
    ("materials", "Sci Rep", "Nature", "(alloy OR nanoparticles OR \"thin film\")", 2),
    ("materials", "Heliyon", "Elsevier", "(nanoparticles OR composite OR alloy)", 3),
    ("energy", "Nat Commun", "Nature", '("lithium" AND battery)', 3),
    ("energy", "Nat Commun", "Nature", '"perovskite solar cell"', 2),
    ("energy", "Nat Commun", "Nature", '(electrocatalyst AND "oxygen evolution")', 2),
    ("energy", "Adv Sci (Weinh)", "Wiley", '(battery OR "solar cell" OR electrocatalyst)', 2),
    ("energy", "iScience", "Elsevier", '(battery OR "solar cell" OR electrocatalyst)', 2),
    ("energy", "Heliyon", "Elsevier", '("solar cell" OR battery OR "hydrogen production")', 2),
    ("energy", "Chem Sci", "RSC", '(battery OR photovoltaic OR electrocatalysis)', 1),
    ("life", "Elife", "eLife", "", 4),
    ("life", "Cell Rep", "Elsevier", "", 4),
    ("life", "PLoS Biol", "PLOS", "", 3),
    ("life", "Nat Commun", "Nature", "(neurons OR protein OR gene expression)", 3),
    ("biomedical", "BMJ Open", "BMJ", "", 4),
    ("biomedical", "PLoS Med", "PLOS", "", 3),
    ("biomedical", "Sci Rep", "Nature", "(patients AND cohort)", 3),
    ("biomedical", "JAMA Netw Open", "JAMA", "", 2),
    ("cs-ai", "Patterns (N Y)", "Elsevier", '("machine learning" OR "deep learning" OR "neural network")', 3),
    ("cs-ai", "PLoS Comput Biol", "PLOS", '("deep learning" OR "neural network")', 2),
    ("cs-ai", "Sci Rep", "Nature", '("deep learning" AND "neural network")', 2),
    ("cs-ai", "Nat Commun", "Nature", '("machine learning" AND algorithm)', 1),
]
YEARS = [2019, 2020, 2021, 2022]
BAD_TITLE = re.compile(r"correction|erratum|retraction|review|perspective|editorial|protocol|comment", re.I)


def search(journal, topic, year):
    q = f'JOURNAL:"{journal}" AND OPEN_ACCESS:y AND HAS_FT:y AND PUB_YEAR:{year}'
    if topic:
        q += f" AND {topic}"
    url = f"{EPMC}/search?" + urllib.parse.urlencode(
        {"query": q, "format": "json", "pageSize": 100, "resultType": "lite"})
    key = re.sub(r"\W+", "_", f"{journal}_{topic}_{year}")[:150]
    txt = fetch(url, os.path.join(RAW, f"search_{key}.json"), sleep=0.5)
    res = json.loads(txt)["resultList"]["result"]
    out = []
    for r in res:
        if not r.get("pmcid"):
            continue
        if "research-article" not in (r.get("pubType") or ""):
            continue
        if "review" in (r.get("pubType") or "").lower():
            continue
        if BAD_TITLE.search(r.get("title", "")):
            continue
        out.append(r)
    return out


# ------------------------------------------------------------ JATS extraction
LIST_TYPES = {"order": "ol", "bullet": "ul", "simple": "ul", "alpha-lower": "ol",
              "alpha-upper": "ol", "roman-lower": "ol", "roman-upper": "ol"}
SKIP_TAGS = {"fig", "table-wrap", "fig-group", "table-wrap-group",
             "supplementary-material", "boxed-text", "media", "graphic",
             "inline-graphic", "alternatives", "disp-formula-group", "ack",
             "ref-list", "fn-group", "object-id", "label"}


def new_stats():
    return {"n_bold": 0, "n_italic": 0, "bold": [], "n_cite": 0,
            "n_footnote": 0, "n_math": 0}


def render_inline(node, st):
    if isinstance(node, str):
        return node
    t = node.tag
    if t == "xref":
        rt = node.attrs.get("ref-type", "")
        txt = node.text()
        if rt == "bibr":
            st["n_cite"] += 1
            if "(" in txt and re.search(r"[A-Za-z]", txt):
                return txt
            return " [CIT] "
        if rt == "fn":
            st["n_footnote"] += 1
            return ""
        return txt
    if t == "inline-formula":
        st["n_math"] += 1
        return " [MATH] "
    if t == "disp-formula":
        return " [EQ] "
    if t == "fn":
        st["n_footnote"] += 1
        return ""
    if t in SKIP_TAGS or t in ("table", "list"):
        return ""
    inner = "".join(render_inline(c, st) for c in node.children)
    if t == "bold":
        st["n_bold"] += 1
        st["bold"].append(clean(inner)[:80])
    if t == "italic":
        st["n_italic"] += 1
    return inner


def collapse_cites(text):
    text = re.sub(r"\[\s*\[CIT\]\s*\]", "[CIT]", text)
    text = re.sub(r"\[CIT\](\s*[,;–\-−]\s*\[CIT\])+", "[CIT]", text)
    text = re.sub(r"\(\s*\[CIT\]\s*\)", "[CIT]", text)
    text = re.sub(r"\[\s*\[CIT\]", "[CIT]", text)
    return text


def emit_p(node, blocks, item=None):
    buf, st = [], new_stats()

    def flush():
        nonlocal buf, st
        text = collapse_cites(clean("".join(buf)))
        if text:
            b = {"type": "para", "text": text, "item": item}
            b.update(st)
            blocks.append(b)
        buf, st = [], new_stats()

    for ch in node.children:
        if isinstance(ch, Node) and ch.tag == "list":
            flush()
            emit_list(ch, blocks)
            continue
        if isinstance(ch, Node) and ch.tag in ("fig", "table-wrap", "disp-quote"):
            continue
        buf.append(render_inline(ch, st))
    flush()


def emit_list(lst, blocks):
    typ = LIST_TYPES.get(lst.attrs.get("list-type", "bullet"), "ul")
    for li in lst.children:
        if not isinstance(li, Node) or li.tag != "list-item":
            continue
        for c in li.children:
            if isinstance(c, Node) and c.tag == "p":
                emit_p(c, blocks, item=typ)
            elif isinstance(c, Node) and c.tag == "list":
                emit_list(c, blocks)


def walk_sec(node, blocks, level):
    for ch in node.children:
        if not isinstance(ch, Node):
            continue
        if ch.tag == "sec":
            title = next((c for c in ch.children if isinstance(c, Node) and c.tag == "jtitle"), None)
            if title is not None:
                st = new_stats()
                blocks.append({"type": "heading", "level": min(level, 4),
                               "text": clean(render_inline(title, st)), "runin": False})
            walk_sec(ch, blocks, level + 1)
        elif ch.tag == "p":
            emit_p(ch, blocks)
        elif ch.tag == "list":
            emit_list(ch, blocks)
        elif ch.tag in SKIP_TAGS or ch.tag == "jtitle":
            continue
        elif ch.tag in ("disp-quote", "statement"):
            walk_sec(ch, blocks, level)


def extract(xml):
    root = parse_dom(xml, xml=True)
    body = root.first(lambda n: n.tag == "body")
    art = root.first(lambda n: n.tag == "article")
    meta = root.first(lambda n: n.tag == "article-meta")
    abstract = ""
    if meta is not None:
        for ab in meta.find_all(lambda n: n.tag == "abstract"):
            if not ab.attrs.get("abstract-type"):
                st = new_stats()
                abstract = collapse_cites(clean(" ".join(
                    render_inline(c, st) for c in ab.children
                    if not (isinstance(c, Node) and c.tag == "jtitle"))))
                break
    blocks = []
    if body is not None:
        walk_sec(body, blocks, 1)
    atype = art.attrs.get("article-type", "") if art is not None else ""
    return blocks, abstract, atype


def main():
    rng = random.Random(20241218)
    seen = set()
    kept = []
    for field, journal, family, topic, n in STRATA:
        cands = []
        for y in YEARS:
            for r in search(journal, topic, y):
                cands.append(r)
        cands.sort(key=lambda r: r["pmcid"])
        rng.shuffle(cands)
        # round-robin over years to spread publication dates
        by_year = {}
        for r in cands:
            by_year.setdefault(r["pubYear"], []).append(r)
        order = []
        while any(by_year.values()):
            for y in sorted(by_year):
                if by_year[y]:
                    order.append(by_year[y].pop())
        got = 0
        for r in order:
            if got >= n:
                break
            pmcid = r["pmcid"]
            if pmcid in seen:
                continue
            seen.add(pmcid)
            # Europe PMC's /fullTextXML endpoint returned HTTP 500 for every
            # article during the study, so the JATS XML comes from NCBI efetch.
            xml = fetch(f"{EFETCH}?db=pmc&id={pmcid[3:]}&rettype=xml",
                        os.path.join(RAW, f"{pmcid}.xml"), sleep=0.4)
            if not xml or "<body" not in xml:
                print("  no xml", pmcid, file=sys.stderr)
                continue
            blocks, abstract, atype = extract(xml)
            wc = word_count(drop_admin(blocks))
            nsec = sum(1 for b in blocks if b["type"] == "heading" and b["level"] == 1)
            if atype and atype != "research-article":
                print("  skip type", pmcid, atype, file=sys.stderr)
                continue
            if wc < 2000 or nsec < 2:
                print("  skip short", pmcid, wc, nsec, file=sys.stderr)
                continue
            doc = {"id": pmcid, "corpus": "J", "journal": r["journalTitle"],
                   "family": family, "field": field, "year": int(r["pubYear"]),
                   "title": clean(re.sub(r"<[^>]+>", "", r.get("title", ""))),
                   "doi": r.get("doi", ""),
                   "url": f"https://europepmc.org/article/PMC/{pmcid}",
                   "abstract": abstract, "blocks": blocks}
            save_doc(doc, "journal")
            kept.append(pmcid)
            got += 1
            print(f"  ok {pmcid} {field} {journal} {r['pubYear']} words={wc}", file=sys.stderr)
        if got < n:
            print(f"WARNING stratum {field}/{journal}/{topic}: only {got}/{n}", file=sys.stderr)
    print("kept", len(kept))


if __name__ == "__main__":
    main()
