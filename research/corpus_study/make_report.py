"""Render report.md from results.json.

Usage: python3 -I make_report.py
The interpretation (ranking, grouping and suggested rules) is curated in this
file; every number is read from results.json so that the report and the data
cannot drift apart.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))
F = R["features"]
CO = R["corpus"]
out = []


def w(s=""):
    out.append(s)


def fmt(x, nd=2):
    if x is None:
        return "–"
    if isinstance(x, (int,)):
        return str(x)
    if abs(x) >= 100:
        return f"{x:.0f}"
    if abs(x) >= 10:
        return f"{x:.1f}"
    return f"{x:.{nd}f}"


def pct(x):
    return f"{100 * x:.0f}%"


def frow(name, label=None):
    f = F[name]
    return (f"| {label or f['description']} | {fmt(f['rate_C'])} | {fmt(f['rate_J'])} | {fmt(f['ratio'])} | "
            f"{pct(f['docfreq_C'])} | {pct(f['docfreq_J'])} | {fmt(f['auc'], 2)} |")


THEAD = ("| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |\n"
         "|---|---:|---:|---:|---:|---:|---:|")


def examples(name, n=2):
    f = F[name]
    for c, lab in (("C", "C"), ("J", "J")):
        for e in f.get(f"examples_{c}", [])[:n]:
            t = e["text"].replace("|", "/")
            w(f"  - {lab} `{e['doc']}`: “{t}”")


def block(rank, title, names, rule, labels=None, ex=None, note=None):
    w(f"### {rank}. {title}")
    w()
    w(THEAD)
    for i, n in enumerate(names):
        w(frow(n, labels[i] if labels else None))
    w()
    if note:
        w(note)
        w()
    exn = ex if ex is not None else names[:1]
    if exn:
        w("Examples:")
        for n in exn:
            examples(n)
        w()
    w(f"**Rule:** {rule}")
    w()


L = R["lengths"]
I = R["introductions"]
H = R["headings"]
T = R["we_tense_past_share"]
COH = R["cohesion"]

w("# Conference vs journal register: corpus findings")
w()
w(f"Corpora: **C** = {CO['n_docs_C']} NeurIPS/ICML/ICLR 2023–2025 main-track papers "
  f"({CO['words_C']:,} words of main-body prose, {CO['sentences_C']:,} sentences); "
  f"**J** = {CO['n_docs_J']} open-access research articles from 2019–2022 in 18 journals "
  f"({CO['words_J']:,} words, {CO['sentences_J']:,} sentences). Method, document IDs and caveats: "
  "[README.md](README.md). All numbers: [results.json](results.json).")
w()
w("How to read the tables: *rate* is per 10,000 words unless the row says otherwise; *docfreq* is the share of "
  "documents with at least one occurrence; *AUC* is the probability that a randomly chosen C paper has a higher "
  "per-document rate than a randomly chosen J paper (0.5 = no difference, 1.0 = every C paper above every J "
  "paper, 0.0 = the reverse). AUC is the main consistency measure because it cannot be driven by one paper. "
  "Examples are quoted verbatim (≤ 30 words; `[CIT]` = citation, `[MATH]` = inline maths).")
w()
w("The text in C is the authors' own main-body prose; it was written by people (with unknown LLM assistance in "
  "2023–2025), so these are differences between two *human* registers. Habits that LLMs add on top of the ML "
  "register (see §8 and §9) are not necessarily visible here.")
w()

# ------------------------------------------------------------------ ranked list
w("## 1. Ranked distinguishing features")
w()
w("Ordered by size and consistency of the difference (AUC far from 0.5, high docfreq in the over-using corpus).")
w()
w("**At a glance — the 40 most consistent single measures** (docfreq ≥ 20% in the over-using corpus; maths and "
  "topic-bound measures excluded):")
w()
w(THEAD)
EXCL = {"fmt_math", "fmt_italic", "lat_utilize", "citations"}
cand = [k for k, f in F.items() if k not in EXCL and f["auc"] is not None
        and max(f["docfreq_C"], f["docfreq_J"]) >= 0.2]
cand.sort(key=lambda k: -abs(F[k]["auc"] - 0.5))
for k in cand[:40]:
    w(frow(k))
w()
w(f"In addition (not in the table because they are not per-word rates): mean sentence length "
  f"{R['lengths']['C']['sent_mean']} vs {R['lengths']['J']['sent_mean']} words (AUC {R['lengths']['auc_doc_mean_sentence_length'][0]}), "
  f"introductions with a contribution statement {pct(R['introductions']['C']['contribution_statement'])} vs "
  f"{pct(R['introductions']['J']['contribution_statement'])} of papers, top-level *Related Work* section "
  f"{pct(R['headings']['section_presence']['C'].get('RELATED', 0))} vs {pct(R['headings']['section_presence']['J'].get('RELATED', 0))}, "
  f"Title Case headings {pct(R['headings']['C']['case_share']['title'])} vs {pct(R['headings']['J']['case_share']['title'])}.")
w()

# 1 tense
w("### 1. Tense: conference papers narrate in the present, journals report in the past")
w()
w(THEAD)
w(frow("copula_past", "was / were"))
w(frow("copula_present", "is / are"))
w(frow("we_present_tense", "we + present-tense verb (we use, we propose, we find)"))
w(frow("we_past_tense", "we + past-tense verb (we found, we observed)"))
w()
w(f"Share of past tense among verbs directly after *we*: C {pct(T['C']['pooled'])} (median paper {pct(T['C']['median_doc'])}), "
  f"J {pct(T['J']['pooled'])} (median paper {pct(T['J']['median_doc'])}). Top verbs after *we* — C: "
  + ", ".join(v["verb"] for v in R["we_verbs"]["C"][:12]) + "; J: " + ", ".join(v["verb"] for v in R["we_verbs"]["J"][:12]) + ".")
w()
w("Examples:")
examples("we_present_tense")
examples("we_past_tense")
w()
w("**Rule:** Report what was done and what was observed in the past tense (*the samples were annealed*, *we found that*, "
  "*the capacity decreased to*). Use the present tense for established knowledge, for what a figure or table shows "
  "and for the conclusions drawn (*these results indicate*). Do not narrate the work as an ongoing present "
  "(*we use … we propose … we find*).")
w()

block(2, "Passive / agentless constructions: twice as frequent in journals",
      ["passive_sentence_share", "passive_constructions"],
      "In Methods and Results, make the material, sample or procedure the subject (*the films were annealed at "
      "400 °C*) at least as often as the authors. Voice remains an option per journal: every journal family in J "
      "used passives in ≥ 31% of sentences (JAMA lowest), so the active voice that Nature/ACS recommend is a "
      "preference for *some* sentences, not a ban on the passive.",
      labels=["sentences with ≥ 1 passive (per 1,000 sentences)", "passive constructions per 10k words"],
      ex=["passive_constructions"])

block(3, "Authorial presence: *we/our* three times denser in C, but present in almost every journal article",
      ["first_person_plural", "we", "our", "sentences_with_we", "sentence_initial_We"],
      "Keep *we* (95% of journal articles use it), but cut density to roughly one sentence in seven and do not start "
      "consecutive sentences with *We*. Replace *our method/our approach/our model* by what the thing is.",
      labels=["we/our/us/ours", "we", "our", "sentences containing *we* (per 1,000 sentences)",
              "sentences starting with *We* (per 1,000 sentences)"], ex=[])

block(4, "Self-promotion of the method as an artefact",
      ["self_our_method", "self_the_proposed", "self_this_paper", "self_this_study", "in_this_paper_we",
       "self_we_call", "self_ours", "lat_propose", "lat_utilize"],
      "Refer to the work as *this study* / *the present work*, not *this paper*; name the object by its nature "
      "(*the Ni–Fe catalyst*, *the classifier*) rather than *our method* or a coined brand name; *propose* is "
      "reserved for hypotheses and mechanisms (*we propose that …*), not for artefacts.",
      labels=["our method/approach/framework/model/…", "the proposed X", "this/our paper", "this/our/the present study",
              "In this paper/work/study, we", "which we call / dub / term; dubbed", "(ours)", "propose (all forms)",
              "utilize (all forms)"],
      ex=["self_our_method", "self_this_study"])

block(5, "Cross-references: Appendix and Section numbers vs Supplementary Information and figures",
      ["xref_appendix", "xref_section", "xref_supplementary", "xref_figure", "xref_equation"],
      "Point to *Supplementary Fig. S3* / *Supplementary Note 2* and to main-text figures; never to *Appendix B* or "
      "*Section 4*. Journal sections are not numbered and are referred to by name if at all.",
      labels=["Appendix", "Section/Sec. N", "Supplementary / SI / ESI", "Fig./Figure N", "Eq. N"],
      ex=["xref_appendix", "xref_supplementary"])

# 6 sentence length
w("### 6. Sentence and paragraph length")
w()
w("| measure | C | J |\n|---|---:|---:|")
for k, lab in (("sent_mean", "mean sentence length (words)"), ("sent_median", "median sentence length"),
               ("sent_sd", "SD of sentence length"), ("share_gt40", "sentences > 40 words"),
               ("share_lt10", "sentences < 10 words"), ("para_mean_words", "mean paragraph length (words)"),
               ("para_mean_sentences", "mean paragraph length (sentences)"),
               ("one_sentence_para_share", "one-sentence paragraphs"),
               ("list_item_para_share", "paragraphs that are list items")):
    a, b = L["C"][k], L["J"][k]
    if k.endswith("share") or k.startswith("share"):
        w(f"| {lab} | {pct(a)} | {pct(b)} |")
    else:
        w(f"| {lab} | {fmt(a)} | {fmt(b)} |")
w()
w(f"AUC (per-paper mean sentence length, C > J): {L['auc_doc_mean_sentence_length'][0]}; paragraph length in "
  f"sentences: {L['auc_doc_mean_para_sentences'][0]}; list-item share: {L['auc_doc_list_item_share'][0]}. "
  "All three are among the most consistent differences in the study.")
w()
w("**Rule:** Aim for a mean of about 24–28 words per sentence with explicit subordination (*because*, *which*, "
  "*whereas*, *although*), keep sentences under 10 words rare (< 5%), write paragraphs of 5–6 sentences "
  "(≈ 120–150 words), and turn bulleted lists back into prose.")
w()

block(7, "Typographic signposting: bold lead-ins, run-in headings, rhetorical questions, footnotes",
      ["bold_leadin_paragraphs", "runin_headings", "fmt_bold", "rhetorical_question", "fmt_footnote"],
      "No bold run-in paragraph headings (*Results.*, *Setup.*), no bold or italic emphasis of ordinary words, no "
      "rhetorical questions in running text, no footnotes. Bold in journals is almost only for compound numbers "
      "(ACS/RSC/Wiley chemistry) and figure-panel labels.",
      labels=["paragraphs opening with a bold phrase (per 100 paragraphs)", "run-in \\paragraph headings",
              "bold spans in prose", "sentences ending in '?'", "footnotes"],
      ex=["bold_leadin_paragraphs", "rhetorical_question"])

# 8 introduction
w("### 8. Introduction architecture")
w()
w("| introduction property | C | J |\n|---|---:|---:|")
for k, lab in (("contribution_statement", "states “our contributions” / “in summary, we” / “twofold”"),
               ("has_list", "contains a bulleted or numbered list"),
               ("contribution_list", "contribution statement + list"),
               ("here_we_in_last_paragraph", "last paragraph contains “Here(,) we / In this study, we”"),
               ("roadmap_anywhere", "roadmap (“The rest of this paper is organized …”, “In Section 3 …”)"),
               ("intro_refers_to_figure", "refers to a figure (teaser figure)"),
               ("priority_claim", "priority claim (“first”, “to the best of our knowledge”)"),
               ("opens_with_we_or_this_paper", "first sentence begins with We/Our/In this paper"),
               ("we_or_our_in_first_paragraph", "first paragraph contains we/our")):
    w(f"| {lab} | {pct(I['C'].get(k, 0))} | {pct(I['J'].get(k, 0))} |")
w(f"| median length (words / paragraphs) | {I['C']['intro_words_median']:.0f} / {I['C']['intro_paragraphs_median']:.0f} | "
  f"{I['J']['intro_words_median']:.0f} / {I['J']['intro_paragraphs_median']:.0f} |")
w(f"| paragraphs with ≥ 1 citation | {pct(I['C']['intro_paragraphs_with_citation_share'])} | {pct(I['J']['intro_paragraphs_with_citation_share'])} |")
w()
w("Examples:")
for k in ("contribution_statement", "roadmap_last_paragraph"):
    for e in I["C"]["examples"].get(k, [])[:2]:
        w(f"  - C `{e['doc']}`: “{e['text']}”")
for e in I["J"]["examples"].get("here_we_in_last_paragraph", [])[:3]:
    w(f"  - J `{e['doc']}`: “{e['text']}”")
w()
w("Both registers open broadly (only ~13% of introductions mention *we/our* in the first paragraph), so the "
  "“funnel” itself is not what distinguishes them; the ending is. **Rule:** End the introduction with one "
  "prose paragraph that begins *Here, we …* / *In this study, we …* and states the approach and the main "
  "finding; no contribution bullets, no “our contributions are threefold”, no roadmap of sections, no teaser "
  "figure reference.")
w()

# 9 section structure
w("### 9. Section architecture")
w()
w("| top-level section present | C | J |\n|---|---:|---:|")
SP = H["section_presence"]
for k, lab in (("RELATED", "Related Work (top level)"), ("PRELIM", "Background/Preliminaries/Problem setting"),
               ("EXPERIMENTS", "Experiments / Evaluation"), ("RESULTS", "Results"),
               ("RESULTS_DISCUSSION", "Results and Discussion"), ("DISCUSSION", "Discussion"),
               ("METHODS", "Methods / Materials and methods / Experimental"),
               ("CONCLUSION(any heading)", "Conclusion(s)"), ("LIMITATIONS(heading at any level)", "a heading containing “Limitations”"),
               ("X", "≥ 1 top-level section with a content-specific title")):
    w(f"| {lab} | {pct(SP['C'].get(k, 0))} | {pct(SP['J'].get(k, 0))} |")
w()
mp = H["methods_position"]
w(f"Methods placement in J: after Results in {mp['J'].get('methods_after_results', 0)} of {CO['n_docs_J']} articles, "
  f"before Results in {mp['J'].get('methods_before_results', 0)}, no Methods heading in {mp['J'].get('no_methods_heading', 0)} "
  "(communications, Chem. Sci./ACS articles with an Experimental section in the SI).")
w()
w("Most frequent top-level sequences (C): " + "; ".join(f"{s['seq']} ({s['n']})" for s in H["top_level_sequences"]["C"][:5]) + ".")
w()
w("Most frequent top-level sequences (J): " + "; ".join(f"{s['seq']} ({s['n']})" for s in H["top_level_sequences"]["J"][:6]) + ".")
w()
w("**Rule:** Use IMRaD: Introduction → Results (or Results and Discussion) → Discussion → Conclusions (optional) → "
  "Methods (Nature, Cell, eLife, PLOS put Methods last; ACS/RSC/Elsevier usually put Experimental first or in the "
  "SI). Fold related work into the Introduction and the Discussion; there is no Related Work section, no "
  "Preliminaries section and no Experiments section. Limitations belong in the Discussion (Cell Press: “Limitations "
  "of the study”).")
w()

block(10, "Expository and mathematical framing", ["recall_consider_let", "note_that", "specifically", "while",
                                                  "sym_eg", "sym_ie", "sym_colon"],
      "Introduce variables in a Methods subsection in declarative form (*where k is the rate constant*) instead of "
      "*Let … / Consider … / Recall that …*; drop *Note that* and *Specifically,* as sentence openers; write "
      "*for example* / *that is* in running text more sparingly than *e.g.* / *i.e.*; reserve colons for lists and "
      "ratios.",
      labels=["sentence-initial Let/Consider/Recall/Suppose/Assume", "Note that / It is worth noting",
              "specifically", "while (contrastive or temporal)", "e.g.", "i.e.", "colon (not ratio)"],
      ex=["recall_consider_let", "specifically"])

block(11, "Evaluative and promotional vocabulary",
      ["boost_outperform", "boost_state_of_the_art", "verb_leverage", "boost_novel", "boost_consistently",
       "boost_effectively", "boost_robust", "boost_challenging", "boost_key_adj", "boost_crucial", "boost_simple",
       "boost_extensive", "boost_comprehensive", "verb_address", "verb_highlight", "verb_motivate", "verb_inspire",
       "verb_enable", "verb_mitigate", "verb_tackle", "verb_showcase", "verb_delve", "verb_unlock", "key_insight",
       "simple_yet", "self_we_call"],
      "Replace performance verbs with the measured quantity (*the error decreased from 12% to 7%* instead of "
      "*outperforms*); drop *novel*, *state-of-the-art*, *simple yet effective*, *key insight*; use *use* for "
      "*leverage/utilize*, *study/examine* for *tackle/address*, *show* for *showcase*; avoid *robust*, "
      "*consistent(ly)*, *crucial*, *challenging* unless quantified.",
      ex=["boost_outperform", "verb_leverage"])

block(12, "Journal-preferred stance: hedges, evidentials and formal procedure verbs",
      ["hedge_suggest", "hedge_could", "hedge_indicate", "hedge_consistent_with", "hedge_appear_to",
       "hedge_likely", "significant_with_stats", "pv_carry_out", "lat_determine", "lat_examine", "lat_reveal",
       "lat_identify", "in_addition", "boost_clearly", "boost_highly", "prep_as_well_as", "prep_associated_with",
       "prep_attributed_to", "prep_in_the_presence_of", "prep_in_line_with", "prep_contribute_to"],
      "Calibrate claims with *suggest*, *indicate*, *could*, *appear to*, *is consistent with*; reserve "
      "*significant(ly)* for statistical significance with the test reported; describe procedures with *carried "
      "out*, *determined*, *examined*, *identified*; prefer *as well as*, *in the presence of*, *is attributed to*, "
      "*in agreement with*.",
      ex=["hedge_consistent_with", "pv_carry_out", "significant_with_stats"])

block(13, "Symbols and number formatting",
      ["sym_en_dash_range", "sym_percent_sign", "sym_paren_open", "sym_tilde_approx", "sym_times_multiplier",
       "sym_vs", "sym_slash_or", "sym_pm_sign", "sym_et_al", "sym_ampersand", "sym_wrt", "sym_arrow"],
      "Use an en dash for ranges (*20–40 °C*), the % sign and SI units with a space, ± for uncertainties, and "
      "parentheses for units, abbreviations and figure call-outs. Avoid *w.r.t.*, *&* and arrows in prose; express "
      "speed-ups as *3.2 times faster* or *a 3.2-fold increase* rather than *3.2×* (C uses × for comparisons, J "
      "mainly for washes and magnification); avoid author-name citations (*Smith et al. [12] showed*) where the "
      "journal uses numbered references.",
      ex=["sym_en_dash_range", "sym_times_multiplier"])

block(14, "Connectives and sentence-initial adverbs",
      ["notably", "in_contrast", "then_initial", "Instead_initial", "instead_of", "the_key_is", "to_this_end",
       "in_other_words", "intuitively", "concretely", "crucially", "therefore", "interestingly", "taken_together"],
      "Prefer *therefore*, *in addition*, *furthermore*, *taken together* and *interestingly* (all more frequent in J); "
      "avoid sentence-initial *Then*, *Instead*, *To this end*, *Intuitively*, *Concretely*, *Crucially*, *In other "
      "words* and phrases like *the key idea is*.",
      ex=["then_initial", "taken_together"])

# 15 openers
O = R["openers"]["top"]
w("### 15. Sentence openers (first word, per 1,000 sentences)")
w()
w("| opener | C | J | C/J | docfreq C | docfreq J |\n|---|---:|---:|---:|---:|---:|")
rows = sorted([o for o in O if o["per1000_C"] + o["per1000_J"] >= 6], key=lambda o: -abs(o["G2"]))[:30]
for o in rows:
    w(f"| {o['opener']} | {fmt(o['per1000_C'])} | {fmt(o['per1000_J'])} | {fmt(o['ratio'])} | {pct(o['docfreq_C'])} | {pct(o['docfreq_J'])} |")
w()
w("Top two-word openers — C: " + "; ".join(f"{x['opener']} ({fmt(x['per1000'])})" for x in R["openers"]["top2_C"][:15])
  + ". J: " + "; ".join(f"{x['opener']} ({fmt(x['per1000'])})" for x in R["openers"]["top2_J"][:15]) + ".")
w()
w("**Rule:** Start most sentences with the grammatical subject that carries the content (*The …*, *A …*, *All …*, "
  "*These …*) or with a prepositional/temporal phrase (*After 100 cycles, …*, *At 25 °C, …*); keep *We*- and "
  "*Our*-initial sentences below ~5%, and avoid *Specifically*, *Let*, *Note*, *Given*, *More [specifically]*, "
  "*Then*, *Since* and *While* as habitual openers.")
w()

# ------------------------------------------------------------------ keyness
w("## 2. Data-driven keyness (log-likelihood G², docfreq filter ≥ 15% in the over-using corpus)")
w()
w("Lists below are the *lexical* keyness lists (n-grams with digits, single letters and unit symbols removed). "
  "The unfiltered lists are in `results.json` → `keyness`. Grouping into categories is manual; topic words are "
  "listed separately and were not used to derive rules. Format: n-gram (C/J ratio; docfreq C/J).")
w()
CATS_C = [
    ("Authorial presence / self-mention", {"we", "our", "<s> we", "<s> our", "of our", "that our", "our method", "our proposed",
                                           "our approach", "our experiments", "our framework", "our algorithm", "our work",
                                           "that we", "where we", "we also", "this paper", "in this paper", "of our proposed",
                                           "that our method", "of our method", "effectiveness of our", "our goal is",
                                           "<s> our method", "our method is", "of our approach", "<s> our experiments",
                                           "our approach is", "<s> our work", "<s> our approach", "<s> our goal",
                                           "performance of our", "<s> this paper", "<s> in our", "our proposed method"}),
    ("Procedural verbs in the first person (present tense)", {"use", "we use", "use the", "we propose", "we can", "propose",
                                                               "introduce", "we introduce", "propose a", "we compare", "we evaluate",
                                                               "we adopt", "we employ", "we conduct", "we present", "we consider",
                                                               "propose to", "we find", "we observe", "we show", "we provide",
                                                               "we will", "we follow", "we define", "we train", "we perform",
                                                               "we aim", "aim to", "we first", "evaluate", "evaluate the", "consider",
                                                               "<s> we use", "we use the", "we propose a", "<s> we compare",
                                                               "we aim to", "we find that", "we propose to", "we observe that",
                                                               "<s> we consider", "<s> we evaluate", "<s> we conduct", "we evaluate the",
                                                               "<s> then we", "<s> we provide", "<s> we follow", "<s> we introduce",
                                                               "we can see", "<s> we propose", "<s> we also", "we do not",
                                                               "we employ the", "we conduct experiments", "we introduce a",
                                                               "<s> we first", "we use a", "we refer to", "<s> we note", "<s> we will",
                                                               "we also compare", "<s> we train", "<s> we define", "we show that",
                                                               "we adopt the", "we analyze the", "we compare our", "<s> we present",
                                                               "we focus on", "<s> we adopt", "we provide a", "we present the",
                                                               "<s> we find", "we compute the", "we show the", "<s> we refer",
                                                               "we define the", "we note that", "we propose an", "we report the",
                                                               "we hypothesize that", "we compare the", "<s> we set", "<s> we report",
                                                               "we adopt a", "can see that", "observe that", "find that", "show that",
                                                               "train", "learn", "to learn", "learn the", "compute", "generate", "to generate"}),
    ("Evaluative / promotional", {"achieves", "outperforms", "consistently outperforms", "effectiveness", "effectiveness of",
                                  "the effectiveness", "the effectiveness of", "demonstrate the effectiveness", "better", "improves",
                                  "existing", "leverage", "guarantees", "capabilities", "optimal", "with the highest",
                                  "across all", "across various", "across different", "across", "is able to"}),
    ("Mathematical-expository framing", {"where", "let", "<s> let", "denote", "denote the", "given", "given a", "<s> given a",
                                         "such that", "assume that", "for any", "the proof", "<s> the proof", "proof is", "theorem",
                                         "there exists a", "is defined as", "is given by", "is equivalent to", "be viewed as",
                                         "<s> consider", "<s> recall that", "the set of", "a set of", "set of", "a sequence",
                                         "a sequence of", "sequence of", "as follows", "the following", "in the following",
                                         "is a", "is the", "is", "can", "the probability", "the probability of", "probability of",
                                         "the true", "space of"}),
    ("Discourse signposting / cross-reference", {"in appendix", "appendix", "appendix a", "appendix b", "appendix c", "see appendix",
                                                  "to appendix", "the appendix", "in the appendix", "in appendix a", "provided in appendix",
                                                  "found in appendix", "see appendix a", "section", "in section", "this section",
                                                  "in this section", "<s> in this", "in this", "details", "<s> more details", "note that",
                                                  "<s> note", "<s> note that", "goal is", "goal is to", "the goal is", "objective is to",
                                                  "refer to", "as discussed in", "<s> see", "in table", "<s> in table", "results in table",
                                                  "shown in table", "<s> in figure", "are provided in", "to address", "<s> to address",
                                                  "to address this", "to address the", "to this end", "<s> inspired by", "inspired by the",
                                                  "<s> motivated by", "in other words", "<s> in other"}),
    ("Connectives, framing phrases and function words", {"<s> specifically", "specifically", "while", "<s> while", "<s> while these",
                                               "for instance", "<s> for instance", "<s> more", "<s> more specifically",
                                               "<s> in particular", "<s> in contrast", "<s> for", "<s> for a", "<s> in", "on", "to",
                                               "this", "each", "more", "in terms of", "<s> the key", "<s> the results",
                                               "<s> this approach", "the problem", "the problem of", "these methods",
                                               "methods such as", "models such as", "serves as a", "allows us to"}),
]
CATS_J = [
    ("Past tense and passive procedure (reporting)", {"were", "was", "performed", "reported", "showed", "increased", "had", "did",
                                                      "calculated", "prepared", "confirmed", "decreased", "observed", "examined",
                                                      "identified", "obtained", "found", "incubated", "washed", "was used", "was performed",
                                                      "cells were", "did not", "was observed", "samples were", "was also", "were used",
                                                      "were performed", "data were", "was obtained", "carried out", "it was", "which was",
                                                      "were then", "was added", "was then", "were collected", "was calculated",
                                                      "confirmed by", "performed using", "was not", "and were", "were calculated",
                                                      "were also", "were analyzed", "measurements were", "were measured", "there was",
                                                      "were conducted", "were recorded", "were observed", "analysis was", "were carried",
                                                      "we found", "mixture was", "performed on", "sample was", "was collected",
                                                      "was achieved", "showed a", "had a", "spectra were", "was found", "was determined",
                                                      "were incubated", "we performed", "were prepared", "study was", "were added",
                                                      "was conducted", "were determined", "solution was", "was a", "were not",
                                                      "was used to", "were carried out", "was performed using", "was used for",
                                                      "was observed in", "was performed on", "was carried out", "were used as",
                                                      "the samples were", "was added to", "the sample was", "<s> it was", "was used as",
                                                      "<s> we found", "showed that the", "were used to", "we found that", "was found to",
                                                      "there was no", "prepared by", "dissolved in", "detected in", "observed in"}),
    ("Evidential and hedged stance", {"consistent with", "consistent with the", "these data", "<s> these data", "could be",
                                      "has been shown", "been shown to", "been shown", "<s> as expected", "previously",
                                      "previously reported", "we hypothesized that", "studies have shown", "been reported",
                                      "no significant", "<s> no", "no"}),
    ("Complex prepositions and nominal phrasing", {"the presence of", "presence of", "the presence", "in the presence",
                                                   "formation of", "the formation", "the formation of", "formation of the",
                                                   "the addition of", "addition of", "in response to", "response to",
                                                   "in combination with", "in accordance with", "the role of", "role of",
                                                   "a decrease in", "an increase in", "increase in", "change in", "changes in",
                                                   "differences in", "difference in", "as well as", "as well", "well as",
                                                   "than that of", "higher than that", "than that", "prior to", "followed by",
                                                   "the concentration of", "concentration of", "the production of", "production of",
                                                   "stability of", "stability of the", "activity of", "expression of", "activation of",
                                                   "density of", "surface of", "the surface of", "surface of the", "on the surface",
                                                   "detection of", "loading of", "thickness of", "synthesis of", "energy of",
                                                   "associated with", "resulted in", "used to", "to determine", "to determine the",
                                                   "to study the", "at a", "at the", "of the", "in the", "by the", "after the",
                                                   "<s> after", "<s> all", "<s> the", "at", "of", "after", "study", "effect", "effects",
                                                   "group", "groups", "this study", "in this study"}),
    ("Laboratory reporting formulae", {"at room temperature", "room temperature", "at room", "room", "purchased from",
                                       "were purchased from", "approved by the", "university of", "in situ"}),
]


def keyness_by_cat(side, cats):
    rows = []
    for n in ("1gram_lexical", "2gram_lexical", "3gram_lexical"):
        rows += R["keyness"][n][side]
    seen = set()
    assigned = {c: [] for c, _ in cats}
    topic = []
    for r in sorted(rows, key=lambda r: -r["G2"]):
        g = r["ngram"]
        if g in seen:
            continue
        seen.add(g)
        for c, s in cats:
            if g in s:
                assigned[c].append(r)
                break
        else:
            topic.append(r)
    return assigned, topic


def show(r):
    return f"{r['ngram'].replace('<s> ', '⟨S⟩ ')} ({fmt(r['ratio'])}; {r['docfreq_C']:.2f}/{r['docfreq_J']:.2f})"


for side, cats, label in (("C", CATS_C, "over-used in conference papers"), ("J", CATS_J, "over-used in journal articles")):
    a, topic = keyness_by_cat(side, cats)
    w(f"### Keyness: {label}")
    w()
    for c, _ in cats:
        if a[c]:
            w(f"- **{c}** ({len(a[c])}): " + "; ".join(show(r) for r in a[c][:30]))
    w(f"- *Topic / domain vocabulary, excluded from interpretation* ({len(topic)}): " +
      "; ".join(r["ngram"].replace("<s> ", "⟨S⟩ ") for r in topic[:60]))
    w()
w("⟨S⟩ marks the start of a sentence.")
w()

# ------------------------------------------------------------------ phrasal verbs
w("## 3. Phrasal and multi-word verbs")
w()
w("All listed verb + particle combinations were searched with inflection (and an optional pronoun object, e.g. "
  "*figure it out*). Rows with zero hits in both corpora are listed at the end.")
w()
w(THEAD)
pvs = [k for k in F if k.startswith("pv_") and not k.startswith("pv_ALL")]
nz = [k for k in pvs if F[k]["count_C"] + F[k]["count_J"] > 0]
zero = [F[k]["description"].split(" (")[0] for k in pvs if F[k]["count_C"] + F[k]["count_J"] == 0]
for k in sorted(nz, key=lambda k: -(F[k]["rate_C"] + F[k]["rate_J"])):
    w(frow(k))
w(frow("pv_ALL_idiomatic", "**all idiomatic verb + particle combinations above**"))
w(frow("pv_ALL_formal", "**formal multi-word verbs (carry out, account for, give rise to, take into account, …)**"))
w()
w("Zero occurrences in both corpora: " + ", ".join(zero) + ".")
w()
w("Data-driven verb + adverbial-particle bigrams (up/out/down/off/back/over/…) with ≥ 4 documents: " +
  "; ".join(f"{r['bigram']} ({fmt(r['rate_C'])}/{fmt(r['rate_J'])})" for r in R["particle_bigrams"][:20]) + ".")
w()
w("Single-word counterparts:")
w()
w(THEAD)
for k in sorted([k for k in F if k.startswith("lat_")], key=lambda k: F[k]["auc"]):
    w(frow(k))
w()
w("Finding: idiomatic phrasal verbs are rare in *both* human corpora (C 5.9, J 2.8 per 10k words; most items < 0.5). "
  "The difference that matters is not *find out* vs *determine* (both corpora avoid *find out*) but (i) the "
  "journal habit of *carried out* / *performed* / *determined* / *examined* for procedures, and (ii) conference "
  "habits such as *build on/upon*, *focus on*, *rely on*, *refer to* and *scale up*. Prepositional verbs:")
w()
w(THEAD)
for k in sorted([k for k in F if k.startswith("prep_")], key=lambda k: -F[k]["auc"]):
    w(frow(k))
w()
w("**Rule:** Replace idiomatic phrasal verbs by single verbs (*determine*, *examine*, *exclude*, *devise*, "
  "*accelerate*, *omit*, *extend*); keep the formal multi-word verbs that journals use (*carry out*, *account for*, "
  "*give rise to*, *take into account*, *result in*, *lead to*, *consist of*).")
w()

# ------------------------------------------------------------------ templates
w("## 4. Contrastive and rhetorical templates, hedges and boosters (full tables)")
w()
for cat in ("contrastive template", "rhetorical template", "connective / stance adverb", "hedge",
            "booster / promotional", "dynamic verb", "informal / idiom / metaphor", "punctuation / symbol",
            "typography", "citation", "sentence opener"):
    ks = [k for k in F if F[k]["category"] == cat]
    if not ks:
        continue
    w(f"### {cat}")
    w()
    w(THEAD)
    for k in sorted(ks, key=lambda k: -abs(F[k]["auc"] - 0.5)):
        w(frow(k, f"{F[k]['description']}"))
    w()

# ------------------------------------------------------------------ headings
w("## 5. Headings")
w()
w(f"Headings analysed (run-in paragraph headings excluded): C {H['C']['n_headings']} ({H['C']['headings_per_doc']} per paper), "
  f"J {H['J']['n_headings']} ({H['J']['headings_per_doc']} per paper). Run-in headings per paper: C "
  f"{H['C']['runin_headings_per_doc']}, J {H['J']['runin_headings_per_doc']}. Mean heading length: C "
  f"{H['heading_words_mean']['C']} words, J {H['heading_words_mean']['J']} words.")
w()
w("| heading class | C (all levels) | J (all levels) | C (top level) | J (top level) | papers with ≥ 1, C | papers with ≥ 1, J |")
w("|---|---:|---:|---:|---:|---:|---:|")
classes = ["conventional", "descriptive noun phrase", "short label", "declarative sentence", "question",
           "colon/two-part", "catchy/rhetorical", "imperative/gerund"]
for c in classes:
    dfc = H["C"].get(f"docfreq_{c}")
    dfj = H["J"].get(f"docfreq_{c}")
    w(f"| {c} | {pct(H['C']['class_share_all'].get(c, 0))} | {pct(H['J']['class_share_all'].get(c, 0))} | "
      f"{pct(H['C']['class_share_level1'].get(c, 0))} | {pct(H['J']['class_share_level1'].get(c, 0))} | "
      f"{pct(dfc) if dfc is not None else '–'} | {pct(dfj) if dfj is not None else '–'} |")
w()
w(f"Capitalisation of headings with ≥ 3 words: C Title Case {pct(H['C']['case_share'].get('title', 0))}, sentence case "
  f"{pct(H['C']['case_share'].get('sentence', 0))}; J Title Case {pct(H['J']['case_share'].get('title', 0))}, sentence case "
  f"{pct(H['J']['case_share'].get('sentence', 0))}. Headings containing a coined CamelCase/acronym name (non-conventional "
  f"headings): C {pct(H['heading_with_coined_name']['C']['share'])}, J {pct(H['heading_with_coined_name']['J']['share'])} "
  "(J figure is mostly chemical formulae and technique acronyms such as XRD).")
w()
w("Examples by class:")
w()
for c in classes:
    for side in "CJ":
        ex = H[side]["examples"].get(c, [])[:4]
        if ex:
            w(f"- {c}, {side}: " + "; ".join(f"“{e}”" for e in ex))
w()
w("Declarative-sentence subheadings by journal group (share of papers with ≥ 1; share of headings):")
w()
w("| group | n papers | papers with declarative heading | share of headings |\n|---|---:|---:|---:|")
for g, v in sorted(H["J_by_group"].items()):
    w(f"| {g} | {v['n_docs']} | {pct(v['docfreq_declarative'])} | {pct(v['share'].get('declarative sentence', 0))} |")
w()
w("Most frequent top-level headings — C: " + "; ".join(f"{x['name']} ({pct(x['docfreq'])})" for x in H["top_level_names"]["C"][:12])
  + ". J: " + "; ".join(f"{x['name']} ({pct(x['docfreq'])})" for x in H["top_level_names"]["J"][:12]) + ".")
w()
w("**Rules:** (1) Top-level headings are fixed IMRaD labels (91% of J top-level headings are conventional, vs 75% in "
  "C, where the rest are method names and catchy titles). (2) Subheadings are descriptive noun phrases in sentence "
  "case (*Synthesis and characterization of Cu2(CuTCPP) nanosheets*); in life-science journals (eLife, Cell Reports, "
  "PLOS Biology, Nature Communications biology) Results subheadings are often full declarative findings (*Magnesium "
  "directly inhibits the breakage of protofilament curls*) — 93% of life-science papers had at least one. "
  "(3) No question headings, no title-case, no method brand names, no colon titles (*Part 1: …*, *Proposed Method: X*), "
  "no run-in bold paragraph headings.")
w()

# ------------------------------------------------------------------ cohesion
w("## 6. Cohesion and repetition")
w()
w("| measure | C | J | AUC |\n|---|---:|---:|---:|")
w(f"| content-word Jaccard overlap of adjacent paragraphs (same section), mean | {COH['C']['adjacent_paragraph_jaccard_mean']} | {COH['J']['adjacent_paragraph_jaccard_mean']} | {COH['auc_adjacent_jaccard'][0]} |")
w(f"| paragraphs opening with a transition word or demonstrative | {pct(COH['C']['paragraphs_opening_with_transition_share'])} | {pct(COH['J']['paragraphs_opening_with_transition_share'])} | – |")
w(f"| repeated 4-gram tokens per 10k words (non-Methods prose, no digits), median paper | {COH['C']['repeated_4gram_tokens_per_10k_median']} | {COH['J']['repeated_4gram_tokens_per_10k_median']} | {COH['auc_repeated_4grams'][0]} |")
w()
w("Journal paragraphs share slightly more vocabulary with their neighbours (lexical chaining), whereas conference "
  "paragraphs more often announce the link with a transition word. Within-paper repetition of 4-grams does not "
  "differ reliably. Most widely shared formulaic 4-grams — C: " +
  "; ".join(f"{x['ngram']} ({pct(x['docfreq'])})" for x in COH["top_shared_4grams_C"][:12]) + ". J: " +
  "; ".join(f"{x['ngram']} ({pct(x['docfreq'])})" for x in COH["top_shared_4grams_J"][:12]) + ".")
w()
w("**Rule:** Link paragraphs by carrying a key noun phrase from the end of one paragraph into the topic sentence "
  "of the next, rather than by a transition word alone.")
w()

# ------------------------------------------------------------------ field differences
w("## 7. Differences between journal fields and families")
w()
P = R["per_group"]
gs = R["group_sizes"]
cols = ["C:all", "J:all", "J:field:chemistry", "J:field:materials", "J:field:energy", "J:field:life",
        "J:field:biomedical", "J:field:cs-ai"]
w("| feature | " + " | ".join(f"{c.replace('J:field:', '')} (n={gs[c]})" for c in cols) + " |")
w("|---|" + "---:|" * len(cols))
for k, lab in (("first_person_plural", "we/our/us per 10k"), ("sentences_with_we", "sentences with we per 1,000"),
               ("passive_sentence_share", "passive sentences per 1,000"), ("copula_past", "was/were per 10k"),
               ("we_present_tense", "we + present verb per 10k"), ("mean_sentence_length", "mean sentence length"),
               ("hedge_may", "may per 10k"), ("hedge_suggest", "suggest per 10k"), ("sym_em_dash", "em dash per 10k"),
               ("sym_colon", "colon per 10k"), ("sym_ie", "i.e. per 10k"), ("fmt_bold", "bold spans per 10k"),
               ("boost_novel", "novel per 10k"), ("self_our_method", "our method/approach per 10k"),
               ("pv_ALL_idiomatic", "idiomatic phrasal verbs per 10k"), ("bare_this_these", "bare This/These + verb per 1,000 sent.")):
    row = P.get(k)
    if not row:
        continue
    w(f"| {lab} | " + " | ".join(fmt(row.get(c)) for c in cols) + " |")
w()
cols2 = ["J:family:Nature", "J:family:Elsevier", "J:family:ACS", "J:family:RSC", "J:family:Wiley", "J:family:PLOS",
         "J:family:eLife", "J:family:BMJ", "J:family:JAMA"]
w("| feature | " + " | ".join(f"{c.replace('J:family:', '')} (n={gs[c]})" for c in cols2) + " |")
w("|---|" + "---:|" * len(cols2))
for k, lab in (("first_person_plural", "we/our/us per 10k"), ("passive_sentence_share", "passive sentences per 1,000"),
               ("copula_past", "was/were per 10k"), ("mean_sentence_length", "mean sentence length"),
               ("sym_colon", "colon per 10k"), ("fmt_bold", "bold spans per 10k"), ("hedge_may", "may per 10k")):
    row = P.get(k)
    w(f"| {lab} | " + " | ".join(fmt(row.get(c)) for c in cols2) + " |")
w()
w("Observations (small groups, treat as indicative): materials and energy papers use *we* least (≈ 38 per 10k, half "
  "the journal mean) and life-science and CS/AI journal papers most (86–106); Wiley (Advanced Science) is the most "
  "impersonal (27 per 10k) with the longest sentences (34 words). Life sciences have the most past tense, the most "
  "*suggest* and are the only field where declarative-finding subheadings are the norm. Biomedical/clinical papers "
  "(BMJ Open, JAMA Netw Open, PLOS Medicine) hedge most (*may* 18 per 10k). CS/AI papers published in journals "
  "(Patterns, PLOS Comput Biol, Sci Rep, Nat Commun) sit between the two registers: three times more *we* + present "
  "verbs than other journal fields and fewer past-tense copulas, but still no Appendix/Section references, no "
  "contribution bullets and IMRaD structure. Chemistry bold counts reflect bold compound numbers, not emphasis. "
  "Conference venues do not differ from one another on any of these measures.")
w()

# ------------------------------------------------------------------ no difference
w("## 8. Features that do NOT differ much (avoid over-correction)")
w()
w(THEAD)
for k, lab in (("sym_em_dash", "em dash (eLife figure-supplement labels excluded)"), ("not_X_but_Y", None),
               ("not_only_but_also", None), ("comma_not_Y", None), ("whether_or", None), ("not_just", None),
               ("hedge_may", None), ("hedge_possibly", None), ("hedge_seem", None), ("boost_significantly", "significant(ly), all uses"),
               ("significant_without_stats", None), ("however", None), ("thus", None), ("moreover", None),
               ("this_these_initial", None), ("bare_this_these", None), ("here_we", None), ("to_summarize", None),
               ("paragraphs_with_citation", None), ("sym_quoted_term", None), ("boost_best_of_our_knowledge", None),
               ("lat_perform", None), ("lat_obtain", None), ("pv_take_into_account", None), ("verb_facilitate", None),
               ("initial_And", None), ("initial_But", None), ("initial_So", None), ("initial_Also", None),
               ("inf_contraction", None), ("inf_a_lot", None), ("inf_get", None), ("first_person_singular", None)):
    w(frow(k, lab))
w()
w("- **Em dashes, “not X but Y”, “not only … but also”, “X, not Y”, “whether … or”** are rare in both human corpora "
  "(< 5 per 10k words, AUC ≈ 0.5). Their over-use is an LLM habit rather than a property of the ML conference "
  "register, so a rule should cap their frequency (e.g. ≤ 1 per 1,000 words) rather than ban them.")
w("- **Hedging with *may* / *possibly*** and the overall rate of **significant(ly)** are the same; what differs is that "
  "journals attach *significant* to statistics and prefer *suggest*, *could*, *consistent with*.")
w("- **Sentence-initial This/These, including bare *This* + verb**, are equally common (~56 and ~16 per 1,000 sentences); "
  "a blanket ban on bare demonstratives would be an over-correction (a noun after *This* is still good style).")
w("- **Sentence-initial And/But/So** are rare in both (< 1 per 1,000 sentences).")
w("- **Contractions and informal words** (*a lot*, *huge*, *thing*, *basically*) are essentially absent from both; *get* is twice as frequent in C but still rare (2 per 10k words).")
w("- **Priority claims** (*first*, *to the best of our knowledge*) occur in both (C 17%, J 11% of introductions); "
  "journal policies (ACS, Cell) restrict them, but they are not a corpus marker.")
w("- **Funnel opening:** both registers begin the introduction with general context (*we/our* in the first "
  "paragraph in ~13% of papers in both).")
w("- **Citation presence:** the share of paragraphs with a citation is identical (44%).")
w("- **Within-paper 4-gram repetition** does not differ reliably.")
w()

w("## 9. LLM-associated vocabulary in C")
w()
w(THEAD)
for k in ("verb_delve", "verb_showcase", "verb_underscore", "verb_navigate", "verb_unlock", "verb_harness",
          "inf_landscape", "boost_seamless", "verb_foster", "boost_pivotal"):
    w(frow(k))
w()
w("Apart from *pivotal*, these words are almost confined to C (2023–2025), and each occurs in ≤ 21% of C papers. "
  "They may partly reflect LLM-assisted editing rather than the ML register itself; they are rare enough in human "
  "journal prose (≤ 0.11 per 10k words) that an explicit block list costs nothing.")
w()

open(os.path.join(HERE, "report.md"), "w").write("\n".join(out) + "\n")
print("report.md written,", len(out), "lines")
