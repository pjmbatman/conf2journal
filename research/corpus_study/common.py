"""Shared helpers for the conference-vs-journal register corpus study.

Stdlib only. Provides:
  * polite HTTP fetching with retries and on-disk caching,
  * a tiny DOM builder on top of html.parser (works for HTML and for JATS XML),
  * the normalised document format used by every analysis script.

Normalised document (one JSON file per article, stored OUTSIDE the repo):
{
  "id": "arXiv:2405.04434" | "PMC1234567",
  "corpus": "C" | "J",
  "venue": "NeurIPS" | ... (C only),  "journal": "...", "family": "...",
  "field": "...", "year": 2021, "title": "...", "url": "...",
  "abstract": "...",
  "blocks": [
     {"type": "heading", "level": 1-4, "text": "...", "runin": bool},
     {"type": "para", "text": "...", "item": null|"ul"|"ol",
      "n_bold": int, "n_italic": int, "bold": [str], "n_cite": int,
      "n_footnote": int, "n_math": int}
  ]
}
"""
import html
import json
import os
import re
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

CORPUS_DIR = os.environ.get(
    "C2J_CORPUS_DIR", "/tmp/claude-0/s/771421097811/scratchpad/corpus"
)
UA = "conf2journal-corpus-study/0.1 (research script; stdlib urllib)"

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}


def fetch(url, cache_path=None, sleep=1.0, retries=3, binary=False):
    """GET a URL; cache to cache_path if given. Returns text (or None on 404)."""
    if cache_path and os.path.exists(cache_path):
        with open(cache_path, "rb") as fh:
            data = fh.read()
        return data if binary else data.decode("utf-8", "replace")
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            time.sleep(sleep)
            if cache_path:
                os.makedirs(os.path.dirname(cache_path), exist_ok=True)
                with open(cache_path, "wb") as fh:
                    fh.write(data)
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 410):
                return None
            last = exc
        except Exception as exc:  # network hiccup
            last = exc
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"fetch failed: {url}: {last}")


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or {})
        self.children = []
        self.parent = parent

    @property
    def cls(self):
        return self.attrs.get("class", "") or ""

    def has_class(self, name):
        return name in self.cls.split()

    def iter(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.iter()

    def find_all(self, pred):
        return [n for n in self.iter() if pred(n)]

    def first(self, pred):
        for n in self.iter():
            if pred(n):
                return n
        return None

    def text(self):
        out = []
        for c in self.children:
            out.append(c if isinstance(c, str) else c.text())
        return "".join(out)


class DomBuilder(HTMLParser):
    def __init__(self, xml=False):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root
        self.xml = xml

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if not self.xml and tag in VOID:
            return
        self.cur = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse_dom(text, xml=False):
    if xml:
        # html.parser treats <title>/<textarea>/<script>/<style> as raw-text
        # elements (Python >= 3.13), which would keep JATS markup inside
        # section titles as literal text; rename them before parsing.
        text = re.sub(r"<(/?)(title|textarea|script|style)\b", r"<\1j\2", text)
    b = DomBuilder(xml=xml)
    b.feed(text)
    b.close()
    return b.root


WS = re.compile(r"\s+")


def clean(s):
    s = html.unescape(s)
    s = s.replace("\u00a0", " ").replace("\u2009", " ").replace("\u202f", " ")
    s = WS.sub(" ", s).strip()
    s = re.sub(r"\s+([,.;:)\]])", r"\1", s)
    s = re.sub(r"([(\[])\s+", r"\1", s)
    return s


def save_doc(doc, subdir):
    d = os.path.join(CORPUS_DIR, subdir)
    os.makedirs(d, exist_ok=True)
    fn = re.sub(r"[^A-Za-z0-9._-]", "_", doc["id"]) + ".json"
    with open(os.path.join(d, fn), "w") as fh:
        json.dump(doc, fh, ensure_ascii=False)


def load_docs(subdirs=("conf", "journal")):
    docs = []
    for sd in subdirs:
        d = os.path.join(CORPUS_DIR, sd)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".json"):
                with open(os.path.join(d, fn)) as fh:
                    docs.append(json.load(fh))
    return docs


def word_count(blocks):
    return sum(len(b["text"].split()) for b in blocks if b["type"] == "para")


ADMIN_RE = re.compile(
    r"acknowledg|funding|financial (support|disclosure)|author(s'?)? contribution|"
    r"contributions? of authors|competing|conflicts? of interest|declaration|"
    r"data (and code )?availability|code availability|availability of data|"
    r"supplementary|supporting information|electronic supplementary|checklist|"
    r"ethics (statement|approval|declaration)|ethical (approval|statement)|"
    r"reproducibility statement|author information|additional information|"
    r"consent for publication|abbreviations|patient and public involvement|"
    r"transparency declaration|provenance and peer review|reporting summary|"
    r"^open access$|^associated data$|^key points$",
    re.I,
)


def drop_admin(blocks):
    """Remove administrative sections (acknowledgements, data availability,
    NeurIPS checklist, ...) together with their subsections."""
    out, skip_level = [], None
    for b in blocks:
        if b["type"] == "heading":
            if skip_level is not None and b["level"] <= skip_level:
                skip_level = None
            if skip_level is None and ADMIN_RE.search(b["text"]):
                skip_level = b["level"]
        if skip_level is None:
            out.append(b)
    return out
