"""Measure register features in the conference (C) and journal (J) corpora.

Usage: python3 -I analyze.py  ->  writes results.json next to this script.

All rates are per 10,000 words of main-body prose (headings, figure/table
captions, references, appendices and administrative sections excluded).
For each feature:
  rate_C / rate_J   pooled rate per 10k words (or per 1,000 sentences, etc.)
  ratio             (rate_C + eps) / (rate_J + eps)
  docfreq_C/J       share of documents with >= 1 occurrence
  median_C/J        median per-document rate
  auc               P(rate of random C doc > rate of random J doc), ties = 0.5
                    (Mann-Whitney U / (n1 n2)); 0.5 = no difference
  p_mwu             two-sided Mann-Whitney p (normal approximation)
"""
import collections
import json
import math
import os
import random
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import ADMIN_RE, drop_admin, load_docs  # noqa: E402
import lexicon as L  # noqa: E402

EPS = 0.05
RNG = random.Random(7)

# ---------------------------------------------------------------- cleaning
TRUNC_C = re.compile(r"acknowledg|^appendix|^appendices|^supplementary|checklist|^references$", re.I)


def prepare(doc):
    blocks = doc["blocks"]
    if doc["corpus"] == "C":
        out = []
        for b in blocks:
            if b["type"] == "heading" and b["level"] == 1 and TRUNC_C.search(b["text"]):
                break
            out.append(b)
        blocks = out
    blocks = drop_admin(blocks)
    keep = []
    for b in blocks:
        if b["type"] == "para":
            if len(re.findall(r"[A-Za-z]{2,}", b["text"])) < 3:
                continue
        keep.append(b)
    # attach section context
    top, cur = None, None
    sec_idx = -1
    for b in keep:
        if b["type"] == "heading":
            if b["level"] == 1:
                top = b["text"]
                sec_idx += 1
            cur = b["text"]
        else:
            b["top"] = top
            b["sec"] = cur
            b["sec_idx"] = sec_idx
    return keep


# ---------------------------------------------------------------- tokenising
ABBR = ["e.g.", "i.e.", "et al.", "Fig.", "Figs.", "fig.", "Eq.", "Eqs.", "eq.", "Ref.", "Refs.",
        "vs.", "etc.", "approx.", "No.", "no.", "cf.", "Dr.", "resp.", "Sec.", "Secs.", "Tab.",
        "w.r.t.", "St.", "ca.", "Inc.", "Ltd.", "Co.", "Corp.", "Prof.", "Mr.", "Ms.", "U.S.",
        "Ph.D.", "approx.", "Suppl.", "Supp.", "Jr.", "spp.", "sp.", "var.", "min.", "max.", "avg.",
        "Thm.", "Prop.", "Def.", "Lem.", "Alg.", "Ch.", "pp.", "vol.", "a.u.", "wt.", "conc.", "temp."]
ABBR_RX = re.compile("|".join(re.escape(a) for a in sorted(set(ABBR), key=len, reverse=True)))
SPLIT_RX = re.compile(r"(?<=[.!?])[\"”’)]?\s+(?=[\[(“\"‘A-Z0-9])")
WORD_RX = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[-'’][A-Za-z0-9]+)*|\d+(?:[.,]\d+)*")
PLACE_RX = re.compile(r"\[(?:CIT|MATH|EQ)\]")


def split_sentences(text):
    prot = ABBR_RX.sub(lambda m: m.group(0).replace(".", "\x00"), text)
    parts = SPLIT_RX.split(prot)
    out = []
    for p in parts:
        p = p.replace("\x00", ".").strip()
        if p:
            out.append(p)
    # merge fragments that start lowercase (likely split errors)
    merged = []
    for s in out:
        if merged and (s[0].islower() or len(WORD_RX.findall(PLACE_RX.sub(" ", s))) < 2):
            merged[-1] = merged[-1] + " " + s
        else:
            merged.append(s)
    return merged


def words(text):
    return WORD_RX.findall(PLACE_RX.sub(" ", text))


SEG_RX = re.compile(r"\[(?:CIT|MATH|EQ)\]|[.!?;:()\[\]{}\"“”‘’,—–]|\s-\s")


def ngram_segments(sentence):
    """Lower-cased word segments for n-gram counting; the first segment of a
    sentence is prefixed with '<s>'."""
    segs = []
    for i, seg in enumerate(SEG_RX.split(sentence)):
        toks = [w.lower() for w in WORD_RX.findall(seg)]
        toks = [re.sub(r"\d", "0", t) for t in toks]
        if i == 0:
            toks = ["<s>"] + toks
        if toks:
            segs.append(toks)
    return segs


STOP = set("""a an the of and or in on at to for from by with as is are was were be been being this
that these those it its we our us they their them he she his her which who whom whose what when where
how why than then there here also not no can could may might will would should shall do does did has have
had such into over under between within without about after before during through per via both each
either neither all any some more most other only same so very s""".split())

UNITS = set("""mm nm cm ml ma mg kg mv ev min h s hz khz mhz ghz wt vol mol mmol nmol um ml l v w kw mw
fig figs eq eqs ref refs al et ca vs ie eg c n p t m k f d b e g""".split())

# ---------------------------------------------------------------- statistics


def mwu(a, b):
    """Mann-Whitney U: returns (auc, p_two_sided) for samples a (C) and b (J)."""
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return None, None
    allv = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    ranks = [0.0] * len(allv)
    i = 0
    tie_term = 0.0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[k] = r
        t = j - i + 1
        tie_term += t ** 3 - t
        i = j + 1
    r1 = sum(r for r, (v, g) in zip(ranks, allv) if g == 0)
    u1 = r1 - n1 * (n1 + 1) / 2
    auc = u1 / (n1 * n2)
    n = n1 + n2
    sd = math.sqrt(n1 * n2 / 12 * ((n + 1) - tie_term / (n * (n - 1))))
    if sd == 0:
        return auc, 1.0
    z = (u1 - n1 * n2 / 2) / sd
    p = math.erfc(abs(z) / math.sqrt(2))
    return round(auc, 3), float(f"{p:.3g}")


def g2(a, b, c, d):
    e1 = c * (a + b) / (c + d)
    e2 = d * (a + b) / (c + d)
    s = 0.0
    if a > 0:
        s += a * math.log(a / e1)
    if b > 0:
        s += b * math.log(b / e2)
    return 2 * s


def trim(sentence, start=None, maxw=30):
    ws = sentence.split()
    if len(ws) <= maxw:
        return sentence
    if start is None:
        return " ".join(ws[:maxw]) + " …"
    # locate word index of char offset
    idx = len(sentence[:start].split())
    lo = max(0, idx - 10)
    hi = min(len(ws), lo + maxw)
    lo = max(0, hi - maxw)
    return ("… " if lo > 0 else "") + " ".join(ws[lo:hi]) + (" …" if hi < len(ws) else "")


# ---------------------------------------------------------------- per-document data
class Doc:
    def __init__(self, raw):
        self.raw = raw
        self.id = raw["id"]
        self.corpus = raw["corpus"]
        self.field = raw.get("field")
        self.family = raw.get("family")
        self.journal = raw.get("journal")
        self.blocks = prepare(raw)
        self.paras = [b for b in self.blocks if b["type"] == "para"]
        self.headings = [b for b in self.blocks if b["type"] == "heading"]
        self.sentences = []  # (sentence, para_index, is_item)
        for pi, p in enumerate(self.paras):
            for s in split_sentences(p["text"]):
                self.sentences.append((s, pi, bool(p["item"])))
        self.n_words = sum(len(words(p["text"])) for p in self.paras)


def per10k(count, n):
    return 1e4 * count / n if n else 0.0


def summarize(name, cat, desc, docs, counts, denom_fn, unit="per 10k words",
              examples=None, scale=1e4):
    """counts: dict doc.id -> count."""
    out = {"name": name, "category": cat, "description": desc, "unit": unit}
    for corp in ("C", "J"):
        ds = [d for d in docs if d.corpus == corp]
        tot_c = sum(counts.get(d.id, 0) for d in ds)
        tot_n = sum(denom_fn(d) for d in ds)
        rates = [scale * counts.get(d.id, 0) / denom_fn(d) for d in ds if denom_fn(d)]
        out[f"rate_{corp}"] = round(scale * tot_c / tot_n, 3) if tot_n else None
        out[f"docfreq_{corp}"] = round(sum(1 for d in ds if counts.get(d.id, 0) > 0) / len(ds), 3)
        out[f"median_{corp}"] = round(statistics.median(rates), 3) if rates else None
        out[f"count_{corp}"] = tot_c
    out["ratio"] = round((out["rate_C"] + EPS) / (out["rate_J"] + EPS), 3)
    out["log2_ratio"] = round(math.log2(out["ratio"]), 3)
    a = [scale * counts.get(d.id, 0) / denom_fn(d) for d in docs if d.corpus == "C" and denom_fn(d)]
    b = [scale * counts.get(d.id, 0) / denom_fn(d) for d in docs if d.corpus == "J" and denom_fn(d)]
    out["auc"], out["p_mwu"] = mwu(a, b)
    if examples is not None:
        for corp in ("C", "J"):
            ex = examples.get(corp, [])
            RNG.shuffle(ex)
            seen, pick = set(), []
            for did, s in ex:
                if did in seen:
                    continue
                seen.add(did)
                pick.append({"doc": did, "text": s})
                if len(pick) >= 3:
                    break
            out[f"examples_{corp}"] = pick
    return out


def regex_feature(docs, name, cat, desc, rx, flags=re.I, items=True, sent_level=True):
    crx = re.compile(rx, flags)
    counts, ex = {}, {"C": [], "J": []}
    for d in docs:
        c = 0
        for s, pi, is_item in d.sentences:
            if not items and is_item:
                continue
            ms = list(crx.finditer(s))
            if ms:
                c += len(ms)
                if len(ex[d.corpus]) < 400:
                    ex[d.corpus].append((d.id, trim(s, ms[0].start())))
        counts[d.id] = c
    return summarize(name, cat, desc, docs, counts, lambda d: d.n_words, examples=ex), counts


# ---------------------------------------------------------------- analyses
def keyness(docs, n, min_df=0.15, top=80, lexical=False):
    """lexical=True drops n-grams containing digits, single letters (units,
    panel labels) or unit-like tokens, so that prose words surface."""
    freq = {"C": collections.Counter(), "J": collections.Counter()}
    df = {"C": collections.Counter(), "J": collections.Counter()}
    total = {"C": 0, "J": 0}
    ndocs = {"C": 0, "J": 0}
    for d in docs:
        ndocs[d.corpus] += 1
        local = collections.Counter()
        for s, _, _ in d.sentences:
            for seg in ngram_segments(s):
                for i in range(len(seg) - n + 1):
                    g = tuple(seg[i:i + n])
                    if n == 1 and g[0] == "<s>":
                        continue
                    if lexical and any(("0" in t) or (len(t) == 1 and t != "a") or t in UNITS for t in g):
                        continue
                    local[g] += 1
        freq[d.corpus].update(local)
        for g in local:
            df[d.corpus][g] += 1
        total[d.corpus] += d.n_words
    res = {"C": [], "J": []}
    keys = set(freq["C"]) | set(freq["J"])
    for g in keys:
        a, b = freq["C"][g], freq["J"][g]
        if a + b < 10:
            return_dir = None
            continue
        ra, rb = a / total["C"], b / total["J"]
        over = "C" if ra > rb else "J"
        if df[over][g] / ndocs[over] < min_df:
            continue
        gg = g2(a, b, total["C"], total["J"])
        if gg < 15.13:  # p < 0.0001
            continue
        res[over].append({
            "ngram": " ".join(g), "G2": round(gg, 1),
            "rate_C": round(1e4 * ra, 2), "rate_J": round(1e4 * rb, 2),
            "ratio": round((1e4 * ra + EPS) / (1e4 * rb + EPS), 2),
            "docfreq_C": round(df["C"][g] / ndocs["C"], 2),
            "docfreq_J": round(df["J"][g] / ndocs["J"], 2)})
    for k in res:
        res[k].sort(key=lambda r: -r["G2"])
        res[k] = res[k][:top]
    return res


def particle_bigrams(docs):
    """Data-driven discovery of verb+adverbial-particle combinations."""
    parts = {"up", "out", "down", "off", "back", "away", "over", "around", "apart", "forth", "aside"}
    # words that are clearly not verbs when followed by these particles
    nonverb = STOP | {"set", "carried", "turned", "based", "used", "shown", "trained", "laid"} - {"set", "carried", "turned", "laid"}
    nonverb |= {"times", "step", "steps", "speed", "dropout", "roll", "check", "start", "lock", "layer",
                "drop", "make", "cut", "scale", "warm", "spin", "pull", "knock", "cross", "turn",
                "carry", "look", "work", "follow", "pick", "leave", "hold", "sign", "break"}
    nonverb -= {"turn", "carry", "look", "work", "follow", "pick", "leave", "hold", "break", "scale", "cut", "make", "warm"}
    cnt = {"C": collections.Counter(), "J": collections.Counter()}
    dfc = {"C": collections.Counter(), "J": collections.Counter()}
    ex = collections.defaultdict(lambda: {"C": [], "J": []})
    for d in docs:
        local = collections.Counter()
        for s, _, _ in d.sentences:
            toks = [w.lower() for w in WORD_RX.findall(PLACE_RX.sub(" , ", s))]
            for i in range(len(toks) - 1):
                if toks[i + 1] in parts and toks[i] not in nonverb and toks[i].isalpha() and len(toks[i]) > 2:
                    g = toks[i] + " " + toks[i + 1]
                    local[g] += 1
                    if len(ex[g][d.corpus]) < 50:
                        ex[g][d.corpus].append((d.id, trim(s)))
        cnt[d.corpus].update(local)
        for g in local:
            dfc[d.corpus][g] += 1
    tw = {c: sum(d.n_words for d in docs if d.corpus == c) for c in "CJ"}
    nd = {c: sum(1 for d in docs if d.corpus == c) for c in "CJ"}
    rows = []
    for g in set(cnt["C"]) | set(cnt["J"]):
        if dfc["C"][g] + dfc["J"][g] < 4:
            continue
        rows.append({"bigram": g, "rate_C": round(1e4 * cnt["C"][g] / tw["C"], 2),
                     "rate_J": round(1e4 * cnt["J"][g] / tw["J"], 2),
                     "docfreq_C": round(dfc["C"][g] / nd["C"], 3), "docfreq_J": round(dfc["J"][g] / nd["J"], 3),
                     "example_C": (ex[g]["C"][0][1] if ex[g]["C"] else ""),
                     "example_J": (ex[g]["J"][0][1] if ex[g]["J"] else "")})
    rows.sort(key=lambda r: -(r["docfreq_C"] + r["docfreq_J"]))
    return rows


AUX = {"is", "was", "are", "were", "be", "been", "being", "has", "have", "had", "can", "could",
       "may", "might", "will", "would", "should", "must", "does", "did", "do"}
VERBISH = AUX | set("""suggests suggest indicates indicate shows show demonstrates demonstrate means mean
allows allow enables enable leads lead makes make gives give provides provide implies imply motivates
motivate highlights highlight confirms confirm reveals reveal raises raise ensures ensure yields yield
helps help explains explain includes include requires require reduces reduce increases increase improves
improve introduces introduce becomes become led resulted made gave provided implied motivated highlighted
confirmed revealed showed suggested indicated demonstrated allowed enabled ensured yielded helped explained
required reduced increased improved introduced became also further then not in turn results resulted
supports support underscores underscore emphasizes emphasize opens open contrasts contrasts creates create
facilitates facilitate leaves leave holds hold works work happens occurs occur stems arises arise
corresponds correspond""".split()) - {"results"}

TRANSITIONS = re.compile(
    r"^\s*(?:however|moreover|furthermore|in addition|additionally|therefore|thus|hence|consequently|"
    r"accordingly|nevertheless|nonetheless|in contrast|by contrast|conversely|similarly|likewise|"
    r"on the other hand|in particular|specifically|notably|importantly|interestingly|finally|first|second|"
    r"third|next|then|overall|taken together|collectively|in summary|to this end|indeed|instead|"
    r"meanwhile|subsequently|as a result|for example|for instance|in this (?:section|work|paper|study)|"
    r"to (?:further|better|address|investigate|examine|evaluate|assess|test|understand|confirm|determine)|"
    r"this|these|such|that|those|despite|although|while|given|building on|based on|motivated by|inspired by|"
    r"following|beyond|besides|still|yet|also|again|surprisingly|remarkably|crucially|unlike|compared)\b",
    re.I)

PASSIVE_RX = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:(?:not|also|then|further|usually|often|typically|"
    r"generally|first|commonly|widely|subsequently|successfully|significantly|largely|well|\w+ly)\s+){0,2}"
    r"(?:\w+ed|shown|known|found|given|taken|seen|made|done|chosen|drawn|written|held|kept|built|"
    r"set|put|run|left|brought|thought|sought|led|read|met|sent|spent|told|understood|begun|grown|"
    r"thrown|frozen|driven|undertaken|overcome|withdrawn|bound|split|spread|cut|fed|fit|hidden|"
    r"broken|known|laid|paid|sold|won|lost|taught|caught|meant|proven|shaken|stolen|struck|"
    r"swollen|woven|wound|ground|dug|hung|lit|shot|shut|sunk|spun|stuck|torn|worn|arisen|"
    r"forgotten|given|ridden|risen|shrunk|slain|sprung|sworn|thrived)\b", re.I)
PAST_NOT_PART = {"need", "indeed", "embed", "speed", "seed", "feed", "bed", "red", "hundred", "shed",
                 "proceed", "exceed", "succeed", "based", "related", "used", "limited"}


def is_passive_match(m):
    w = m.group(0).split()[-1].lower()
    if w in {"based", "related", "limited", "concerned", "interested", "used", "supposed"}:
        return True  # still passive morphology; keep (documented heuristic)
    return w not in PAST_NOT_PART


def first_word(sent):
    s = PLACE_RX.sub("", sent).lstrip(" ([“\"‘•-–—")
    m = WORD_RX.match(s)
    return m.group(0) if m else None


def first_two(sent):
    s = PLACE_RX.sub("", sent).lstrip(" ([“\"‘•-–—")
    ws = WORD_RX.findall(s)[:2]
    return " ".join(ws) if ws else None


# ---------------------------------------------------------------- headings
CONV = re.compile(
    r"^(?:\d+\s*)?(?:introduction|background|related work[s]?|related literature|literature review|"
    r"prior work|previous work|preliminar(?:y|ies)|problem (?:setting|setup|formulation|statement|definition)|"
    r"(?:experimental |the )?setup|setting|settings|notation|method|methods|methodology|our method|"
    r"proposed method|our approach|approach|materials and methods|materials & methods|"
    r"material and methods|experimental(?: section| procedures| methods| details)?|experiments?|"
    r"experimental results?|empirical (?:results|evaluation|study)|evaluation|results?|"
    r"results and discussions?|results & discussion|discussions?|discussion and conclusions?|"
    r"conclusions?(?: and (?:future work|outlook|limitations|future directions|discussion))?|"
    r"conclusions? and future works?|summary|outlook|limitations?(?: and future work)?|future work|"
    r"broader impacts?|analysis|ablations?(?: stud(?:y|ies))?|implementation(?: details)?|"
    r"datasets?|baselines?|metrics|evaluation metrics|training details|hyperparameters|overview|"
    r"theoretical analysis|theory|main results|statistical analys[ie]s|statistics|study design|"
    r"participants|data collection|data analysis|data sources?|materials|reagents|chemicals|"
    r"characterization|synthesis|cell culture|animals|patients|ethics|computational details|"
    r"computational methods|instrumentation|general procedures?|general information|"
    r"strengths and limitations(?: of this study)?|key findings|principal findings|"
    r"comparison with (?:other|previous) studies|implications|study population|"
    r"outcomes?|measures|procedure|procedures|sample|samples|design|"
    r"(?:experimental|computational|statistical) (?:procedures|methods|details)|"
    r"limitations of (?:the|this) study|preliminaries and notation|problem formulation|"
    r"main contributions|contributions|motivation|discussion and limitations|"
    r"results and analysis|experimental settings?|experimental design|"
    r"conclusions?, limitations?,? and future work)\.?$", re.I)
QUESTION = re.compile(r"\?\s*$|^(?:how|why|what|when|where|which|who|does|do|did|can|could|is|are|should|will|would)\b", re.I)
CATCHY = re.compile(r"all you need|\bmeets?\b|\bmatters?\b|in the wild|for free|revisited|done right|"
                    r"strikes back|^towards?\b|^beyond\b|^rethinking\b|^revisiting\b|^unlocking\b|"
                    r"^demystifying\b|^taming\b|^unveiling\b|^unleashing\b|!|"
                    r"^the (?:good|bad|devil|curse|power|secret)\b|\bcurse of\b|\bdevil\b|\btakeaways?\b|"
                    r"\brecipe\b|\bpuzzle\b|\bmyth\b|\blessons? (?:learned|from)\b", re.I)
DECL_VERBS = set("""is are was were has have can could may does do improves enables enable reveals reveal
requires require promotes promote regulates regulate drives drive mediates mediate controls control
induces induce increases increase reduces reduce affects affect impairs impair determines determine
predicts predict shapes shape underlies underlie limits limit modulates modulate prevents prevent
triggers trigger confers confer protects protect depends depend suppresses suppress enhances enhance
inhibits inhibit activates activate causes cause leads lead allows allow makes make helps help matters
matter outperforms outperform explains explain shows show yields yield scales scale boosts boost
generalizes generalize emerges emerge contributes contribute correlates correlate accelerates accelerate
facilitates facilitate governs govern dictates dictate links link couples couple restricts restrict
sustains sustain maintains maintain coordinates coordinate orchestrates orchestrate encodes encode
supports support recruits recruit binds bind forms form exhibits exhibit displays display undergoes
undergo achieves achieve provides provide learns learn fails fail works work needs need remains remain
persists persist differs differ varies vary associates associated influences influence alters alter
disrupts disrupt restores restore balances balance localizes localize stabilizes stabilize
destabilizes destabilize represses repress shifts shift lowers lower raises raise reflects reflect
converge converges diverge diverges arise arises hurt hurts""".split()) - set("""work works form forms
control controls link links balance balances shift shifts scale scales help helps need needs matter matters
display displays support supports benefit benefits cause causes limit limits shape shapes influence
influences lead yield yields increase reduce associated""".split())
GERUND_EXC = set("""training learning setting sampling imaging sequencing staining modeling modelling
processing screening blotting clustering labeling labelling preprocessing pretraining fine-tuning
finetuning testing cloning housing recording binding mapping scoring encoding docking profiling
tracking matching ranking pruning timing building fitting reasoning planning forecasting prompting
decoding filtering editing understanding computing scaling engineering networking packing pooling
coating spinning casting printing heating cooling drying""".split())
IMPERATIVES = {"use", "make", "let", "consider", "keep", "don't", "do", "stop", "think", "know", "mind", "beware"}


def classify_heading(h):
    t = h.strip().rstrip(".")
    t0 = re.sub(r"^\d+(?:\.\d+)*\s*", "", t)
    toks = WORD_RX.findall(PLACE_RX.sub("X", t0))
    low = [w.lower() for w in toks]
    if not toks:
        return "other"
    if QUESTION.search(t0):
        return "question"
    if CONV.match(t0):
        return "conventional"
    if CATCHY.search(t0):
        return "catchy/rhetorical"
    if re.search(r":\s", t0) or " — " in t0 or " - " in t0:
        return "colon/two-part"
    if len(low) >= 3 and (set(low[1:]) & DECL_VERBS):
        return "declarative sentence"
    if low[0] in IMPERATIVES and len(low) > 1:
        return "imperative/gerund"
    if low[0].endswith("ing") and low[0] not in GERUND_EXC and len(low) > 1:
        return "imperative/gerund"
    if len(low) <= 2:
        return "short label"
    return "descriptive noun phrase"


def heading_case(h):
    ws = [w for w in re.findall(r"[A-Za-z][A-Za-z'-]*", h)]
    small = {"a", "an", "the", "of", "and", "or", "for", "in", "on", "to", "with", "by", "at", "via",
             "from", "as", "vs", "is", "are", "into", "over", "under", "its", "their", "under"}
    content = [w for w in ws[1:] if w.lower() not in small]
    if len(ws) < 3 or not content:
        return None
    caps = sum(1 for w in content if w[0].isupper())
    if caps == len(content):
        return "title"
    if caps / len(content) <= 0.34:
        return "sentence"
    return "mixed"


CANON = [
    ("INTRO", r"^introduction|^background and motivation"),
    ("RELATED", r"related (?:work|literature)|prior work|previous work|literature review"),
    ("PRELIM", r"^background|preliminar|problem (?:setting|setup|formulation|statement|definition)|^setup|notation"),
    ("METHODS", r"^(?:materials and |material and |our |proposed )?method|methodology|^experimental(?: section| procedures)?$|^materials|^approach|^our approach|^proposed approach"),
    ("RESULTS_DISCUSSION", r"^results and discussion|^results & discussion"),
    ("RESULTS", r"^results?$|^main results|^experimental results|^results and analysis"),
    ("EXPERIMENTS", r"^experiment|^evaluation|^empirical"),
    ("DISCUSSION", r"^discussion"),
    ("LIMITATIONS", r"^limitation"),
    ("CONCLUSION", r"^conclusion|^summary|^concluding|^outlook"),
    ("THEORY", r"theor"),
    ("ANALYSIS", r"^analysis|^ablation"),
    ("IMPACT", r"impact|ethic"),
]


def canon(h):
    t = re.sub(r"^\d+(?:\.\d+)*\s*", "", h.strip()).lower()
    for lab, rx in CANON:
        if re.search(rx, t):
            # 'Conclusions and limitations' counts as CONCLUSION, but note limitations separately
            return lab
    return "X"


# ---------------------------------------------------------------- main
def main():
    raws = load_docs()
    docs = [Doc(r) for r in raws]
    docs = [d for d in docs if d.n_words >= 1500]
    C = [d for d in docs if d.corpus == "C"]
    J = [d for d in docs if d.corpus == "J"]
    R = {"corpus": {}, "features": {}, "keyness": {}, "notes": []}

    # composition
    comp = {"C": [], "J": []}
    for d in docs:
        comp[d.corpus].append({"id": d.id, "journal": d.journal, "family": d.family, "field": d.field,
                               "year": d.raw.get("year"), "title": d.raw.get("title"),
                               "url": d.raw.get("url"), "doi": d.raw.get("doi", ""),
                               "words": d.n_words, "sentences": len(d.sentences), "paragraphs": len(d.paras)})
    R["corpus"] = {
        "n_docs_C": len(C), "n_docs_J": len(J),
        "words_C": sum(d.n_words for d in C), "words_J": sum(d.n_words for d in J),
        "sentences_C": sum(len(d.sentences) for d in C), "sentences_J": sum(len(d.sentences) for d in J),
        "by_venue_C": dict(collections.Counter(d.journal for d in C)),
        "by_field_C": dict(collections.Counter(d.field for d in C)),
        "by_field_J": dict(collections.Counter(d.field for d in J)),
        "by_journal_J": dict(collections.Counter(d.journal for d in J)),
        "by_family_J": dict(collections.Counter(d.family for d in J)),
        "by_year_J": dict(collections.Counter(d.raw.get("year") for d in J)),
        "documents": comp,
    }
    feats = R["features"]

    def put(f):
        feats[f["name"]] = f

    # ---------- regex features from lexicon
    for name, cat, desc, rx in L.F:
        f, _ = regex_feature(docs, name, cat, desc, rx)
        put(f)
    for name, rx in L.SYMBOLS.items():
        flags = re.I if name in ("eg", "ie", "etc", "vs", "wrt", "cf", "percent_word", "et_al", "and_or") else 0
        f, _ = regex_feature(docs, "sym_" + name, "punctuation / symbol", L.SYMBOL_LABELS.get(name, name), rx, flags=flags)
        put(f)
    # phrasal verbs
    pv_total = {d.id: 0 for d in docs}
    for phrase, counterpart, gap in L.PHRASAL:
        f, cnt = regex_feature(docs, "pv_" + phrase.replace(" ", "_"), "phrasal / multi-word verb",
                               f"{phrase} (cf. {counterpart})", L.pv(phrase, gap))
        put(f)
    IDIOMATIC = {"find out", "figure out", "come up with", "look into", "point out", "rule out", "boil down to",
                 "end up", "turn out", "break down", "scale up", "speed up", "slow down", "sum up", "narrow down",
                 "pin down", "single out", "spell out", "lay out", "kick off", "roll out", "open up", "zoom in",
                 "dive into", "delve into", "fill in", "filter out", "leave out", "cut off", "wipe out", "give up",
                 "work out", "plug in", "get rid of", "keep track of", "come into play", "stand out", "show up",
                 "go through", "build on", "build upon", "look at", "look for", "think of", "come from", "go beyond"}
    rx_idiom = "|".join(L.pv(p, g) for p, _, g in L.PHRASAL if p in IDIOMATIC)
    f, _ = regex_feature(docs, "pv_ALL_idiomatic", "phrasal / multi-word verb",
                         "all idiomatic verb+particle combinations in the list (excludes carry out, account for, give rise to, ...)", rx_idiom)
    put(f)
    rx_formal = "|".join(L.pv(p, g) for p, _, g in L.PHRASAL if p not in IDIOMATIC)
    f, _ = regex_feature(docs, "pv_ALL_formal", "phrasal / multi-word verb",
                         "formal multi-word verbs accepted in journals (carry out, account for, give rise to, take into account, ...)", rx_formal)
    put(f)
    for v in L.LATINATE:
        f, _ = regex_feature(docs, "lat_" + v, "single-word (Latinate) verb", v, L.lat_re(v))
        put(f)
    R["particle_bigrams"] = particle_bigrams(docs)[:150]

    # ---------- significance-linked 'significant'
    sig_stat = re.compile(r"\bp\s*[<=>≤]|\bp-?value|\bP\s*[<=>]|statistic|confidence interval|\bCI\b|t-test|anova|wilcoxon", re.I)
    cnt_s, cnt_ns = {}, {}
    exs = {"C": [], "J": []}
    exns = {"C": [], "J": []}
    for d in docs:
        a = b = 0
        for s, _, _ in d.sentences:
            for m in re.finditer(r"\bsignificant(?:ly)?\b", s, re.I):
                if sig_stat.search(s) or re.search(r"statistically", s, re.I):
                    a += 1
                    exs[d.corpus].append((d.id, trim(s, m.start())))
                else:
                    b += 1
                    exns[d.corpus].append((d.id, trim(s, m.start())))
        cnt_s[d.id], cnt_ns[d.id] = a, b
    put(summarize("significant_with_stats", "booster / promotional",
                  "significant(ly) in a sentence that also reports a statistical test / p value / CI",
                  docs, cnt_s, lambda d: d.n_words, examples=exs))
    put(summarize("significant_without_stats", "booster / promotional",
                  "significant(ly) with no statistical test in the same sentence (non-technical intensifier)",
                  docs, cnt_ns, lambda d: d.n_words, examples=exns))

    # ---------- first person, passive, tense
    def count_per_doc(fn):
        return {d.id: fn(d) for d in docs}

    we_rx = re.compile(r"\b(?:we|our|us|ours|ourselves)\b", re.I)
    i_rx = re.compile(r"\b(?:my|me)\b|(?<![A-Za-z] )\bI (?:am|have|was|will|would|think|believe|argue|use|used|found|propose|show|do|did)\b")
    put(regex_feature(docs, "first_person_plural", "first person", "we/our/us/ours per 10k words", we_rx.pattern)[0])
    put(regex_feature(docs, "we", "first person", "'we' per 10k words", r"\bwe\b")[0])
    put(regex_feature(docs, "our", "first person", "'our' per 10k words", r"\bour\b")[0])
    put(regex_feature(docs, "first_person_singular", "first person", "I/my/me per 10k words", i_rx.pattern, flags=0)[0])
    ex = {"C": [], "J": []}
    cnt = {}
    for d in docs:
        c = 0
        for s, _, _ in d.sentences:
            if re.search(r"\bwe\b", s, re.I):
                c += 1
        cnt[d.id] = c
    put(summarize("sentences_with_we", "first person", "share of sentences containing 'we' (per 1,000 sentences)",
                  docs, cnt, lambda d: len(d.sentences), unit="per 1,000 sentences", scale=1e3))
    cnt = {d.id: sum(1 for s, _, _ in d.sentences if first_word(s) in ("We",)) for d in docs}
    exw = {c: [(d.id, trim(s)) for d in docs if d.corpus == c for s, _, _ in d.sentences if first_word(s) == "We"][:400] for c in "CJ"}
    put(summarize("sentence_initial_We", "first person", "sentences beginning with 'We' (per 1,000 sentences)",
                  docs, cnt, lambda d: len(d.sentences), unit="per 1,000 sentences", scale=1e3, examples=exw))
    # passive
    cntp, exp = {}, {"C": [], "J": []}
    cntps = {}
    for d in docs:
        c = cs = 0
        for s, _, _ in d.sentences:
            ms = [m for m in PASSIVE_RX.finditer(s) if is_passive_match(m)]
            c += len(ms)
            if ms:
                cs += 1
                if len(exp[d.corpus]) < 300:
                    exp[d.corpus].append((d.id, trim(s, ms[0].start())))
        cntp[d.id], cntps[d.id] = c, cs
    put(summarize("passive_constructions", "voice", "be + (adverb) + past participle per 10k words (heuristic)",
                  docs, cntp, lambda d: d.n_words, examples=exp))
    put(summarize("passive_sentence_share", "voice", "sentences with >=1 passive construction (per 1,000 sentences)",
                  docs, cntps, lambda d: len(d.sentences), unit="per 1,000 sentences", scale=1e3))
    # tense after 'we'
    PAST_IRR = {"found", "made", "used", "took", "gave", "showed", "chose", "built", "ran", "saw", "sought",
                "kept", "held", "set", "put", "led", "began", "grew", "drew", "wrote", "brought", "thought"}
    we_past, we_pres = {}, {}
    exwp, exwpr = {"C": [], "J": []}, {"C": [], "J": []}
    for d in docs:
        a = b = 0
        for s, _, _ in d.sentences:
            for m in re.finditer(r"\bwe\s+(?:also\s+|further\s+|then\s+|first\s+|next\s+|additionally\s+|thus\s+|therefore\s+)?([a-z]+)\b", s, re.I):
                v = m.group(1).lower()
                if v in AUX or v in ("also", "not"):
                    if v in ("was", "were", "had", "did"):
                        a += 1
                    elif v in ("is", "are", "has", "have", "do", "does", "can", "will"):
                        b += 1
                    continue
                if (v.endswith("ed") and v not in PAST_NOT_PART) or v in PAST_IRR:
                    a += 1
                    exwp[d.corpus].append((d.id, trim(s, m.start())))
                elif v.isalpha():
                    b += 1
                    exwpr[d.corpus].append((d.id, trim(s, m.start())))
        we_past[d.id], we_pres[d.id] = a, b
    put(summarize("we_past_tense", "tense", "we + past-tense verb (we found, we observed)", docs, we_past,
                  lambda d: d.n_words, examples=exwp))
    put(summarize("we_present_tense", "tense", "we + present/base verb (we find, we propose, we can)", docs, we_pres,
                  lambda d: d.n_words, examples=exwpr))
    share = {}
    for d in docs:
        t = we_past[d.id] + we_pres[d.id]
        share[d.id] = we_past[d.id] / t if t else None
    R["we_tense_past_share"] = {c: {"pooled": round(sum(we_past[d.id] for d in docs if d.corpus == c) /
                                                   max(1, sum(we_past[d.id] + we_pres[d.id] for d in docs if d.corpus == c)), 3),
                                    "median_doc": round(statistics.median([share[d.id] for d in docs if d.corpus == c and share[d.id] is not None]), 3)}
                                for c in "CJ"}
    f, cnt_isare = regex_feature(docs, "copula_present", "tense", "is/are per 10k words", r"\b(?:is|are)\b", flags=0)
    put(f)
    f, cnt_waswere = regex_feature(docs, "copula_past", "tense", "was/were per 10k words", r"\b(?:was|were)\b", flags=0)
    put(f)
    # verbs after 'we'
    wv = {"C": collections.Counter(), "J": collections.Counter()}
    wvdf = {"C": collections.Counter(), "J": collections.Counter()}
    for d in docs:
        local = collections.Counter()
        for s, _, _ in d.sentences:
            for m in re.finditer(r"\bwe\s+([a-z]+)\b", s, re.I):
                local[m.group(1).lower()] += 1
        wv[d.corpus].update(local)
        for k in local:
            wvdf[d.corpus][k] += 1
    tw = {c: sum(d.n_words for d in docs if d.corpus == c) for c in "CJ"}
    R["we_verbs"] = {c: [{"verb": v, "rate": round(1e4 * n / tw[c], 2),
                          "docfreq": round(wvdf[c][v] / (len(C) if c == "C" else len(J)), 2)}
                         for v, n in wv[c].most_common(40)] for c in "CJ"}

    # ---------- sentence and paragraph length
    def lens(ds):
        return [len(words(s)) for d in ds for s, _, it in d.sentences if not it]
    sl = {}
    for c, ds in (("C", C), ("J", J)):
        L_ = lens(ds)
        doc_means = [statistics.mean([len(words(s)) for s, _, it in d.sentences if not it] or [0]) for d in ds]
        pl = [sum(1 for s in d.sentences if s[1] == pi) for d in ds for pi, p in enumerate(d.paras) if not p["item"]]
        pw = [len(words(p["text"])) for d in ds for p in d.paras if not p["item"]]
        sl[c] = {"sent_mean": round(statistics.mean(L_), 2), "sent_median": statistics.median(L_),
                 "sent_sd": round(statistics.pstdev(L_), 2),
                 "share_gt40": round(sum(1 for x in L_ if x > 40) / len(L_), 3),
                 "share_lt10": round(sum(1 for x in L_ if x < 10) / len(L_), 3),
                 "doc_mean_sentence_length_median": round(statistics.median(doc_means), 2),
                 "para_mean_sentences": round(statistics.mean(pl), 2), "para_median_sentences": statistics.median(pl),
                 "para_mean_words": round(statistics.mean(pw), 1), "para_median_words": statistics.median(pw),
                 "one_sentence_para_share": round(sum(1 for x in pl if x == 1) / len(pl), 3),
                 "list_item_para_share": round(sum(1 for d in ds for p in d.paras if p["item"]) /
                                               sum(len(d.paras) for d in ds), 3),
                 "doc_words_median": statistics.median([d.n_words for d in ds])}
    auc_sl = mwu([statistics.mean([len(words(s)) for s, _, it in d.sentences if not it] or [0]) for d in C],
                 [statistics.mean([len(words(s)) for s, _, it in d.sentences if not it] or [0]) for d in J])
    sl["auc_doc_mean_sentence_length"] = auc_sl
    pls = lambda d: [sum(1 for s in d.sentences if s[1] == pi) for pi, p in enumerate(d.paras) if not p["item"]]  # noqa
    sl["auc_doc_mean_para_sentences"] = mwu([statistics.mean(pls(d) or [0]) for d in C], [statistics.mean(pls(d) or [0]) for d in J])
    sl["auc_doc_one_sentence_para_share"] = mwu(
        [sum(1 for x in pls(d) if x == 1) / max(1, len(pls(d))) for d in C],
        [sum(1 for x in pls(d) if x == 1) / max(1, len(pls(d))) for d in J])
    sl["auc_doc_list_item_share"] = mwu(
        [sum(1 for p in d.paras if p["item"]) / max(1, len(d.paras)) for d in C],
        [sum(1 for p in d.paras if p["item"]) / max(1, len(d.paras)) for d in J])
    R["lengths"] = sl

    # nominalisation density and word length
    nom_rx = re.compile(r"\b[a-z]{3,}(?:tion|tions|sion|sions|ment|ments|ness|ity|ities|ance|ances|ence|ences)\b")
    cnt = count_per_doc(lambda d: sum(len(nom_rx.findall(p["text"])) for p in d.paras))
    put(summarize("nominalisations", "density", "-tion/-ment/-ness/-ity/-ance/-ence nouns per 10k words", docs, cnt, lambda d: d.n_words))
    wl = {c: statistics.mean([len(w) for d in ds for p in d.paras for w in words(p["text"]) if w.isalpha()]) for c, ds in (("C", C), ("J", J))}
    R["mean_word_length"] = {k: round(v, 3) for k, v in wl.items()}

    # ---------- emphasis, footnotes, citations
    for key, desc in (("n_bold", "bold spans in running prose"), ("n_italic", "italic/emph spans in running prose (JATS italic includes gene/species names)"),
                      ("n_footnote", "footnotes"), ("n_math", "inline maths")):
        cnt = count_per_doc(lambda d, k=key: sum(p.get(k, 0) for p in d.paras))
        ex = {"C": [], "J": []}
        if key == "n_bold":
            for d in docs:
                for p in d.paras:
                    for b in p.get("bold", [])[:2]:
                        if re.search(r"[A-Za-z]{3}", b):
                            ex[d.corpus].append((d.id, b))
        put(summarize("fmt_" + key[2:], "typography", desc, docs, cnt, lambda d: d.n_words, examples=ex))
    lead = {}
    exl = {"C": [], "J": []}
    for d in docs:
        c = 0
        for p in d.paras:
            bl = [b for b in p.get("bold", []) if b]
            if bl and p["text"].startswith(bl[0][:20]) and not p["item"]:
                c += 1
                exl[d.corpus].append((d.id, trim(p["text"], None, 20)))
        lead[d.id] = c
    put(summarize("bold_leadin_paragraphs", "typography", "paragraphs that begin with a bold lead-in phrase (per 100 paragraphs)",
                  docs, lead, lambda d: len(d.paras), unit="per 100 paragraphs", scale=100, examples=exl))
    runin = {d.id: sum(1 for h in d.headings if h.get("runin")) for d in docs}
    put(summarize("runin_headings", "typography", "run-in paragraph headings (\\paragraph{...}) per 10k words", docs, runin, lambda d: d.n_words))
    cpp = {d.id: sum(1 for p in d.paras if p.get("n_cite", 0) > 0) for d in docs}
    put(summarize("paragraphs_with_citation", "citation", "share of paragraphs with >=1 citation (per 100 paragraphs)",
                  docs, cpp, lambda d: len(d.paras), unit="per 100 paragraphs", scale=100))
    ncl = {d.id: sum(p["text"].count("[CIT]") + len(re.findall(r"\bet al\.", p["text"])) for p in d.paras) for d in docs}
    put(summarize("citation_clusters", "citation", "citation clusters per 10k words ([CIT] markers after merging adjacent references, plus textual 'et al.' citations)",
                  docs, ncl, lambda d: d.n_words))
    ncite = {d.id: sum(p.get("n_cite", 0) for p in d.paras) for d in docs}
    put(summarize("citations", "citation", "citation elements per 10k words (C: one \\cite command; J: one xref, so J is inflated for ranges)",
                  docs, ncite, lambda d: d.n_words))

    # ---------- sentence openers
    op = {"C": collections.Counter(), "J": collections.Counter()}
    op2 = {"C": collections.Counter(), "J": collections.Counter()}
    opdf = {"C": collections.Counter(), "J": collections.Counter()}
    nsent = {"C": 0, "J": 0}
    for d in docs:
        local = set()
        for s, _, _ in d.sentences:
            w = first_word(s)
            if not w:
                continue
            nsent[d.corpus] += 1
            op[d.corpus][w] += 1
            local.add(w)
            ft = first_two(s)
            if ft:
                op2[d.corpus][ft] += 1
        for w in local:
            opdf[d.corpus][w] += 1
    nd = {"C": len(C), "J": len(J)}
    rows = []
    for w in set(op["C"]) | set(op["J"]):
        a, b = op["C"][w], op["J"][w]
        if a + b < 25:
            continue
        rows.append({"opener": w, "per1000_C": round(1e3 * a / nsent["C"], 2), "per1000_J": round(1e3 * b / nsent["J"], 2),
                     "ratio": round((1e3 * a / nsent["C"] + EPS) / (1e3 * b / nsent["J"] + EPS), 2),
                     "docfreq_C": round(opdf["C"][w] / nd["C"], 2), "docfreq_J": round(opdf["J"][w] / nd["J"], 2),
                     "G2": round(g2(a, b, nsent["C"], nsent["J"]), 1)})
    rows.sort(key=lambda r: -(r["per1000_C"] + r["per1000_J"]))
    R["openers"] = {"top": rows[:60],
                    "top2_C": [{"opener": k, "per1000": round(1e3 * v / nsent["C"], 2)} for k, v in op2["C"].most_common(40)],
                    "top2_J": [{"opener": k, "per1000": round(1e3 * v / nsent["J"], 2)} for k, v in op2["J"].most_common(40)]}
    # bare demonstratives
    bare, demo = {}, {}
    exb = {"C": [], "J": []}
    for d in docs:
        a = b = 0
        for s, _, _ in d.sentences:
            ws = WORD_RX.findall(PLACE_RX.sub("", s).lstrip(" ([“\"‘"))
            if ws and ws[0] in ("This", "These"):
                b += 1
                if len(ws) > 1 and (ws[1].lower() in VERBISH):
                    a += 1
                    exb[d.corpus].append((d.id, trim(s)))
        bare[d.id], demo[d.id] = a, b
    put(summarize("bare_this_these", "sentence opener", "sentence-initial This/These directly followed by a verb (no noun), per 1,000 sentences",
                  docs, bare, lambda d: len(d.sentences), unit="per 1,000 sentences", scale=1e3, examples=exb))
    put(summarize("this_these_initial", "sentence opener", "sentence-initial This/These (any), per 1,000 sentences",
                  docs, demo, lambda d: len(d.sentences), unit="per 1,000 sentences", scale=1e3))
    for w in ("And", "But", "So", "Yet", "Also", "Or", "Plus", "Still"):
        cnt = {d.id: sum(1 for s, _, _ in d.sentences if first_word(s) == w) for d in docs}
        exw = {"C": [(d.id, trim(s)) for d in C for s, _, _ in d.sentences if first_word(s) == w][:200],
               "J": [(d.id, trim(s)) for d in J for s, _, _ in d.sentences if first_word(s) == w][:200]}
        put(summarize(f"initial_{w}", "sentence opener", f"sentence-initial '{w}' per 1,000 sentences",
                      docs, cnt, lambda d: len(d.sentences), unit="per 1,000 sentences", scale=1e3, examples=exw))

    # ---------- headings
    H = {"C": [], "J": []}
    for d in docs:
        for h in d.headings:
            if h.get("runin"):
                continue
            H[d.corpus].append((d, h))
    hs = {}
    for c in "CJ":
        cls = collections.Counter()
        cls_l1 = collections.Counter()
        ex = collections.defaultdict(list)
        case = collections.Counter()
        for d, h in H[c]:
            k = classify_heading(h["text"])
            cls[k] += 1
            if h["level"] == 1:
                cls_l1[k] += 1
            ex[k].append(f'{h["text"]}  [{d.id}]')
            cs = heading_case(h["text"])
            if cs:
                case[cs] += 1
        tot = sum(cls.values())
        tot1 = sum(cls_l1.values())
        hs[c] = {"n_headings": tot, "n_docs": nd[c],
                 "headings_per_doc": round(tot / nd[c], 2),
                 "runin_headings_per_doc": round(sum(1 for d in (C if c == "C" else J) for h in d.headings if h.get("runin")) / nd[c], 2),
                 "class_share_all": {k: round(v / tot, 3) for k, v in cls.most_common()},
                 "class_share_level1": {k: round(v / tot1, 3) for k, v in cls_l1.most_common()},
                 "case_share": {k: round(v / sum(case.values()), 3) for k, v in case.most_common()},
                 "examples": {k: RNG.sample(v, min(8, len(v))) for k, v in ex.items()}}
        # docs with at least one declarative / question / catchy subheading
        for k in ("declarative sentence", "question", "catchy/rhetorical", "colon/two-part", "imperative/gerund", "descriptive noun phrase"):
            hs[c][f"docfreq_{k}"] = round(sum(1 for d in (C if c == "C" else J)
                                              if any(classify_heading(h["text"]) == k for h in d.headings if not h.get("runin"))) / nd[c], 3)
    # per J field / family
    by = {}
    for key in ("field", "family"):
        groups = collections.defaultdict(list)
        for d in J:
            groups[getattr(d, key)].append(d)
        for g, ds in groups.items():
            cls = collections.Counter(classify_heading(h["text"]) for d in ds for h in d.headings if not h.get("runin"))
            tot = sum(cls.values()) or 1
            by[f"{key}:{g}"] = {"n_docs": len(ds), "n_headings": tot,
                                "share": {k: round(v / tot, 3) for k, v in cls.most_common()},
                                "docfreq_declarative": round(sum(1 for d in ds if any(classify_heading(h["text"]) == "declarative sentence" for h in d.headings)) / len(ds), 2)}
    hs["J_by_group"] = by
    # top-level sequences
    seqs = {"C": collections.Counter(), "J": collections.Counter()}
    presence = {"C": collections.Counter(), "J": collections.Counter()}
    l1names = {"C": collections.Counter(), "J": collections.Counter()}
    for d in docs:
        labs = []
        tops = [h["text"] for h in d.headings if h["level"] == 1 and not ADMIN_RE.search(h["text"])]
        for t in tops:
            l1names[d.corpus][re.sub(r"\s+", " ", t.strip().lower())] += 1
            lab = canon(t)
            if not labs or labs[-1] != lab:
                labs.append(lab)
        seqs[d.corpus][" / ".join(labs)] += 1
        flags = set(labs)
        if any(re.search(r"limitation", t, re.I) for t in tops):
            flags.add("LIMITATIONS(any heading)")
        if any(re.search(r"conclu", t, re.I) for t in tops):
            flags.add("CONCLUSION(any heading)")
        if any(re.search(r"limitation", h["text"], re.I) for h in d.headings):
            flags.add("LIMITATIONS(heading at any level)")
        if any(re.search(r"related (?:work|literature)|prior work", h["text"], re.I) for h in d.headings):
            flags.add("RELATED(heading at any level)")
        for f_ in flags:
            presence[d.corpus][f_] += 1
        if d.paras and d.headings and d.blocks[0]["type"] == "para":
            presence[d.corpus]["UNTITLED_OPENING"] += 1
    hs["top_level_sequences"] = {c: [{"seq": k, "n": v} for k, v in seqs[c].most_common(15)] for c in "CJ"}
    hs["section_presence"] = {c: {k: round(v / nd[c], 3) for k, v in presence[c].most_common()} for c in "CJ"}
    hs["top_level_names"] = {c: [{"name": k, "docfreq": round(v / nd[c], 3)} for k, v in l1names[c].most_common(30)] for c in "CJ"}
    # methods position: share of J docs where METHODS comes after RESULTS
    pos = {"C": collections.Counter(), "J": collections.Counter()}
    for d in docs:
        labs = [canon(h["text"]) for h in d.headings if h["level"] == 1]
        if "METHODS" in labs:
            mi = labs.index("METHODS")
            later = any(l in ("RESULTS", "RESULTS_DISCUSSION", "EXPERIMENTS") for l in labs[:mi])
            pos[d.corpus]["methods_after_results" if later else "methods_before_results"] += 1
        else:
            pos[d.corpus]["no_methods_heading"] += 1
    hs["methods_position"] = {c: dict(pos[c]) for c in "CJ"}
    hs["heading_words_mean"] = {c: round(statistics.mean([len(words(h["text"])) for d, h in H[c]]), 2) for c in "CJ"}
    hs["heading_with_coined_name"] = {}
    for c in "CJ":
        n = 0
        exs_ = []
        for d, h in H[c]:
            if re.search(r"\b[A-Z][a-z]+[A-Z][A-Za-z0-9]*\b|\b[A-Z]{2,}[a-z]*-?[A-Z0-9]+\b", h["text"]) and not CONV.match(h["text"]):
                n += 1
                exs_.append(f'{h["text"]} [{d.id}]')
        hs["heading_with_coined_name"][c] = {"share": round(n / max(1, len(H[c])), 3), "examples": exs_[:8]}
    R["headings"] = hs

    # ---------- introductions
    intro = {}
    contrib_rx = re.compile(r"\b(?:our|the) (?:main |key |primary |major |core |technical )?contributions?\b|"
                            r"\bwe (?:make|summarize) (?:the following|our|three|two|four) (?:main |key )?contributions?\b|"
                            r"\bcontributions? (?:of this (?:paper|work)|are (?:as follows|summarized|threefold|twofold))|"
                            r"\b(?:in summary|to summarize|to sum up|overall), (?:our|we|this (?:paper|work))\b|"
                            r"\b(?:threefold|twofold|fourfold)\b", re.I)
    roadmap_rx = re.compile(r"\b(?:the )?(?:rest|remainder) of (?:this|the) (?:paper|article|work)\b|is (?:organized|structured) as follows|"
                            r"\bin section\s*\d|\bsection\s*\d\s+(?:describes|presents|introduces|discusses|reviews|provides|concludes|details)", re.I)
    herewe_rx = re.compile(r"\bhere,? we\b|\bin (?:this|the present) (?:study|work|paper|article|report),? we\b|\bthis (?:study|work|paper) (?:aims|aimed|reports|describes|presents)|\bwe (?:here|therefore) ", re.I)
    for c, ds in (("C", C), ("J", J)):
        stats = collections.Counter()
        n_with_intro = 0
        exs_ = collections.defaultdict(list)
        intro_words, intro_paras = [], []
        we_first_para = 0
        for d in ds:
            # intro = paragraphs whose top-level heading matches introduction/background; else the
            # paragraphs before the first top-level heading (untitled opening), else first section
            ip = [p for p in d.paras if p.get("top") and re.match(r"\s*(?:\d+\s*)?(?:introduction|background)", p["top"], re.I)
                  and p["sec_idx"] == min(q["sec_idx"] for q in d.paras if q.get("top") and re.match(r"\s*(?:\d+\s*)?(?:introduction|background)", q["top"], re.I))]
            if not ip:
                ip = [p for p in d.paras if p.get("sec_idx", 0) == -1]
                if ip:
                    stats["intro_untitled"] += 1
            if not ip:
                continue
            n_with_intro += 1
            txt = " ".join(p["text"] for p in ip)
            intro_words.append(len(words(txt)))
            intro_paras.append(len([p for p in ip if not p["item"]]))
            if any(p["item"] for p in ip):
                stats["has_list"] += 1
                exs_["has_list"].append((d.id, trim(next(p["text"] for p in ip if p["item"]))))
            m = contrib_rx.search(txt)
            if m:
                stats["contribution_statement"] += 1
                exs_["contribution_statement"].append((d.id, trim(txt[max(0, m.start() - 80): m.end() + 120])))
            if any(p["item"] for p in ip) and m:
                stats["contribution_list"] += 1
            first = split_sentences(ip[0]["text"])[0] if ip[0]["text"] else ""
            if re.match(r"\s*(?:in this (?:paper|work|study)|we\b|our\b)", first, re.I):
                stats["opens_with_we_or_this_paper"] += 1
                exs_["opens_with_we_or_this_paper"].append((d.id, trim(first)))
            if re.search(r"\b(?:we|our)\b", ip[0]["text"], re.I):
                we_first_para += 1
            last_np = [p for p in ip if not p["item"]]
            last = last_np[-1]["text"] if last_np else ip[-1]["text"]
            if roadmap_rx.search(txt):
                stats["roadmap_anywhere"] += 1
            if roadmap_rx.search(last):
                stats["roadmap_last_paragraph"] += 1
                exs_["roadmap_last_paragraph"].append((d.id, trim(last[roadmap_rx.search(last).start():])))
            if herewe_rx.search(last):
                stats["here_we_in_last_paragraph"] += 1
                exs_["here_we_in_last_paragraph"].append((d.id, trim(last[herewe_rx.search(last).start():])))
            fig_rx = re.compile(r"\b(?:fig\.?|figure)\s*\d", re.I)
            if fig_rx.search(txt):
                stats["intro_refers_to_figure"] += 1
            cits = sum(p["text"].count("[CIT]") + len(re.findall(r"\bet al\.", p["text"])) for p in ip)
            stats["_intro_paras"] += len(ip)
            stats["_intro_paras_cited"] += sum(1 for p in ip if p.get("n_cite", 0) > 0)
            stats["_cite_total"] += cits
            if re.search(r"\b(?:to (?:the best of )?our knowledge|for the first time|the first (?:to|work|method|study))\b", txt, re.I):
                stats["priority_claim"] += 1
                mm = re.search(r"\b(?:to (?:the best of )?our knowledge|for the first time|the first (?:to|work|method|study))\b", txt, re.I)
                exs_["priority_claim"].append((d.id, trim(txt[max(0, mm.start() - 60): mm.end() + 100])))
        intro[c] = {"n_docs_with_intro": n_with_intro,
                    **{k: round(v / n_with_intro, 3) for k, v in stats.items() if not k.startswith("_")},
                    "we_or_our_in_first_paragraph": round(we_first_para / n_with_intro, 3),
                    "intro_words_median": statistics.median(intro_words),
                    "intro_paragraphs_median": statistics.median(intro_paras),
                    "citation_clusters_per_1000_intro_words": round(1e3 * stats["_cite_total"] / sum(intro_words), 2),
                    "intro_paragraphs_with_citation_share": round(stats["_intro_paras_cited"] / max(1, stats["_intro_paras"]), 3),
                    "examples": {k: [{"doc": a, "text": b} for a, b in v[:3]] for k, v in exs_.items()}}
    R["introductions"] = intro

    # ---------- cohesion and repetition
    METHODS_RX = re.compile(r"method|experimental|materials|procedure|star|setup|implementation|details", re.I)

    def doc_rep(d):
        """Repeated 4-gram tokens per 10k words: prose outside Methods-type
        sections, 4-grams with digits or only stop words ignored."""
        toks = [w.lower() for p in d.paras if not METHODS_RX.search(p.get("top") or "")
                for w in words(p["text"])]
        grams = collections.Counter(tuple(toks[i:i + 4]) for i in range(len(toks) - 3)
                                    if not all(t in STOP for t in toks[i:i + 4])
                                    and not any(ch.isdigit() for t in toks[i:i + 4] for ch in t))
        return 1e4 * sum(v - 1 for v in grams.values() if v > 1) / max(1, len(toks))

    coh = {}
    for c, ds in (("C", C), ("J", J)):
        ov, trans, tot_p = [], 0, 0
        rep = []
        for d in ds:
            prev = None
            for p in d.paras:
                if p["item"]:
                    prev = None
                    continue
                cw = {w.lower() for w in words(p["text"]) if len(w) > 3 and w.lower() not in STOP and w.isalpha()}
                if prev is not None and prev[1] == p.get("sec") and cw and prev[0]:
                    ov.append(len(cw & prev[0]) / len(cw | prev[0]))
                prev = (cw, p.get("sec"))
                tot_p += 1
                if TRANSITIONS.match(PLACE_RX.sub("", p["text"])):
                    trans += 1
            rep.append(doc_rep(d))
        coh[c] = {"adjacent_paragraph_jaccard_mean": round(statistics.mean(ov), 4),
                  "adjacent_paragraph_jaccard_median": round(statistics.median(ov), 4),
                  "paragraphs_opening_with_transition_share": round(trans / tot_p, 3),
                  "repeated_4gram_note": "non-Methods prose; 4-grams with digits or only stop words ignored",
                  "repeated_4gram_tokens_per_10k_median": round(statistics.median(rep), 1),
                  "repeated_4gram_tokens_per_10k_mean": round(statistics.mean(rep), 1)}
    # AUC for repetition and cohesion

    def doc_jac(d):
        ov, prev = [], None
        for p in d.paras:
            if p["item"]:
                prev = None
                continue
            cw = {w.lower() for w in words(p["text"]) if len(w) > 3 and w.lower() not in STOP and w.isalpha()}
            if prev is not None and prev[1] == p.get("sec") and cw and prev[0]:
                ov.append(len(cw & prev[0]) / len(cw | prev[0]))
            prev = (cw, p.get("sec"))
        return statistics.mean(ov) if ov else 0
    coh["auc_repeated_4grams"] = mwu([doc_rep(d) for d in C], [doc_rep(d) for d in J])
    coh["auc_adjacent_jaccard"] = mwu([doc_jac(d) for d in C], [doc_jac(d) for d in J])
    # most repeated non-topic 4-grams (formulaic chunks) per corpus
    for c, ds in (("C", C), ("J", J)):
        g = collections.Counter()
        gdf = collections.Counter()
        for d in ds:
            toks = [w.lower() for p in d.paras for w in words(p["text"])]
            loc = collections.Counter(tuple(toks[i:i + 4]) for i in range(len(toks) - 3))
            g.update(loc)
            for k in loc:
                gdf[k] += 1
        coh[f"top_shared_4grams_{c}"] = [{"ngram": " ".join(k), "docfreq": round(gdf[k] / len(ds), 2)}
                                         for k, _ in sorted(gdf.items(), key=lambda kv: -kv[1])[:40]]
    R["cohesion"] = coh

    # ---------- keyness
    for n in (1, 2, 3):
        R["keyness"][f"{n}gram"] = keyness(docs, n)
        R["keyness"][f"{n}gram_lexical"] = keyness(docs, n, lexical=True, top=150)

    # ---------- per-group summaries for selected features
    sel = ["first_person_plural", "sentences_with_we", "passive_sentence_share", "pv_ALL_idiomatic",
           "sym_em_dash", "sym_colon", "sym_ie", "sym_eg", "boost_significantly", "significant_without_stats",
           "hedge_may", "hedge_suggest", "notably", "importantly", "in_this_paper_we", "here_we",
           "self_our_method", "we_past_tense", "we_present_tense", "copula_past", "not_X_but_Y", "rather_than",
           "bare_this_these", "boost_novel", "boost_state_of_the_art", "verb_leverage", "xref_appendix",
           "runin_headings", "fmt_bold", "nominalisations", "inf_contraction"]
    groups = collections.defaultdict(list)
    for d in docs:
        if d.corpus == "C":
            groups[f"C:{d.raw.get('venue')}"].append(d)
            groups["C:all"].append(d)
        else:
            groups[f"J:field:{d.field}"].append(d)
            groups[f"J:family:{d.family}"].append(d)
            groups["J:all"].append(d)
    pg = {}
    sent_feats = {"sentences_with_we", "passive_sentence_share", "bare_this_these"}
    # recompute per-doc counts quickly for the selected features
    per_doc = {}
    for name in sel:
        f = feats.get(name)
        if not f:
            continue
        per_doc[name] = None
    # simple recomputation via regex/lexicon for regex features; others via stored helpers
    lex = {n: (rx, re.I) for n, _, _, rx in L.F}
    lex.update({"sym_" + k: (v, re.I if k in ("eg", "ie") else 0) for k, v in L.SYMBOLS.items()})
    lex["pv_ALL_idiomatic"] = (rx_idiom, re.I)
    for name in sel:
        row = {}
        for g, ds in sorted(groups.items()):
            if name in lex:
                rx, fl = lex[name]
                crx = re.compile(rx, fl)
                n = sum(len(crx.findall(s)) for d in ds for s, _, _ in d.sentences)
                row[g] = round(1e4 * n / sum(d.n_words for d in ds), 2)
            elif name == "first_person_plural":
                n = sum(len(we_rx.findall(s)) for d in ds for s, _, _ in d.sentences)
                row[g] = round(1e4 * n / sum(d.n_words for d in ds), 1)
            elif name == "sentences_with_we":
                n = sum(1 for d in ds for s, _, _ in d.sentences if re.search(r"\bwe\b", s, re.I))
                row[g] = round(1e3 * n / sum(len(d.sentences) for d in ds), 1)
            elif name == "passive_sentence_share":
                row[g] = round(1e3 * sum(cntps[d.id] for d in ds) / sum(len(d.sentences) for d in ds), 1)
            elif name == "bare_this_these":
                row[g] = round(1e3 * sum(bare[d.id] for d in ds) / sum(len(d.sentences) for d in ds), 2)
            elif name == "we_past_tense":
                row[g] = round(1e4 * sum(we_past[d.id] for d in ds) / sum(d.n_words for d in ds), 2)
            elif name == "we_present_tense":
                row[g] = round(1e4 * sum(we_pres[d.id] for d in ds) / sum(d.n_words for d in ds), 2)
            elif name == "copula_past":
                row[g] = round(1e4 * sum(cnt_waswere[d.id] for d in ds) / sum(d.n_words for d in ds), 1)
            elif name == "runin_headings":
                row[g] = round(1e4 * sum(runin[d.id] for d in ds) / sum(d.n_words for d in ds), 2)
            elif name == "fmt_bold":
                row[g] = round(1e4 * sum(p.get("n_bold", 0) for d in ds for p in d.paras) / sum(d.n_words for d in ds), 2)
            elif name == "nominalisations":
                row[g] = round(1e4 * sum(len(nom_rx.findall(p["text"])) for d in ds for p in d.paras) / sum(d.n_words for d in ds), 1)
            elif name == "significant_without_stats":
                row[g] = round(1e4 * sum(cnt_ns[d.id] for d in ds) / sum(d.n_words for d in ds), 2)
        row["_n"] = {g: len(ds) for g, ds in groups.items()}
        pg[name] = row
    # sentence length by group
    pg["mean_sentence_length"] = {g: round(statistics.mean([len(words(s)) for d in ds for s, _, it in d.sentences if not it]), 1)
                                  for g, ds in sorted(groups.items())}
    pg["contribution_statement_in_intro"] = None  # filled in report from per-doc
    R["per_group"] = pg
    R["group_sizes"] = {g: len(ds) for g, ds in sorted(groups.items())}

    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1)
    print("docs", len(C), len(J), "words", R["corpus"]["words_C"], R["corpus"]["words_J"])


if __name__ == "__main__":
    main()
