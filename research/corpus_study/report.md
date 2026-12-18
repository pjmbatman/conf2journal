# Conference vs journal register: corpus findings

Corpora: **C** = 63 NeurIPS/ICML/ICLR 2023–2025 main-track papers (264,896 words of main-body prose, 12,529 sentences); **J** = 74 open-access research articles from 2019–2022 in 18 journals (366,581 words, 14,080 sentences). Method, document IDs and caveats: [README.md](README.md). All numbers: [results.json](results.json).

How to read the tables: *rate* is per 10,000 words unless the row says otherwise; *docfreq* is the share of documents with at least one occurrence; *AUC* is the probability that a randomly chosen C paper has a higher per-document rate than a randomly chosen J paper (0.5 = no difference, 1.0 = every C paper above every J paper, 0.0 = the reverse). AUC is the main consistency measure because it cannot be driven by one paper. Examples are quoted verbatim (≤ 30 words; `[CIT]` = citation, `[MATH]` = inline maths).

The text in C is the authors' own main-body prose; it was written by people (with unknown LLM assistance in 2023–2025), so these are differences between two *human* registers. Habits that LLMs add on top of the ML register (see §8 and §9) are not necessarily visible here.

## 1. Ranked distinguishing features

Ordered by size and consistency of the difference (AUC far from 0.5, high docfreq in the over-using corpus).

**At a glance — the 40 most consistent single measures** (docfreq ≥ 20% in the over-using corpus; maths and topic-bound measures excluded):

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| we + present/base verb (we find, we propose, we can) | 162 | 19.6 | 8.24 | 100% | 95% | 0.99 |
| sentences with >=1 passive construction (per 1,000 sentences) | 208 | 491 | 0.42 | 100% | 100% | 0.02 |
| was/were per 10k words | 6.91 | 157 | 0.04 | 70% | 100% | 0.02 |
| 'we' per 10k words | 174 | 53.5 | 3.25 | 100% | 95% | 0.98 |
| we/our/us/ours per 10k words | 245 | 74.0 | 3.30 | 100% | 99% | 0.97 |
| be + (adverb) + past participle per 10k words (heuristic) | 111 | 221 | 0.50 | 100% | 100% | 0.05 |
| share of sentences containing 'we' (per 1,000 sentences) | 346 | 134 | 2.58 | 100% | 95% | 0.95 |
| our method/approach/framework/model/algorithm | 18.0 | 0.95 | 18.0 | 92% | 26% | 0.93 |
| 'our' per 10k words | 65.6 | 18.1 | 3.63 | 100% | 93% | 0.92 |
| Appendix mentions | 15.7 | 0.06 | 150 | 84% | 3% | 0.92 |
| propose | 19.6 | 3.16 | 6.11 | 97% | 53% | 0.89 |
| en dash in numeric range (20–40) | 0.23 | 13.3 | 0.02 | 5% | 80% | 0.11 |
| sentences beginning with 'We' (per 1,000 sentences) | 122 | 46.9 | 2.61 | 100% | 84% | 0.88 |
| opening parenthesis | 119 | 244 | 0.49 | 100% | 100% | 0.14 |
| paragraphs that begin with a bold lead-in phrase (per 100 paragraphs) | 16.3 | 0.08 | 129 | 71% | 3% | 0.85 |
| specifically | 7.13 | 1.25 | 5.51 | 84% | 36% | 0.85 |
| Section/Sec. N | 8.04 | 0.41 | 17.6 | 73% | 5% | 0.85 |
| outperform(s/ed/ing) | 5.25 | 0.33 | 14.1 | 75% | 10% | 0.84 |
| this/our paper | 3.81 | 0.33 | 10.2 | 73% | 12% | 0.84 |
| leverage | 7.06 | 0.22 | 26.5 | 70% | 8% | 0.83 |
| imperatives: Recall/Consider/Let/Suppose (sentence-initial) | 7.25 | 0.08 | 55.3 | 65% | 4% | 0.82 |
| bold spans in running prose | 31.9 | 15.7 | 2.03 | 90% | 27% | 0.82 |
| e.g. | 9.21 | 2.32 | 3.91 | 86% | 36% | 0.81 |
| % sign | 11.0 | 37.4 | 0.29 | 56% | 92% | 0.19 |
| focus on | 5.96 | 1.99 | 2.95 | 81% | 27% | 0.80 |
| while | 18.1 | 8.46 | 2.14 | 98% | 86% | 0.80 |
| is/are per 10k words | 193 | 125 | 1.54 | 100% | 100% | 0.80 |
| Fig./Figure N | 21.9 | 62.4 | 0.35 | 100% | 93% | 0.22 |
| state of the art / SOTA | 3.81 | 0.27 | 12.0 | 62% | 7% | 0.78 |
| Supplementary / SI mentions | 0.91 | 18.2 | 0.05 | 11% | 62% | 0.23 |
| consistent(ly) (not 'consistent with') | 5.89 | 1.23 | 4.65 | 73% | 32% | 0.77 |
| citation clusters per 10k words ([CIT] markers after merging adjacent references, plus textual 'et al.' citations) | 129 | 86.8 | 1.48 | 100% | 95% | 0.77 |
| Note that / It is worth noting / notice that | 6.34 | 2.29 | 2.73 | 79% | 46% | 0.75 |
| colon (not ratio) | 38.2 | 25.3 | 1.51 | 100% | 92% | 0.75 |
| -tion/-ment/-ness/-ity/-ance/-ence nouns per 10k words | 660 | 540 | 1.22 | 100% | 100% | 0.75 |
| footnotes | 4.19 | 3.46 | 1.21 | 62% | 10% | 0.75 |
| In this paper/work/study(,) we | 3.17 | 0.85 | 3.60 | 73% | 28% | 0.74 |
| run-in paragraph headings (\paragraph{...}) per 10k words | 10.9 | 0.00 | 218 | 48% | 0% | 0.74 |
| i.e. | 11.5 | 3.38 | 3.36 | 79% | 46% | 0.74 |
| word/word slash (and/or sense) | 2.38 | 8.48 | 0.28 | 51% | 80% | 0.26 |

In addition (not in the table because they are not per-word rates): mean sentence length 21.21 vs 26.06 words (AUC 0.096), introductions with a contribution statement 54% vs 7% of papers, top-level *Related Work* section 73% vs 0%, Title Case headings 69% vs 17%.

### 1. Tense: conference papers narrate in the present, journals report in the past

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| was / were | 6.91 | 157 | 0.04 | 70% | 100% | 0.02 |
| is / are | 193 | 125 | 1.54 | 100% | 100% | 0.80 |
| we + present-tense verb (we use, we propose, we find) | 162 | 19.6 | 8.24 | 100% | 95% | 0.99 |
| we + past-tense verb (we found, we observed) | 10.6 | 33.2 | 0.32 | 79% | 90% | 0.29 |

Share of past tense among verbs directly after *we*: C 6% (median paper 3%), J 63% (median paper 62%). Top verbs after *we* — C: use, can, also, propose, have, consider, show, first, introduce, compare, present, find; J: found, have, also, used, observed, can, next, performed, first, further, consider, show.

Examples:
  - C `arXiv:2406.07475`: “We see that both the mean and variance from PO-MFL are significantly less than that of FO-MFL.”
  - C `arXiv:2504.04204`: “… first meta-learn [MATH] on question–answer pairs corresponding to the training entities, after which we evaluate how effectively the model quantifies and reduces epistemic uncertainty about observations generated by test entities.”
  - J `PMC6499808`: “We propose that improper epigenetic control of an IGF2 enhancer may simultaneously contribute to dopamine-mediated psychotic symptoms and synaptic structural deficits in major psychosis.”
  - J `PMC7008411`: “So we see the benefit of the high risk clinic as the coalescence of the risks of all of their comorbidity and giving us an overall idea about the patient.”
  - C `arXiv:2302.00864`: “By default, we set [MATH], use a learning rate of [MATH], and train for [MATH] iterations.”
  - C `arXiv:2209.15264`: “The self-similarity loss can maintain the content information between input and output, but we found that only using this loss results in a weak regularization in our DDPM framework.”
  - J `PMC8728690`: “Despite limitations of somatic patching in large pyramidal cells, we found a modest but significant increase in the sag ratio following SKF81297 application at physiological relevant potentials, from 1.11 ± …”
  - J `PMC7710036`: “We also modelled a scenario with the adoption of new, more effective, and less costly second-line regimens.”

**Rule:** Report what was done and what was observed in the past tense (*the samples were annealed*, *we found that*, *the capacity decreased to*). Use the present tense for established knowledge, for what a figure or table shows and for the conclusions drawn (*these results indicate*). Do not narrate the work as an ongoing present (*we use … we propose … we find*).

### 2. Passive / agentless constructions: twice as frequent in journals

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| sentences with ≥ 1 passive (per 1,000 sentences) | 208 | 491 | 0.42 | 100% | 100% | 0.02 |
| passive constructions per 10k words | 111 | 221 | 0.50 | 100% | 100% | 0.05 |

Examples:
  - C `arXiv:2211.15823`: “As an additional complication, although [MATH] is known, it is typically a good policy under which rewards are not rare (e.g., offline learning with a good historical policy; or acting …”
  - C `arXiv:2205.15242`: “… case with convolutions of different kernel sizes channel-wise constant scales, the Grad Mult is a tensor and the entries should be respectively computed with the scales on the corresponding positions.”
  - J `PMC6403242`: “In this sense, it is typically required to solve the inverse scattering problem again and again when the scene changes, making them largely ineffective for complex in-situ sensing and monitoring.”
  - J `PMC6347646`: “As above, CH3NH3Br and NH2CH=NH2Br were also prepared with hydrobromic acid (48 wt% in water, Adrich).”

**Rule:** In Methods and Results, make the material, sample or procedure the subject (*the films were annealed at 400 °C*) at least as often as the authors. Voice remains an option per journal: every journal family in J used passives in ≥ 31% of sentences (JAMA lowest), so the active voice that Nature/ACS recommend is a preference for *some* sentences, not a ban on the passive.

### 3. Authorial presence: *we/our* three times denser in C, but present in almost every journal article

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| we/our/us/ours | 245 | 74.0 | 3.30 | 100% | 99% | 0.97 |
| we | 174 | 53.5 | 3.25 | 100% | 95% | 0.98 |
| our | 65.6 | 18.1 | 3.63 | 100% | 93% | 0.92 |
| sentences containing *we* (per 1,000 sentences) | 346 | 134 | 2.58 | 100% | 95% | 0.95 |
| sentences starting with *We* (per 1,000 sentences) | 122 | 46.9 | 2.61 | 100% | 84% | 0.88 |

**Rule:** Keep *we* (95% of journal articles use it), but cut density to roughly one sentence in seven and do not start consecutive sentences with *We*. Replace *our method/our approach/our model* by what the thing is.

### 4. Self-promotion of the method as an artefact

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| our method/approach/framework/model/… | 18.0 | 0.95 | 18.0 | 92% | 26% | 0.93 |
| the proposed X | 2.68 | 1.17 | 2.23 | 40% | 18% | 0.61 |
| this/our paper | 3.81 | 0.33 | 10.2 | 73% | 12% | 0.84 |
| this/our/the present study | 0.79 | 4.58 | 0.18 | 21% | 60% | 0.29 |
| In this paper/work/study, we | 3.17 | 0.85 | 3.60 | 73% | 28% | 0.74 |
| which we call / dub / term; dubbed | 0.83 | 0.11 | 5.54 | 22% | 3% | 0.60 |
| (ours) | 0.91 | 0.03 | 12.4 | 24% | 1% | 0.61 |
| propose (all forms) | 19.6 | 3.16 | 6.11 | 97% | 53% | 0.89 |
| utilize (all forms) | 4.79 | 1.75 | 2.70 | 67% | 42% | 0.65 |

Examples:
  - C `arXiv:2303.04185`: “Figure 3 illustrates how the performance changes if we only use one of these in our framework.”
  - C `arXiv:2411.10913`: “We compare our approach to state of the art scene composition methods focusing on layout control and interactivity.”
  - J `PMC7125134`: “Our approach to the segmentation of the mandibular canal is that of deep neural networks.”
  - J `PMC9681661`: “We used SciKit-Learn’s cross validation feature to determine the Ridge regression score function (R2), allowing us to evaluate our model’s embryonic day prediction based on immune cell composition.”
  - C `arXiv:2402.03268`: “Our study is more relevant to the line of work analyzing the contribution of pre-training data to LM reasoning [CIT].”
  - C `arXiv:2401.16410`: “In our study, we conducted 20 random trials.”
  - J `PMC6662096`: “In this study, aimed at addressing the abovementioned challenges, we first designed a composite‐structured MXene paper based on 2D fully delaminated few‐layered Ti3C2Tx MXene flakes and 1D bacterial cellulose fibers, …”
  - J `PMC8478258`: “The data in our study suggest that this malaria-mediated inflammation (i.e., increased sTNFRII and CHI3L1) may be associated with delayed neurocognitive development in exposed children.”

**Rule:** Refer to the work as *this study* / *the present work*, not *this paper*; name the object by its nature (*the Ni–Fe catalyst*, *the classifier*) rather than *our method* or a coined brand name; *propose* is reserved for hypotheses and mechanisms (*we propose that …*), not for artefacts.

### 5. Cross-references: Appendix and Section numbers vs Supplementary Information and figures

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| Appendix | 15.7 | 0.06 | 150 | 84% | 3% | 0.92 |
| Section/Sec. N | 8.04 | 0.41 | 17.6 | 73% | 5% | 0.85 |
| Supplementary / SI / ESI | 0.91 | 18.2 | 0.05 | 11% | 62% | 0.23 |
| Fig./Figure N | 21.9 | 62.4 | 0.35 | 100% | 93% | 0.22 |
| Eq. N | 7.13 | 3.68 | 1.93 | 65% | 19% | 0.73 |

Examples:
  - C `arXiv:2412.08292`: “Nonetheless, we provide a high level empirical comparison to our concurrent work ParaTAA [CIT] in Appendix E, where we demonstrate the superiority of SRDS.”
  - C `arXiv:2305.18436`: “In Appendix C, we provide the theorem (Theorem 9 in Appendix C.4) for the general case where the cluster sizes are unbalanced (Assumption 1 in Appendix C.3).”
  - J `PMC7595646`: “S1 Appendix provides examples for these two cases that demonstrate the ability to tune the recurrent connectivity together with the afferent connectivity (from now on with 100% density), which we …”
  - J `PMC7773592`: “Mathematical calculations for converting PDEs (1)–(5) into ODEs (9)–(12) are provided in the appendix (supplementary content).”
  - C `arXiv:2401.16410`: “We formally state the consistency result, of which the proof is provided in Section B of the supplementary materials.”
  - C `arXiv:2309.16020`: “Our code is in PyTorch [CIT] and is shared in supplementary.”
  - J `PMC6712023`: “… (PCB 169), 2,2′,3,5′-tetrachlorobiphenyl (PCB44), 2,3′,4,4′,5′-Pentachlorobiphenyl (PCB118), 4,4′-oxybis(1,2-dibromobenzene) (PBDE77), and 6,6′-oxybis(1,2,3,4,5-pentabromobenzene) (PBDE209) were selected as the interferents to evaluate their influences on sensing BCDD and TCDD by BUT-17 (Supplementary Fig. 35).”
  - J `PMC6499808`: “We identified 18 regions with significant DNA methylation changes in patients with major psychosis (comb-p Šidák p < 0.05; Fig. 1a; Supplementary Data 2; Supplementary Fig. 6a).”

**Rule:** Point to *Supplementary Fig. S3* / *Supplementary Note 2* and to main-text figures; never to *Appendix B* or *Section 4*. Journal sections are not numbered and are referred to by name if at all.

### 6. Sentence and paragraph length

| measure | C | J |
|---|---:|---:|
| mean sentence length (words) | 21.2 | 26.1 |
| median sentence length | 20 | 24.0 |
| SD of sentence length | 10.7 | 13.1 |
| sentences > 40 words | 5% | 11% |
| sentences < 10 words | 10% | 4% |
| mean paragraph length (words) | 93.2 | 144 |
| mean paragraph length (sentences) | 4.39 | 5.51 |
| one-sentence paragraphs | 10% | 9% |
| paragraphs that are list items | 7% | 2% |

AUC (per-paper mean sentence length, C > J): 0.096; paragraph length in sentences: 0.235; list-item share: 0.778. All three are among the most consistent differences in the study.

**Rule:** Aim for a mean of about 24–28 words per sentence with explicit subordination (*because*, *which*, *whereas*, *although*), keep sentences under 10 words rare (< 5%), write paragraphs of 5–6 sentences (≈ 120–150 words), and turn bulleted lists back into prose.

### 7. Typographic signposting: bold lead-ins, run-in headings, rhetorical questions, footnotes

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| paragraphs opening with a bold phrase (per 100 paragraphs) | 16.3 | 0.08 | 129 | 71% | 3% | 0.85 |
| run-in \paragraph headings | 10.9 | 0.00 | 218 | 48% | 0% | 0.74 |
| bold spans in prose | 31.9 | 15.7 | 2.03 | 90% | 27% | 0.82 |
| sentences ending in '?' | 3.02 | 0.46 | 5.97 | 48% | 10% | 0.69 |
| footnotes | 4.19 | 3.46 | 1.21 | 62% | 10% | 0.75 |

Examples:
  - C `arXiv:2502.19670`: “Datasets. We evaluate DA-GNN and baselines on five commonly used benchmark datasets and two newly introduced datasets, Auto and Garden, …”
  - C `arXiv:2502.17874`: “ICEBERG-Generate learns to mimic collision-induced dissociation by predicting the most likely fragments through recursive removal of atoms and bonds from …”
  - J `PMC6662096`: “Figure 6 a,f shows typical photographs of as‐fabricated MSCAs consisting of 4 MSC units connected in series or in parallel. …”
  - J `PMC8373097`: “Figure 1 illustrates the mechanism of microRNA detection using the proposed plasmonic biosensor. The biosensor consists of a SEIRA‐based device …”
  - C `arXiv:2506.20650`: “Can allocation strategies be learned from past experience?”
  - C `arXiv:2504.11393`: “What underlies differences in decision accuracy when benchmarks and metrics change?”
  - J `PMC7710036`: “Could smear-based ACF be more cost-effective than Xpert-based ACF, in settings such as India?”
  - J `PMC7759951`: “Moderator: Your water broke but you wait for morning, why not go to the hospital that time?”

**Rule:** No bold run-in paragraph headings (*Results.*, *Setup.*), no bold or italic emphasis of ordinary words, no rhetorical questions in running text, no footnotes. Bold in journals is almost only for compound numbers (ACS/RSC/Wiley chemistry) and figure-panel labels.

### 8. Introduction architecture

| introduction property | C | J |
|---|---:|---:|
| states “our contributions” / “in summary, we” / “twofold” | 54% | 7% |
| contains a bulleted or numbered list | 44% | 1% |
| contribution statement + list | 35% | 0% |
| last paragraph contains “Here(,) we / In this study, we” | 10% | 40% |
| roadmap (“The rest of this paper is organized …”, “In Section 3 …”) | 13% | 3% |
| refers to a figure (teaser figure) | 60% | 18% |
| priority claim (“first”, “to the best of our knowledge”) | 18% | 11% |
| first sentence begins with We/Our/In this paper | 0% | 1% |
| first paragraph contains we/our | 13% | 14% |
| median length (words / paragraphs) | 740 / 6 | 646 / 4 |
| paragraphs with ≥ 1 citation | 55% | 65% |

Examples:
  - C `arXiv:2211.15823`: “edback and adapt to the different ways in which users interact with the system. Our Contributions: We present IGL-P, the first IGL strategy for context-dependent feedback, the first use of …”
  - C `arXiv:2301.11305`: “le source models when detecting machine-generated news articles. Contributions. Our main contributions are: (a) the identification and empirical validation of the hypothesis that the curvature of a model’s log probability ”
  - C `arXiv:2305.18436`: “The rest of the paper is organized as follows. In Section 2, we present some background on several equivalent and relaxed formulations of the [MATH] -means clustering problem. In Section …”
  - C `arXiv:2307.08360`: “The rest of the paper is structured as follows. Section 2 provides preliminaries. Section 3 proposes our multi-layer online ensemble approach for universal gradient-variation bounds. Section 4 further improves the …”
  - J `PMC6385528`: “Here, we report the efficient and selective electroreduction of CO2 to formate and acetate by a 2-D Cu-MOF nanosheet catalyst. The FE for the formation of two liquid products reached …”
  - J `PMC6403242`: “In this article, we propose microwave reprogrammable imager by combing machine learning techniques with 2-bit coding metasurface, which are confirmed by proof-of-concept experiments. The proposed microwave imager, after a period …”
  - J `PMC6499808`: “In this work, we perform a genome-wide comparison of DNA methylation in isolated neurons from the frontal cortex of individuals with schizophrenia and bipolar disorder, to those in undiagnosed individuals. …”

Both registers open broadly (only ~13% of introductions mention *we/our* in the first paragraph), so the “funnel” itself is not what distinguishes them; the ending is. **Rule:** End the introduction with one prose paragraph that begins *Here, we …* / *In this study, we …* and states the approach and the main finding; no contribution bullets, no “our contributions are threefold”, no roadmap of sections, no teaser figure reference.

### 9. Section architecture

| top-level section present | C | J |
|---|---:|---:|
| Related Work (top level) | 73% | 0% |
| Background/Preliminaries/Problem setting | 36% | 0% |
| Experiments / Evaluation | 75% | 3% |
| Results | 16% | 61% |
| Results and Discussion | 2% | 30% |
| Discussion | 18% | 61% |
| Methods / Materials and methods / Experimental | 46% | 73% |
| Conclusion(s) | 89% | 42% |
| a heading containing “Limitations” | 22% | 15% |
| ≥ 1 top-level section with a content-specific title | 59% | 16% |

Methods placement in J: after Results in 34 of 74 articles, before Results in 20, no Methods heading in 20 (communications, Chem. Sci./ACS articles with an Experimental section in the SI).

Most frequent top-level sequences (C): INTRO / RELATED / METHODS / EXPERIMENTS / CONCLUSION (8); INTRO / RELATED / X / EXPERIMENTS / CONCLUSION (5); INTRO / X / CONCLUSION (3); INTRO / PRELIM / METHODS / EXPERIMENTS / RELATED / CONCLUSION (3); INTRO / METHODS / EXPERIMENTS / RELATED / CONCLUSION (3).

Most frequent top-level sequences (J): INTRO / RESULTS / DISCUSSION / METHODS (25); INTRO / RESULTS_DISCUSSION / CONCLUSION (7); INTRO / METHODS / RESULTS_DISCUSSION / CONCLUSION (6); INTRO / METHODS / RESULTS / DISCUSSION (5); INTRO / METHODS / RESULTS / DISCUSSION / CONCLUSION (5); INTRO / RESULTS / DISCUSSION / X (4).

**Rule:** Use IMRaD: Introduction → Results (or Results and Discussion) → Discussion → Conclusions (optional) → Methods (Nature, Cell, eLife, PLOS put Methods last; ACS/RSC/Elsevier usually put Experimental first or in the SI). Fold related work into the Introduction and the Discussion; there is no Related Work section, no Preliminaries section and no Experiments section. Limitations belong in the Discussion (Cell Press: “Limitations of the study”).

### 10. Expository and mathematical framing

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| sentence-initial Let/Consider/Recall/Suppose/Assume | 7.25 | 0.08 | 55.3 | 65% | 4% | 0.82 |
| Note that / It is worth noting | 6.34 | 2.29 | 2.73 | 79% | 46% | 0.75 |
| specifically | 7.13 | 1.25 | 5.51 | 84% | 36% | 0.85 |
| while (contrastive or temporal) | 18.1 | 8.46 | 2.14 | 98% | 86% | 0.80 |
| e.g. | 9.21 | 2.32 | 3.91 | 86% | 36% | 0.81 |
| i.e. | 11.5 | 3.38 | 3.36 | 79% | 46% | 0.74 |
| colon (not ratio) | 38.2 | 25.3 | 1.51 | 100% | 92% | 0.75 |

Examples:
  - C `arXiv:2305.01481`: “Let the training dataset contains [MATH] samples, [MATH], where [MATH] is the [MATH] -th input sample and [MATH] is the ground-truth scalar value.”
  - C `arXiv:2506.20650`: “Let [MATH], [MATH] and [MATH], [MATH].”
  - J `PMC6403242`: “Assume that there are K classes of labeled samples, and the center of the k-th class is [MATH], where Ck is the total number of samples in the k-th class.”
  - J `PMC6876772`: “Let Cj = (c1,c2,…,ck) denote the set of ingredient compounds for herb j, where k is the number of compounds.”
  - C `arXiv:2502.19670`: “Specifically, we evaluate the robustness of DA-GNN under commonly utilized node feature noise [CIT], structure noise [CIT], and node label noise scenarios [CIT] on Cora dataset.”
  - C `arXiv:2405.06525`: “Specifically, we retain the original [MATH] convolution to obtain a coarse mask.”
  - J `PMC6347646`: “Specifically, the profiles exhibit alternating phase contrast along the domain pattern under an applied bias of +2 V and is opposite to the profile in the case of an applied …”
  - J `PMC7584603`: “However, it remains unclear whether APOE-mediated disease risk is specifically related to its interactions with TREM2.”

**Rule:** Introduce variables in a Methods subsection in declarative form (*where k is the rate constant*) instead of *Let … / Consider … / Recall that …*; drop *Note that* and *Specifically,* as sentence openers; write *for example* / *that is* in running text more sparingly than *e.g.* / *i.e.*; reserve colons for lists and ratios.

### 11. Evaluative and promotional vocabulary

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| outperform(s/ed/ing) | 5.25 | 0.33 | 14.1 | 75% | 10% | 0.84 |
| state of the art / SOTA | 3.81 | 0.27 | 12.0 | 62% | 7% | 0.78 |
| leverage | 7.06 | 0.22 | 26.5 | 70% | 8% | 0.83 |
| novel | 4.72 | 1.25 | 3.65 | 59% | 32% | 0.65 |
| consistent(ly) (not 'consistent with') | 5.89 | 1.23 | 4.65 | 73% | 32% | 0.77 |
| effective(ly) | 8.72 | 5.13 | 1.69 | 75% | 64% | 0.65 |
| robust(ly/ness) | 7.55 | 1.45 | 5.08 | 48% | 32% | 0.63 |
| challenge(s) / challenging | 6.98 | 2.40 | 2.87 | 73% | 47% | 0.71 |
| key (adjective) | 5.81 | 2.10 | 2.73 | 73% | 43% | 0.71 |
| crucial | 2.45 | 0.76 | 3.08 | 56% | 30% | 0.66 |
| simple / simply | 6.08 | 2.18 | 2.75 | 75% | 36% | 0.72 |
| extensive(ly) | 2.38 | 0.87 | 2.63 | 59% | 24% | 0.69 |
| comprehensive(ly) | 1.77 | 0.63 | 2.69 | 38% | 18% | 0.61 |
| address | 5.17 | 1.50 | 3.37 | 70% | 34% | 0.72 |
| highlight | 3.70 | 1.09 | 3.29 | 64% | 27% | 0.71 |
| motivate | 1.96 | 0.14 | 10.8 | 49% | 7% | 0.71 |
| inspire | 1.74 | 0.35 | 4.41 | 48% | 12% | 0.67 |
| enable | 5.29 | 2.18 | 2.39 | 76% | 43% | 0.70 |
| mitigate | 1.59 | 0.35 | 4.04 | 36% | 11% | 0.63 |
| tackle | 0.76 | 0.16 | 3.76 | 21% | 5% | 0.58 |
| showcase | 0.76 | 0.06 | 7.67 | 21% | 3% | 0.59 |
| delve | 0.38 | 0.00 | 8.56 | 11% | 0% | 0.56 |
| unlock | 0.34 | 0.03 | 5.07 | 10% | 1% | 0.54 |
| (key|core|main) insight/idea | 0.60 | 0.00 | 13.1 | 22% | 0% | 0.61 |
| simple yet effective / simple but powerful | 0.45 | 0.08 | 3.81 | 11% | 3% | 0.54 |
| which we call/dub/term/name; dubbed; coined | 0.83 | 0.11 | 5.54 | 22% | 3% | 0.60 |

Examples:
  - C `arXiv:2306.00392`: “Interestingly, umbral cones slightly outperform penumbral cones in the DiT-B/4 task, which may be a result of patches being over the latent space, and not the input image.”
  - C `arXiv:2409.05816`: “… the 160M parameter scale on eight benchmarks, our approach strongly outperforms DSIR [CIT] (a popular training-free data selection approach based on n-gram statistics) while generally matching the performance of the …”
  - J `PMC7125134`: “In this study we have shown that a fully convolutional deep neural network model can outperform the previous state-of-the-art results for mandibular canal segmentation.”
  - J `PMC9701213`: “It outperforms existing alternative approaches, enabling the fastest ever serial writing and optical refreshing of CGH in non-pixelated, large-area, easily manufacturable, transparent (or reflective) medium as an updateable holographic non-volatile …”
  - C `arXiv:2305.18436`: “Even though the NLR method turns a convex SDP into a nonconvex problem, it leverages the low-rank structure to achieve substantial computational savings.”
  - C `arXiv:2406.00328`: “Let [MATH] be the largest weighted [MATH] leverage score.”
  - J `PMC9799970`: “… as a lever, measured axial displacements of the bead are larger than the lateral deflections of the protofilaments by a leverage factor of approximately twofold (Figure 1—figure supplement 2; [CIT]).”
  - J `PMC7660398`: “As such, BIAFLOWS is a central asset for biologists and bioimage analysts to leverage state-of-the-art bioimaging methods and efficiently reuse them in a different context.”

**Rule:** Replace performance verbs with the measured quantity (*the error decreased from 12% to 7%* instead of *outperforms*); drop *novel*, *state-of-the-art*, *simple yet effective*, *key insight*; use *use* for *leverage/utilize*, *study/examine* for *tackle/address*, *show* for *showcase*; avoid *robust*, *consistent(ly)*, *crucial*, *challenging* unless quantified.

### 12. Journal-preferred stance: hedges, evidentials and formal procedure verbs

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| suggest(s/ed/ing) | 4.15 | 8.65 | 0.48 | 65% | 78% | 0.35 |
| could | 4.53 | 9.85 | 0.46 | 67% | 88% | 0.31 |
| indicate(s/d/ing) | 5.78 | 8.05 | 0.72 | 73% | 86% | 0.39 |
| consistent with | 0.87 | 3.19 | 0.28 | 18% | 57% | 0.29 |
| appear to | 0.26 | 1.04 | 0.29 | 6% | 27% | 0.40 |
| likely | 2.00 | 3.41 | 0.59 | 41% | 51% | 0.43 |
| significant(ly) in a sentence that also reports a statistical test / p value / CI | 0.26 | 2.89 | 0.11 | 6% | 27% | 0.39 |
| carry out (cf. perform, conduct) | 0.38 | 2.18 | 0.19 | 10% | 49% | 0.30 |
| determine | 2.57 | 7.37 | 0.35 | 54% | 74% | 0.30 |
| examine | 1.44 | 4.39 | 0.33 | 36% | 55% | 0.36 |
| reveal | 2.00 | 4.01 | 0.51 | 38% | 61% | 0.38 |
| identify | 3.02 | 5.73 | 0.53 | 56% | 66% | 0.41 |
| in addition | 1.93 | 3.93 | 0.50 | 40% | 80% | 0.31 |
| clear(ly) | 1.25 | 3.46 | 0.37 | 40% | 65% | 0.33 |
| highly | 2.04 | 3.74 | 0.55 | 48% | 64% | 0.39 |
| as well as | 1.96 | 4.34 | 0.46 | 49% | 72% | 0.33 |
| associated with | 1.21 | 3.44 | 0.36 | 33% | 51% | 0.39 |
| attributed to | 0.45 | 1.66 | 0.29 | 16% | 43% | 0.35 |
| in the presence of | 0.30 | 1.75 | 0.20 | 10% | 34% | 0.37 |
| in line with | 0.23 | 1.47 | 0.18 | 10% | 36% | 0.35 |
| contribute to | 0.72 | 1.94 | 0.39 | 25% | 47% | 0.40 |

Examples:
  - C `arXiv:2506.20650`: “… an example, for [MATH], [MATH] can be expressed as the following cost-sensitive logistic loss: [EQ] Next, we show that this surrogate loss is realizable [MATH] -consistent with respect to [MATH].”
  - C `arXiv:2301.11305`: “Surprisingly (but consistent with our findings), they find that smaller models are in fact better proxy models for performing detection with perturbation-based methods like DetectGPT.”
  - J `PMC9728647`: “This is consistent with a mechanism that relies on substrate binding to the photoactivated complex and light absorption by the ligand L as well as (or instead of) the metal.”
  - J `PMC7175272`: “This result is consistent with the SEM analysis.”
  - C `arXiv:2302.12188`: “We also carry out experiments on a more general setting, i.e., WMT’14 news translation task, but find that [MATH] NN-based methods could not achieve significant improvements.”
  - C `arXiv:2412.06540`: “This type of analysis is novel for skills and it has only been carried out for validation loss (e.g., by kaplan2020scalinglawsneurallanguage; hoffmann2022training).”
  - J `PMC7793280`: “The studies of GOLT1B were only carried out in yeast and rice, and they showed that its ortholog, Got1, likely functions in the early cisternae of the Golgi complex in …”
  - J `PMC7068105`: “The simulation was carried out using NPS card = 106 particles.”
  - C `arXiv:2301.11990`: “While all three metrics have statistically significant correlations with the downstream properties we care about, Pearson pairwise alignment seems to have the strongest correlations.”
  - C `arXiv:2507.11847`: “The non-linearity of the link function raises significant concerns regarding both computational and statistical efficiency in GLBs.”
  - J `PMC8478201`: “Data averaged over the significant negative electrode cluster were then subjected to a TIME (time bins) × LIST (List 1 versus List 2) × GROUP (DLPFC versus vertex) ANOVA, which …”
  - J `PMC6876772`: “Still, these machine learning models performed significantly better than the baseline prediction of permutated models, in terms of Balanced accuracy and Matthews coefficient (S1 Fig, p-value < 0.0001, Wilcoxon rank-sum …”

**Rule:** Calibrate claims with *suggest*, *indicate*, *could*, *appear to*, *is consistent with*; reserve *significant(ly)* for statistical significance with the test reported; describe procedures with *carried out*, *determined*, *examined*, *identified*; prefer *as well as*, *in the presence of*, *is attributed to*, *in agreement with*.

### 13. Symbols and number formatting

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| en dash in numeric range (20–40) | 0.23 | 13.3 | 0.02 | 5% | 80% | 0.11 |
| % sign | 11.0 | 37.4 | 0.29 | 56% | 92% | 0.19 |
| opening parenthesis | 119 | 244 | 0.49 | 100% | 100% | 0.14 |
| ~ before a number (approximately) | 0.19 | 5.62 | 0.04 | 6% | 40% | 0.32 |
| number + × / x (3×, 10x) | 1.36 | 6.33 | 0.22 | 19% | 51% | 0.33 |
| vs. / versus | 0.98 | 3.49 | 0.29 | 32% | 60% | 0.32 |
| word/word slash (and/or sense) | 2.38 | 8.48 | 0.28 | 51% | 80% | 0.26 |
| ± sign | 0.30 | 3.85 | 0.09 | 3% | 24% | 0.39 |
| et al. in running text | 13.4 | 2.51 | 5.27 | 70% | 35% | 0.73 |
| & | 1.40 | 0.35 | 3.57 | 29% | 12% | 0.59 |
| w.r.t. | 0.64 | 0.00 | 13.8 | 3% | 0% | 0.52 |
| arrows → ← ↑ ↓ ⇒ | 0.79 | 0.22 | 3.15 | 6% | 5% | 0.51 |

Examples:
  - C `arXiv:2506.20024`: “Such priors are orthogonal to our sliding-window framework and can replace the i.i.d. draws in Algorithms 1–2.”
  - C `arXiv:2302.03169`: “… Appendix B, and find that this variant also improves by 1–1.5% over random selection and heuristic classification on GLUE, but our preliminary version does not improve over DSIR with hashed …”
  - J `PMC8642468`: “… on patients not found in Karda revealed similar age and gender distribution (men 62.7%, median [IQR] age 60 [46–70], women 37.2 median [IQR] age 63 [47–73]) compared to included patients.”
  - J `PMC9041351`: “1H NMR (DMSO-d6, 400 MHz) δ (ppm): 7.07–7.09 (d, 2H), 7.31–7.33 (m, 2H), 7.50–7.52 (m, 2H), 7.62–7.64 (d, 2H).”
  - C `arXiv:2412.06540`: “… In a related but different direction, polo2024tinybenchmarks; polo2024efficient show that inferring low-dimensional latent skills of LLMs can make model evaluation much more efficient, saving up to 140x in computing power.”
  - C `arXiv:2205.15242`: “Table 2 shows the training speed of RepOpt-VGG is around 1.8× as RepVGG.”
  - J `PMC8149689`: “… parameters were set as follow: cutoff energy, 550 eV; k-mesh, 5 × 5 × 1; 20 Å vacuum space for all surfaces; convergence criteria, −0.01 eV/Å and 10−5 eV for …”
  - J `PMC9073203`: “The mixture (1.0 g, 3.0 × 10−3 mol norbornadiene-2,5) was added under argon to the 5.0 × 10−3 M absolute toluene solution of (acac)Rh(CO)2 (0.30 ml, 1.5 × 10−6 mol).”

**Rule:** Use an en dash for ranges (*20–40 °C*), the % sign and SI units with a space, ± for uncertainties, and parentheses for units, abbreviations and figure call-outs. Avoid *w.r.t.*, *&* and arrows in prose; express speed-ups as *3.2 times faster* or *a 3.2-fold increase* rather than *3.2×* (C uses × for comparisons, J mainly for washes and magnification); avoid author-name citations (*Smith et al. [12] showed*) where the journal uses numbered references.

### 14. Connectives and sentence-initial adverbs

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| notably | 2.11 | 0.87 | 2.35 | 49% | 26% | 0.63 |
| in contrast | 3.93 | 2.10 | 1.85 | 71% | 51% | 0.65 |
| then initial | 3.96 | 1.42 | 2.73 | 56% | 35% | 0.64 |
| sentence-initial 'Instead,' | 1.09 | 0.14 | 6.16 | 33% | 7% | 0.63 |
| instead of | 2.34 | 0.93 | 2.45 | 51% | 27% | 0.64 |
| the key (idea/insight/challenge) is | 0.98 | 0.14 | 5.55 | 32% | 7% | 0.63 |
| to this end | 1.13 | 0.25 | 4.00 | 25% | 11% | 0.59 |
| in other words | 0.87 | 0.14 | 4.93 | 21% | 4% | 0.58 |
| intuitively | 1.28 | 0.14 | 7.17 | 33% | 5% | 0.65 |
| concretely | 0.38 | 0.08 | 3.24 | 13% | 3% | 0.55 |
| crucially | 0.41 | 0.03 | 6.04 | 14% | 1% | 0.57 |
| therefore | 4.30 | 6.03 | 0.72 | 67% | 81% | 0.35 |
| interestingly | 0.49 | 1.23 | 0.42 | 18% | 36% | 0.40 |
| taken together | 0.30 | 0.85 | 0.39 | 11% | 30% | 0.41 |

Examples:
  - C `arXiv:2411.06390`: “Then another 4 stages of attention blocks and upsampling grid pooling layers are used to restore the resolution.”
  - C `arXiv:2402.03268`: “Then the probability of following a specific logic rule [MATH] between [MATH] and [MATH] during the random walk would be the sum of the probability of all possible random walk …”
  - J `PMC7411053`: “Then, using a combination of screen-printing and wet-chemical etching, patterned Al electrodes contacted to the p+-Si and n+-Si were fabricated with a thickness of 2 μm and aligned with the …”
  - J `PMC8373097`: “Then, 40 µL of miR‐155 with various concentrations was captured by TDN under the same condition to acquire the absorption spectroscopy.”
  - C `arXiv:2210.02414`: “Altogether, the conceptual uniqueness and engineering efforts enable GLM-130B to exhibit performance that surpasses the level of GPT-3 on a wide range of benchmarks (in total 112 tasks) and also …”
  - C `arXiv:2409.05816`: “… have significant benefits: we could leverage the millions of dollars collectively spent on building these LLMs, and we would have coverage over a large, heterogeneous collection of high-performance models varying …”
  - J `PMC8478201`: “Taken together, our results show that slow rTMS can enhance memory performance and that this memory enhancement effect was associated with increased stimulus-induced beta power decreases, an established correlate of …”
  - J `PMC8253819`: “Altogether, our data support the idea that the interplay between nuclear Gdh for the NAD+-dependent manufacturing of αKG and Tet3 is a hinge that allows metabolism to influence active demethylation …”

**Rule:** Prefer *therefore*, *in addition*, *furthermore*, *taken together* and *interestingly* (all more frequent in J); avoid sentence-initial *Then*, *Instead*, *To this end*, *Intuitively*, *Concretely*, *Crucially*, *In other words* and phrases like *the key idea is*.

### 15. Sentence openers (first word, per 1,000 sentences)

| opener | C | J | C/J | docfreq C | docfreq J |
|---|---:|---:|---:|---:|---:|
| The | 88.5 | 188 | 0.47 | 100% | 100% |
| We | 122 | 46.9 | 2.61 | 100% | 84% |
| Specifically | 11.5 | 1.28 | 8.69 | 70% | 19% |
| Let | 7.59 | 0.14 | 39.8 | 52% | 3% |
| Our | 27.1 | 10.5 | 2.57 | 94% | 62% |
| After | 2.64 | 9.60 | 0.28 | 35% | 69% |
| All | 3.44 | 10.6 | 0.33 | 43% | 73% |
| Note | 7.51 | 1.85 | 3.98 | 56% | 14% |
| A | 10.5 | 20.3 | 0.52 | 86% | 92% |
| For | 43.4 | 28.8 | 1.51 | 100% | 91% |
| While | 11.3 | 4.62 | 2.44 | 79% | 42% |
| In | 80.2 | 60.7 | 1.32 | 100% | 100% |
| More | 6.63 | 2.06 | 3.16 | 67% | 22% |
| Then | 8.39 | 3.77 | 2.21 | 56% | 36% |
| Given | 6.47 | 2.63 | 2.43 | 65% | 28% |
| Since | 6.79 | 3.34 | 2.02 | 63% | 38% |
| Furthermore | 4.64 | 8.46 | 0.55 | 57% | 59% |
| By | 7.91 | 4.34 | 1.81 | 73% | 43% |
| These | 11.8 | 16.9 | 0.70 | 79% | 84% |
| Although | 3.28 | 5.83 | 0.57 | 41% | 51% |
| Each | 4.56 | 2.35 | 1.92 | 48% | 28% |
| At | 3.28 | 5.76 | 0.57 | 44% | 50% |
| If | 4.56 | 2.70 | 1.67 | 43% | 31% |
| To | 38.0 | 32.4 | 1.17 | 98% | 88% |
| Moreover | 5.83 | 8.32 | 0.70 | 48% | 57% |
| There | 2.40 | 4.05 | 0.60 | 32% | 39% |
| Therefore | 6.47 | 8.89 | 0.73 | 52% | 66% |
| This | 44.8 | 39.5 | 1.13 | 100% | 100% |
| Figure | 6.23 | 8.39 | 0.74 | 43% | 36% |
| An | 2.64 | 4.05 | 0.66 | 32% | 47% |

Top two-word openers — C: In this (18.1); In the (11.7); We use (7.75); We also (7.67); In contrast (6.87); As shown (6.63); Note that (6.55); For the (6.31); For example (5.99); It is (5.19); This is (5.03); In particular (4.40); Specifically we (4.32); The results (4.32); As a (3.84). J: In the (9.81); In addition (8.32); In this (7.82); It is (6.97); For the (5.90); However the (4.83); As shown (4.76); This is (4.69); In contrast (4.19); For example (4.19); In order (4.05); These results (3.77); We also (3.70); As a (3.63); On the (3.20).

**Rule:** Start most sentences with the grammatical subject that carries the content (*The …*, *A …*, *All …*, *These …*) or with a prepositional/temporal phrase (*After 100 cycles, …*, *At 25 °C, …*); keep *We*- and *Our*-initial sentences below ~5%, and avoid *Specifically*, *Let*, *Note*, *Given*, *More [specifically]*, *Then*, *Since* and *While* as habitual openers.

## 2. Data-driven keyness (log-likelihood G², docfreq filter ≥ 15% in the over-using corpus)

Lists below are the *lexical* keyness lists (n-grams with digits, single letters and unit symbols removed). The unfiltered lists are in `results.json` → `keyness`. Grouping into categories is manual; topic words are listed separately and were not used to derive rules. Format: n-gram (C/J ratio; docfreq C/J).

### Keyness: over-used in conference papers

- **Authorial presence / self-mention** (35): we (3.25; 1.00/0.95); our (3.63; 1.00/0.93); ⟨S⟩ we (3.30; 1.00/0.84); our method (36.9; 0.62/0.05); ⟨S⟩ our (3.30; 0.94/0.62); of our (4.84; 0.90/0.42); our proposed (20.9; 0.46/0.05); our approach (13.6; 0.56/0.07); this paper (9.24; 0.67/0.12); our experiments (17.2; 0.51/0.04); that our (6.80; 0.62/0.20); we also (2.99; 0.87/0.50); in this paper (9.76; 0.54/0.09); our framework (22.1; 0.24/0.01); our algorithm (29.7; 0.19/0.00); our work (7.41; 0.48/0.11); that we (4.14; 0.60/0.22); that our method (22.9; 0.30/0.00); of our proposed (22.1; 0.27/0.00); where we (8.77; 0.40/0.05); of our method (15.3; 0.27/0.01); effectiveness of our (19.1; 0.30/0.00); our goal is (15.3; 0.22/0.00); our proposed method (14.6; 0.17/0.00); our method is (13.1; 0.17/0.00); ⟨S⟩ our method (10.4; 0.19/0.01); of our approach (9.93; 0.22/0.01); our approach is (12.3; 0.17/0.00); ⟨S⟩ our experiments (12.3; 0.19/0.00); ⟨S⟩ our work (6.25; 0.22/0.04)
- **Procedural verbs in the first person (present tense)** (96): we use (15.0; 0.90/0.11); use (3.59; 0.95/0.74); propose (14.4; 0.83/0.18); introduce (21.7; 0.76/0.07); consider (6.54; 0.71/0.18); we propose (12.2; 0.75/0.15); we can (6.55; 0.79/0.24); compute (11.7; 0.68/0.08); use the (9.65; 0.65/0.14); ⟨S⟩ we use (19.9; 0.63/0.07); we introduce (40.7; 0.57/0.01); generate (4.71; 0.65/0.36); learn (10.4; 0.52/0.08); train (9.91; 0.57/0.05); evaluate (4.71; 0.81/0.34); we compare (25.4; 0.59/0.03); propose a (16.9; 0.54/0.03); we use the (10.1; 0.60/0.07); we evaluate (15.5; 0.52/0.01); we adopt (19.6; 0.48/0.01); we employ (34.2; 0.30/0.00); we conduct (24.6; 0.43/0.01); we present (9.62; 0.63/0.08); we consider (4.84; 0.56/0.11); to generate (4.38; 0.46/0.28); propose to (22.6; 0.25/0.01); we find (8.47; 0.35/0.08); we observe (8.91; 0.49/0.07); we show (4.62; 0.63/0.27); we propose a (14.4; 0.49/0.03)
- **Evaluative / promotional** (21): achieves (41.3; 0.63/0.03); across (3.63; 0.86/0.45); better (3.76; 0.89/0.58); outperforms (24.0; 0.63/0.05); existing (5.89; 0.81/0.24); leverage (22.4; 0.51/0.05); guarantees (30.1; 0.25/0.01); improves (10.8; 0.60/0.14); optimal (4.83; 0.60/0.41); effectiveness (13.1; 0.65/0.09); capabilities (12.8; 0.46/0.11); effectiveness of (10.1; 0.54/0.08); the effectiveness (9.76; 0.51/0.08); the effectiveness of (9.29; 0.51/0.08); consistently outperforms (22.9; 0.27/0.00); across all (6.07; 0.43/0.11); across various (20.6; 0.29/0.00); across different (12.4; 0.32/0.03); with the highest (11.4; 0.17/0.01); demonstrate the effectiveness (13.8; 0.19/0.00); is able to (4.12; 0.19/0.08)
- **Mathematical-expository framing** (40): where (4.35; 1.00/0.74); is (1.67; 1.00/1.00); let (42.2; 0.57/0.04); ⟨S⟩ let (35.1; 0.52/0.03); given (2.87; 0.94/0.58); can (1.61; 1.00/0.96); theorem (28.3; 0.22/0.03); denote (19.8; 0.51/0.04); is a (2.31; 1.00/0.86); the proof (38.0; 0.24/0.00); given a (17.6; 0.46/0.04); set of (3.62; 0.70/0.32); the following (3.16; 0.79/0.51); denote the (20.0; 0.40/0.03); is the (2.00; 0.97/0.77); the probability (12.2; 0.32/0.04); for any (5.39; 0.33/0.16); ⟨S⟩ given a (18.2; 0.35/0.01); as follows (5.05; 0.65/0.19); probability of (10.5; 0.29/0.05); proof is (22.9; 0.16/0.00); such that (6.07; 0.41/0.08); the true (6.68; 0.35/0.07); sequence of (13.1; 0.30/0.03); space of (15.8; 0.27/0.01); a sequence (15.8; 0.24/0.01); assume that (9.57; 0.27/0.05); ⟨S⟩ consider (20.6; 0.21/0.00); the probability of (19.9; 0.19/0.00); a sequence of (19.1; 0.21/0.00)
- **Discourse signposting / cross-reference** (44): appendix (143; 0.83/0.03); in appendix (175; 0.68/0.00); section (5.77; 0.89/0.34); in section (17.0; 0.57/0.05); details (4.66; 0.79/0.39); this section (12.4; 0.71/0.05); appendix a (50.8; 0.52/0.00); in this section (12.9; 0.62/0.05); ⟨S⟩ in this (3.01; 0.94/0.62); see appendix (35.7; 0.30/0.00); in table (3.32; 0.78/0.35); note that (3.44; 0.68/0.28); ⟨S⟩ note (4.97; 0.54/0.12); goal is (17.8; 0.54/0.03); in appendix a (30.4; 0.33/0.00); goal is to (16.4; 0.49/0.03); to appendix (27.4; 0.17/0.00); refer to (7.58; 0.41/0.08); the appendix (18.7; 0.30/0.01); ⟨S⟩ see (11.8; 0.29/0.03); ⟨S⟩ note that (4.25; 0.49/0.12); provided in appendix (22.1; 0.22/0.00); in this (1.78; 0.98/0.86); shown in table (5.01; 0.33/0.14); in the appendix (13.8; 0.27/0.01); ⟨S⟩ in table (17.6; 0.25/0.00); found in appendix (16.1; 0.21/0.00); objective is to (15.3; 0.16/0.00); the goal is (11.9; 0.29/0.01); ⟨S⟩ to address (4.24; 0.35/0.11)
- **Connectives, framing phrases and function words** (30): on (1.64; 1.00/0.99); this (1.59; 1.00/1.00); ⟨S⟩ specifically (10.1; 0.70/0.19); specifically (5.51; 0.84/0.36); to (1.22; 1.00/1.00); ⟨S⟩ in (1.70; 1.00/1.00); each (1.91; 1.00/0.85); more (1.87; 1.00/0.97); while (2.14; 0.98/0.86); ⟨S⟩ for (1.91; 1.00/0.89); ⟨S⟩ while (3.26; 0.79/0.41); the problem (7.83; 0.48/0.09); these methods (7.17; 0.48/0.11); ⟨S⟩ more (4.35; 0.67/0.18); for instance (4.76; 0.52/0.15); ⟨S⟩ for instance (4.89; 0.43/0.12); models such as (14.6; 0.21/0.00); allows us to (7.25; 0.21/0.04); ⟨S⟩ this approach (6.48; 0.30/0.05); ⟨S⟩ the key (9.44; 0.25/0.01); ⟨S⟩ in particular (2.90; 0.38/0.28); the problem of (5.77; 0.24/0.04); in terms of (2.45; 0.51/0.28); ⟨S⟩ more specifically (6.98; 0.17/0.03); ⟨S⟩ while these (9.31; 0.16/0.00); methods such as (5.82; 0.22/0.04); ⟨S⟩ in contrast (2.02; 0.65/0.41); ⟨S⟩ the results (2.48; 0.44/0.23); ⟨S⟩ for a (3.55; 0.33/0.12); serves as a (5.25; 0.27/0.04)
- *Topic / domain vocabulary, excluded from interpretation* (184): model; models; tasks; training; llms; latent; text; image; llm; noise; attention; task; reasoning; alignment; algorithm; generation; performance; knowledge; token; methods; problem; tokens; learning; datasets; pre-trained; semantic; benchmarks; space; sampling; loss; inference; fine-tuning; setting; data; language; diffusion; dataset; bound; target; encoder; pretraining; probability; domain; graph; clip; method; the model; prompt; representations; zero-shot; trajectory; generalization; bounds; scaling; baselines; similarity; diffusion models; set; generative; scenarios

### Keyness: over-used in journal articles

- **Past tense and passive procedure (reporting)** (96): were (0.04; 0.48/1.00); was (0.05; 0.57/0.99); performed (0.12; 0.33/0.80); was used (0.04; 0.06/0.76); was performed (0.01; 0.00/0.57); cells were (0.01; 0.00/0.26); reported (0.14; 0.27/0.84); had (0.06; 0.10/0.54); showed (0.16; 0.21/0.73); increased (0.13; 0.25/0.72); did (0.06; 0.08/0.59); calculated (0.11; 0.19/0.74); prepared (0.03; 0.02/0.57); did not (0.05; 0.06/0.57); confirmed (0.05; 0.03/0.62); decreased (0.03; 0.02/0.50); incubated (0.02; 0.00/0.23); was used to (0.03; 0.02/0.50); washed (0.02; 0.00/0.24); observed (0.40; 0.63/0.89); was observed (0.02; 0.00/0.55); examined (0.05; 0.03/0.43); samples were (0.05; 0.03/0.41); found (0.37; 0.57/0.84); was also (0.05; 0.03/0.59); identified (0.12; 0.10/0.53); were used (0.10; 0.06/0.55); were performed (0.06; 0.03/0.53); obtained (0.36; 0.51/0.82); data were (0.03; 0.00/0.34)
- **Evidential and hedged stance** (17): no (0.39; 0.68/0.88); previously (0.21; 0.27/0.66); could be (0.33; 0.37/0.70); these data (0.06; 0.02/0.24); consistent with (0.26; 0.17/0.57); been shown (0.14; 0.08/0.42); consistent with the (0.16; 0.06/0.42); previously reported (0.06; 0.00/0.28); ⟨S⟩ no (0.09; 0.02/0.30); ⟨S⟩ these data (0.06; 0.00/0.16); been reported (0.09; 0.02/0.31); no significant (0.07; 0.00/0.19); has been shown (0.12; 0.03/0.30); been shown to (0.17; 0.06/0.35); ⟨S⟩ as expected (0.10; 0.02/0.27); we hypothesized that (0.10; 0.00/0.18); studies have shown (0.12; 0.00/0.18)
- **Complex prepositions and nominal phrasing** (75): at (0.38; 0.94/1.00); ⟨S⟩ the (0.59; 1.00/1.00); of (0.82; 1.00/1.00); after (0.33; 0.70/0.92); group (0.19; 0.21/0.61); groups (0.15; 0.21/0.59); presence of (0.09; 0.10/0.58); formation of (0.02; 0.00/0.47); the presence (0.11; 0.11/0.58); the presence of (0.10; 0.10/0.57); of the (0.76; 1.00/1.00); at the (0.43; 0.75/0.99); effect (0.33; 0.37/0.80); effects (0.21; 0.24/0.58); activity of (0.03; 0.00/0.31); in the (0.73; 1.00/1.00); study (0.45; 0.71/0.80); the formation (0.03; 0.00/0.38); concentration of (0.03; 0.00/0.41); the formation of (0.03; 0.00/0.38); expression of (0.07; 0.03/0.18); surface of (0.03; 0.00/0.31); this study (0.17; 0.11/0.42); activation of (0.04; 0.00/0.26); the surface of (0.04; 0.00/0.27); density of (0.09; 0.03/0.34); differences in (0.21; 0.14/0.32); after the (0.19; 0.16/0.51); increase in (0.27; 0.19/0.47); addition of (0.15; 0.06/0.35)
- **Laboratory reporting formulae** (8): room temperature (0.02; 0.00/0.43); room (0.05; 0.03/0.50); at room (0.03; 0.00/0.42); at room temperature (0.03; 0.00/0.42); in situ (0.03; 0.00/0.24); purchased from (0.04; 0.00/0.20); were purchased from (0.08; 0.00/0.19); approved by the (0.11; 0.00/0.16)
- *Topic / domain vocabulary, excluded from interpretation* (158): cells; cell; reaction; surface; supplementary; activity; patients; catalyst; water; figure; porous; energy; electron; co; expression; metal; electrolyte; formation; oxygen; acid; treatment; electrode; protein; age; catalysts; media; conditions; measurements; the reaction; the surface; charge; disease; na; materials; catalytic; absorption; resistance; nanoparticles; concentration; dna; magnetic; fluorescence; reactions; patient; cu; ir; electrochemical; years; delivery; x-ray; mouse; ligand; clinical; signaling; care; active; presence; films; si; activation

⟨S⟩ marks the start of a sentence.

## 3. Phrasal and multi-word verbs

All listed verb + particle combinations were searched with inflection (and an optional pronoun object, e.g. *figure it out*). Rows with zero hits in both corpora are listed at the end.

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| carry out (cf. perform, conduct) | 0.38 | 2.18 | 0.19 | 10% | 49% | 0.30 |
| account for (cf. explain, represent) | 1.40 | 1.15 | 1.21 | 35% | 28% | 0.54 |
| build on (cf. extend) | 1.02 | 0.11 | 6.72 | 29% | 5% | 0.62 |
| come from (cf. originate, derive) | 0.76 | 0.33 | 2.13 | 16% | 10% | 0.54 |
| scale up (cf. increase, enlarge) | 0.83 | 0.22 | 3.29 | 14% | 5% | 0.54 |
| take into account (cf. consider) | 0.30 | 0.38 | 0.81 | 11% | 11% | 0.50 |
| build upon (cf. extend) | 0.68 | 0.00 | 14.6 | 22% | 0% | 0.61 |
| turn out (cf. prove (to be)) | 0.11 | 0.41 | 0.35 | 3% | 8% | 0.47 |
| stem from (cf. originate in, arise from) | 0.38 | 0.11 | 2.69 | 13% | 5% | 0.54 |
| look at (cf. examine, consider) | 0.19 | 0.27 | 0.74 | 8% | 10% | 0.49 |
| open up (cf. enable, create) | 0.23 | 0.19 | 1.15 | 8% | 8% | 0.50 |
| make use of (cf. use) | 0.26 | 0.14 | 1.69 | 10% | 5% | 0.52 |
| point out (cf. note, indicate) | 0.23 | 0.14 | 1.49 | 8% | 5% | 0.51 |
| set up (cf. establish, configure) | 0.11 | 0.25 | 0.55 | 5% | 11% | 0.47 |
| rule out (cf. exclude) | 0.08 | 0.27 | 0.39 | 3% | 10% | 0.47 |
| filter out (cf. remove, exclude) | 0.23 | 0.11 | 1.74 | 6% | 3% | 0.52 |
| shed light on (cf. clarify, elucidate) | 0.26 | 0.06 | 2.99 | 11% | 3% | 0.54 |
| delve into (cf. examine) | 0.30 | 0.00 | 7.04 | 10% | 0% | 0.55 |
| take advantage of (cf. exploit, use) | 0.08 | 0.19 | 0.52 | 3% | 8% | 0.47 |
| give rise to (cf. produce, cause) | 0.04 | 0.22 | 0.33 | 2% | 11% | 0.45 |
| speed up (cf. accelerate) | 0.23 | 0.03 | 3.60 | 6% | 1% | 0.53 |
| go through (cf. undergo, examine) | 0.11 | 0.08 | 1.24 | 5% | 3% | 0.51 |
| think of (cf. regard, consider) | 0.15 | 0.03 | 2.61 | 6% | 1% | 0.53 |
| slow down (cf. decelerate, retard) | 0.04 | 0.14 | 0.47 | 2% | 3% | 0.49 |
| make up (cf. constitute, comprise) | 0.08 | 0.08 | 0.95 | 2% | 4% | 0.49 |
| come up with (cf. devise, propose) | 0.15 | 0.00 | 4.02 | 6% | 0% | 0.53 |
| break down (cf. decompose) | 0.04 | 0.11 | 0.55 | 2% | 4% | 0.49 |
| draw on (cf. use) | 0.04 | 0.08 | 0.67 | 2% | 3% | 0.49 |
| find out (cf. determine, establish) | 0.11 | 0.00 | 3.26 | 5% | 0% | 0.52 |
| end up (cf. eventually (verb)) | 0.08 | 0.03 | 1.64 | 3% | 1% | 0.51 |
| look into (cf. investigate, examine) | 0.04 | 0.06 | 0.84 | 2% | 3% | 0.49 |
| cut off (cf. truncate) | 0.04 | 0.06 | 0.84 | 2% | 3% | 0.49 |
| bring about (cf. cause, effect) | 0.00 | 0.08 | 0.38 | 0% | 3% | 0.49 |
| figure out (cf. determine, resolve) | 0.08 | 0.00 | 2.52 | 3% | 0% | 0.52 |
| go beyond (cf. exceed, extend) | 0.04 | 0.03 | 1.14 | 2% | 1% | 0.50 |
| narrow down (cf. restrict) | 0.00 | 0.06 | 0.48 | 0% | 1% | 0.49 |
| look for (cf. seek) | 0.00 | 0.06 | 0.48 | 0% | 3% | 0.49 |
| get rid of (cf. eliminate) | 0.00 | 0.06 | 0.48 | 0% | 1% | 0.49 |
| wipe out (cf. eliminate) | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| work out (cf. derive, solve) | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| plug in (cf. substitute) | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| put forward (cf. propose) | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| keep track of (cf. monitor, record) | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| stand out (cf. be distinctive) | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| sum up (cf. summarize) | 0.00 | 0.03 | 0.65 | 0% | 1% | 0.49 |
| fill in (cf. complete) | 0.00 | 0.03 | 0.65 | 0% | 1% | 0.49 |
| **all idiomatic verb + particle combinations above** | 5.93 | 2.81 | 2.09 | 82% | 57% | 0.68 |
| **formal multi-word verbs (carry out, account for, give rise to, take into account, …)** | 3.36 | 4.91 | 0.69 | 68% | 77% | 0.41 |

Zero occurrences in both corpora: boil down to, pin down, single out, spell out, lay out, kick off, roll out, zoom in, dive into, leave out, give up, come into play, show up, bring together, pay attention to.

Data-driven verb + adverbial-particle bigrams (up/out/down/off/back/over/…) with ≥ 4 documents: carried out (0.19/2.07); distribution over (0.76/0.00); averaged over (0.19/0.19); performance over (0.34/0.03); advantages over (0.11/0.14); set up (0.04/0.22); improvement over (0.23/0.03); scale up (0.34/0.05); average over (0.23/0.08); carry out (0.15/0.08); point out (0.19/0.08); advantage over (0.15/0.08); taken over (0.19/0.03); control over (0.30/0.08); scaled up (0.08/0.16); opens up (0.08/0.08); turns out (0.11/0.14); distributions over (0.15/0.00); improves over (0.30/0.00); scaling up (0.23/0.00).

Single-word counterparts:

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| determine | 2.57 | 7.37 | 0.35 | 54% | 74% | 0.30 |
| examine | 1.44 | 4.39 | 0.33 | 36% | 55% | 0.36 |
| reveal | 2.00 | 4.01 | 0.51 | 38% | 61% | 0.38 |
| observe | 9.06 | 11.8 | 0.77 | 84% | 90% | 0.39 |
| obtain | 8.27 | 8.76 | 0.94 | 73% | 86% | 0.41 |
| attribute | 2.27 | 1.91 | 1.18 | 32% | 47% | 0.41 |
| identify | 3.02 | 5.73 | 0.53 | 56% | 66% | 0.41 |
| investigate | 2.68 | 3.82 | 0.71 | 52% | 65% | 0.43 |
| ascribe | 0.04 | 0.44 | 0.18 | 2% | 15% | 0.43 |
| exclude | 0.60 | 1.61 | 0.39 | 18% | 28% | 0.44 |
| elucidate | 0.38 | 0.57 | 0.69 | 8% | 18% | 0.45 |
| assess | 2.34 | 3.14 | 0.75 | 40% | 46% | 0.47 |
| perform | 9.17 | 11.0 | 0.83 | 89% | 84% | 0.48 |
| constitute | 0.15 | 0.27 | 0.62 | 6% | 10% | 0.48 |
| eliminate | 0.53 | 0.55 | 0.97 | 19% | 20% | 0.50 |
| facilitate | 1.77 | 1.72 | 1.03 | 43% | 45% | 0.50 |
| accelerate | 0.87 | 0.79 | 1.09 | 22% | 20% | 0.51 |
| omit | 0.30 | 0.11 | 2.21 | 8% | 4% | 0.52 |
| comprise | 1.13 | 0.90 | 1.25 | 33% | 27% | 0.54 |
| conduct | 4.15 | 3.38 | 1.22 | 70% | 61% | 0.56 |
| establish | 2.53 | 1.53 | 1.63 | 49% | 40% | 0.57 |
| demonstrate | 9.02 | 6.22 | 1.45 | 89% | 81% | 0.62 |
| utilize | 4.79 | 1.75 | 2.70 | 67% | 42% | 0.65 |
| extend | 3.96 | 1.53 | 2.54 | 71% | 47% | 0.67 |
| evaluate | 9.40 | 4.26 | 2.19 | 87% | 65% | 0.73 |
| propose | 19.6 | 3.16 | 6.11 | 97% | 53% | 0.89 |

Finding: idiomatic phrasal verbs are rare in *both* human corpora (C 5.9, J 2.8 per 10k words; most items < 0.5). The difference that matters is not *find out* vs *determine* (both corpora avoid *find out*) but (i) the journal habit of *carried out* / *performed* / *determined* / *examined* for procedures, and (ii) conference habits such as *build on/upon*, *focus on*, *rely on*, *refer to* and *scale up*. Prepositional verbs:

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| focus on | 5.96 | 1.99 | 2.95 | 81% | 27% | 0.80 |
| refer to | 3.74 | 0.98 | 3.67 | 62% | 23% | 0.71 |
| rely on | 2.38 | 0.66 | 3.44 | 56% | 19% | 0.70 |
| based on | 10.2 | 7.39 | 1.38 | 98% | 74% | 0.68 |
| such as | 11.2 | 6.98 | 1.61 | 92% | 92% | 0.64 |
| in terms of | 2.42 | 0.95 | 2.45 | 51% | 28% | 0.63 |
| consist of | 2.60 | 1.77 | 1.46 | 60% | 38% | 0.61 |
| lead to | 5.89 | 5.10 | 1.15 | 84% | 78% | 0.57 |
| with respect to | 2.00 | 0.98 | 1.99 | 32% | 28% | 0.53 |
| result in | 5.66 | 5.51 | 1.03 | 87% | 85% | 0.52 |
| depend on | 2.64 | 2.05 | 1.28 | 43% | 42% | 0.51 |
| compared with | 6.53 | 7.67 | 0.85 | 87% | 86% | 0.47 |
| as a function of | 0.45 | 1.04 | 0.46 | 11% | 23% | 0.44 |
| in order to | 1.89 | 2.54 | 0.75 | 35% | 50% | 0.42 |
| due to | 6.04 | 8.13 | 0.74 | 87% | 88% | 0.42 |
| in response to | 0.04 | 0.87 | 0.10 | 2% | 18% | 0.42 |
| contribute to | 0.72 | 1.94 | 0.39 | 25% | 47% | 0.40 |
| associated with | 1.21 | 3.44 | 0.36 | 33% | 51% | 0.39 |
| in the presence of | 0.30 | 1.75 | 0.20 | 10% | 34% | 0.37 |
| in line with | 0.23 | 1.47 | 0.18 | 10% | 36% | 0.35 |
| attributed to | 0.45 | 1.66 | 0.29 | 16% | 43% | 0.35 |
| as well as | 1.96 | 4.34 | 0.46 | 49% | 72% | 0.33 |

**Rule:** Replace idiomatic phrasal verbs by single verbs (*determine*, *examine*, *exclude*, *devise*, *accelerate*, *omit*, *extend*); keep the formal multi-word verbs that journals use (*carry out*, *account for*, *give rise to*, *take into account*, *result in*, *lead to*, *consist of*).

## 4. Contrastive and rhetorical templates, hedges and boosters (full tables)

### contrastive template

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| instead of | 2.34 | 0.93 | 2.45 | 51% | 27% | 0.64 |
| sentence-initial 'Instead,' | 1.09 | 0.14 | 6.16 | 33% | 7% | 0.63 |
| beyond (any use) | 1.77 | 0.85 | 2.04 | 41% | 26% | 0.59 |
| rather than | 2.11 | 1.23 | 1.69 | 46% | 39% | 0.57 |
| not X but Y (excluding 'not only ... but also') | 0.57 | 0.41 | 1.34 | 19% | 15% | 0.53 |
| whether ... or | 0.72 | 0.93 | 0.79 | 24% | 31% | 0.47 |
| not only ... (but also) | 1.62 | 1.42 | 1.14 | 43% | 39% | 0.52 |
| ', not Y' corrective apposition | 0.23 | 0.30 | 0.79 | 10% | 14% | 0.48 |
| 'X and Y alike' | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| not just / not merely / not simply | 0.19 | 0.19 | 0.99 | 6% | 7% | 0.50 |
| go/goes/going beyond | 0.04 | 0.03 | 1.14 | 2% | 1% | 0.50 |
| more than just / merely | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |

### rhetorical template

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| imperatives: Recall/Consider/Let/Suppose (sentence-initial) | 7.25 | 0.08 | 55.3 | 65% | 4% | 0.82 |
| Note that / It is worth noting / notice that | 6.34 | 2.29 | 2.73 | 79% | 46% | 0.75 |
| sentence ending with '?' | 3.02 | 0.46 | 5.97 | 48% | 10% | 0.69 |
| intuitively | 1.28 | 0.14 | 7.17 | 33% | 5% | 0.65 |
| the key (idea/insight/challenge) is | 0.98 | 0.14 | 5.55 | 32% | 7% | 0.63 |
| (key|core|main) insight/idea | 0.60 | 0.00 | 13.1 | 22% | 0% | 0.61 |
| to this end | 1.13 | 0.25 | 4.00 | 25% | 11% | 0.59 |
| in other words | 0.87 | 0.14 | 4.93 | 21% | 4% | 0.58 |
| concretely | 0.38 | 0.08 | 3.24 | 13% | 3% | 0.55 |
| in short / in a nutshell | 0.08 | 0.22 | 0.47 | 2% | 10% | 0.46 |
| this means (that) | 0.45 | 0.27 | 1.56 | 16% | 11% | 0.53 |
| ', that is,' / 'That is,' | 0.45 | 0.22 | 1.88 | 14% | 11% | 0.52 |
| in doing so / by doing so | 0.11 | 0.06 | 1.55 | 3% | 3% | 0.50 |
| put simply / simply put / put differently | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |

### connective / stance adverb

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| specifically | 7.13 | 1.25 | 5.51 | 84% | 36% | 0.85 |
| while | 18.1 | 8.46 | 2.14 | 98% | 86% | 0.80 |
| in addition | 1.93 | 3.93 | 0.50 | 40% | 80% | 0.31 |
| therefore | 4.30 | 6.03 | 0.72 | 67% | 81% | 0.35 |
| in contrast | 3.93 | 2.10 | 1.85 | 71% | 51% | 0.65 |
| then initial | 3.96 | 1.42 | 2.73 | 56% | 35% | 0.64 |
| notably | 2.11 | 0.87 | 2.35 | 49% | 26% | 0.63 |
| additionally | 2.76 | 1.85 | 1.47 | 62% | 36% | 0.62 |
| interestingly | 0.49 | 1.23 | 0.42 | 18% | 36% | 0.40 |
| taken together | 0.30 | 0.85 | 0.39 | 11% | 30% | 0.41 |
| although | 2.64 | 3.77 | 0.71 | 56% | 68% | 0.41 |
| on the other hand | 1.44 | 0.93 | 1.52 | 43% | 30% | 0.57 |
| whereas | 1.13 | 1.69 | 0.68 | 24% | 39% | 0.43 |
| finally | 2.87 | 2.10 | 1.36 | 56% | 47% | 0.57 |
| crucially | 0.41 | 0.03 | 6.04 | 14% | 1% | 0.57 |
| however | 12.3 | 10.6 | 1.16 | 100% | 93% | 0.56 |
| furthermore | 2.30 | 3.33 | 0.70 | 57% | 61% | 0.44 |
| consequently | 1.36 | 0.93 | 1.44 | 35% | 26% | 0.56 |
| overall | 3.66 | 3.30 | 1.11 | 64% | 50% | 0.55 |
| indeed | 0.68 | 1.39 | 0.51 | 19% | 31% | 0.45 |
| in particular | 2.45 | 1.09 | 2.19 | 40% | 40% | 0.55 |
| moreover | 2.79 | 3.22 | 0.87 | 48% | 57% | 0.45 |
| similarly | 1.81 | 1.34 | 1.34 | 43% | 35% | 0.55 |
| hence | 1.77 | 1.17 | 1.49 | 36% | 27% | 0.55 |
| nonetheless | 0.49 | 0.41 | 1.18 | 19% | 11% | 0.54 |
| first second | 3.10 | 2.26 | 1.36 | 54% | 50% | 0.54 |
| as such | 0.11 | 0.33 | 0.43 | 5% | 12% | 0.46 |
| importantly | 0.64 | 1.23 | 0.54 | 21% | 28% | 0.46 |
| remarkably | 0.30 | 0.33 | 0.93 | 13% | 5% | 0.54 |
| conversely | 0.57 | 0.27 | 1.91 | 16% | 10% | 0.53 |
| thus | 6.98 | 6.49 | 1.07 | 81% | 74% | 0.53 |
| in fact | 0.72 | 0.44 | 1.58 | 22% | 18% | 0.53 |
| nevertheless | 0.49 | 0.87 | 0.59 | 18% | 22% | 0.48 |
| strikingly | 0.04 | 0.14 | 0.47 | 2% | 5% | 0.48 |
| accordingly | 0.38 | 0.44 | 0.88 | 14% | 19% | 0.48 |
| namely | 0.45 | 0.57 | 0.81 | 14% | 16% | 0.49 |
| surprisingly | 0.38 | 0.25 | 1.45 | 11% | 11% | 0.51 |
| to summarize | 1.09 | 0.95 | 1.14 | 38% | 42% | 0.50 |

### hedge

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| consistent with | 0.87 | 3.19 | 0.28 | 18% | 57% | 0.29 |
| could | 4.53 | 9.85 | 0.46 | 67% | 88% | 0.31 |
| suggest(s/ed/ing) | 4.15 | 8.65 | 0.48 | 65% | 78% | 0.35 |
| tend to | 1.81 | 0.98 | 1.80 | 44% | 20% | 0.61 |
| indicate(s/d/ing) | 5.78 | 8.05 | 0.72 | 73% | 86% | 0.39 |
| appear to | 0.26 | 1.04 | 0.29 | 6% | 27% | 0.40 |
| potential(ly) (includes electrochemical 'potential') | 5.21 | 8.16 | 0.64 | 79% | 82% | 0.41 |
| approximately | 0.72 | 1.58 | 0.47 | 21% | 38% | 0.41 |
| likely | 2.00 | 3.41 | 0.59 | 41% | 51% | 0.43 |
| relatively | 1.62 | 1.88 | 0.87 | 43% | 53% | 0.45 |
| probable / probably | 0.19 | 0.76 | 0.29 | 8% | 16% | 0.45 |
| partially / partly | 0.64 | 0.90 | 0.73 | 19% | 27% | 0.46 |
| might | 1.36 | 2.62 | 0.53 | 36% | 42% | 0.46 |
| presumably | 0.08 | 0.25 | 0.43 | 3% | 11% | 0.46 |
| to some extent | 0.11 | 0.25 | 0.55 | 3% | 8% | 0.48 |
| putative | 0.00 | 0.11 | 0.31 | 0% | 4% | 0.48 |
| seem(s/ed) | 0.72 | 0.79 | 0.91 | 21% | 24% | 0.48 |
| perhaps | 0.19 | 0.19 | 0.99 | 8% | 5% | 0.51 |
| possible / possibly | 4.27 | 4.09 | 1.04 | 73% | 72% | 0.51 |
| may | 9.06 | 9.82 | 0.92 | 78% | 74% | 0.51 |
| unlikely | 0.23 | 0.19 | 1.15 | 8% | 10% | 0.49 |

### booster / promotional

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| outperform(s/ed/ing) | 5.25 | 0.33 | 14.1 | 75% | 10% | 0.84 |
| state of the art / SOTA | 3.81 | 0.27 | 12.0 | 62% | 7% | 0.78 |
| consistent(ly) (not 'consistent with') | 5.89 | 1.23 | 4.65 | 73% | 32% | 0.77 |
| simple / simply | 6.08 | 2.18 | 2.75 | 75% | 36% | 0.72 |
| challenge(s) / challenging | 6.98 | 2.40 | 2.87 | 73% | 47% | 0.71 |
| key (adjective) | 5.81 | 2.10 | 2.73 | 73% | 43% | 0.71 |
| extensive(ly) | 2.38 | 0.87 | 2.63 | 59% | 24% | 0.69 |
| clear(ly) | 1.25 | 3.46 | 0.37 | 40% | 65% | 0.33 |
| crucial | 2.45 | 0.76 | 3.08 | 56% | 30% | 0.66 |
| substantial(ly) | 2.64 | 1.06 | 2.42 | 51% | 23% | 0.66 |
| novel | 4.72 | 1.25 | 3.65 | 59% | 32% | 0.65 |
| effective(ly) | 8.72 | 5.13 | 1.69 | 75% | 64% | 0.65 |
| robust(ly/ness) | 7.55 | 1.45 | 5.08 | 48% | 32% | 0.63 |
| highly | 2.04 | 3.74 | 0.55 | 48% | 64% | 0.39 |
| always | 1.47 | 0.52 | 2.68 | 35% | 18% | 0.61 |
| comprehensive(ly) | 1.77 | 0.63 | 2.69 | 38% | 18% | 0.61 |
| significant(ly) in a sentence that also reports a statistical test / p value / CI | 0.26 | 2.89 | 0.11 | 6% | 27% | 0.39 |
| the first / for the first time (includes ordinal uses) | 5.66 | 3.93 | 1.44 | 73% | 66% | 0.60 |
| fundamental(ly) | 1.44 | 0.46 | 2.89 | 35% | 19% | 0.60 |
| efficient(ly) | 5.66 | 3.44 | 1.64 | 71% | 58% | 0.60 |
| essential(ly) | 1.77 | 1.04 | 1.68 | 44% | 28% | 0.59 |
| significant(ly) with no statistical test in the same sentence (non-technical intensifier) | 10.8 | 8.81 | 1.22 | 90% | 88% | 0.59 |
| competitive | 0.76 | 0.22 | 3.00 | 25% | 10% | 0.58 |
| considerably | 0.34 | 0.93 | 0.40 | 11% | 27% | 0.42 |
| impressive | 0.60 | 0.19 | 2.71 | 21% | 7% | 0.57 |
| strong(ly) | 3.85 | 3.60 | 1.07 | 56% | 66% | 0.43 |
| critical(ly) | 1.93 | 1.53 | 1.25 | 52% | 35% | 0.57 |
| principled | 0.53 | 0.00 | 11.6 | 13% | 0% | 0.56 |
| promising | 3.13 | 1.55 | 1.98 | 49% | 40% | 0.55 |
| dramatic(ally) | 0.26 | 0.49 | 0.58 | 10% | 19% | 0.46 |
| obviously | 0.26 | 0.95 | 0.31 | 11% | 19% | 0.46 |
| significant(ly), all uses | 11.1 | 11.7 | 0.94 | 90% | 89% | 0.54 |
| vast(ly) | 0.53 | 0.16 | 2.71 | 14% | 8% | 0.53 |
| seamless | 0.26 | 0.08 | 2.38 | 6% | 1% | 0.53 |
| drastic(ally) | 0.23 | 0.30 | 0.79 | 6% | 11% | 0.48 |
| elegant | 0.00 | 0.11 | 0.31 | 0% | 4% | 0.48 |
| unprecedented | 0.04 | 0.11 | 0.55 | 2% | 5% | 0.48 |
| never | 0.38 | 0.25 | 1.45 | 13% | 10% | 0.52 |
| to (the best of) our knowledge | 0.72 | 0.52 | 1.35 | 22% | 19% | 0.52 |
| superior | 1.47 | 0.85 | 1.70 | 27% | 27% | 0.51 |
| powerful | 0.79 | 0.52 | 1.48 | 21% | 19% | 0.51 |
| greatly | 0.57 | 0.87 | 0.67 | 19% | 22% | 0.49 |
| certainly | 0.00 | 0.03 | 0.65 | 0% | 1% | 0.49 |
| pivotal | 0.08 | 0.11 | 0.79 | 3% | 4% | 0.50 |
| vital | 0.26 | 0.19 | 1.30 | 6% | 7% | 0.50 |

### dynamic verb

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| leverage | 7.06 | 0.22 | 26.5 | 70% | 8% | 0.83 |
| address | 5.17 | 1.50 | 3.37 | 70% | 34% | 0.72 |
| highlight | 3.70 | 1.09 | 3.29 | 64% | 27% | 0.71 |
| motivate | 1.96 | 0.14 | 10.8 | 49% | 7% | 0.71 |
| enable | 5.29 | 2.18 | 2.39 | 76% | 43% | 0.70 |
| inspire | 1.74 | 0.35 | 4.41 | 48% | 12% | 0.67 |
| utilize | 4.79 | 1.75 | 2.70 | 67% | 42% | 0.65 |
| mitigate | 1.59 | 0.35 | 4.04 | 36% | 11% | 0.63 |
| exploit | 1.09 | 0.25 | 3.87 | 30% | 12% | 0.60 |
| showcase | 0.76 | 0.06 | 7.67 | 21% | 3% | 0.59 |
| boost | 0.91 | 0.35 | 2.36 | 27% | 12% | 0.58 |
| tackle | 0.76 | 0.16 | 3.76 | 21% | 5% | 0.58 |
| elevate | 0.19 | 0.76 | 0.29 | 6% | 19% | 0.44 |
| underscore | 0.49 | 0.06 | 5.15 | 14% | 3% | 0.56 |
| overcome | 0.87 | 0.46 | 1.79 | 27% | 16% | 0.56 |
| delve | 0.38 | 0.00 | 8.56 | 11% | 0% | 0.56 |
| push | 0.49 | 0.25 | 1.83 | 16% | 5% | 0.55 |
| harness | 0.34 | 0.11 | 2.45 | 11% | 1% | 0.55 |
| unlock | 0.34 | 0.03 | 5.07 | 10% | 1% | 0.54 |
| navigate | 0.34 | 0.00 | 7.80 | 8% | 0% | 0.54 |
| empower | 0.15 | 0.00 | 4.02 | 6% | 0% | 0.53 |
| foster | 0.15 | 0.03 | 2.61 | 6% | 1% | 0.53 |
| alleviate | 0.60 | 0.35 | 1.61 | 16% | 11% | 0.53 |
| bridge the gap | 0.11 | 0.00 | 3.26 | 5% | 0% | 0.52 |
| pave | 0.19 | 0.06 | 2.28 | 6% | 3% | 0.52 |
| amplify | 0.34 | 0.38 | 0.90 | 14% | 11% | 0.52 |
| streamline | 0.00 | 0.14 | 0.27 | 0% | 3% | 0.49 |
| pave the way | 0.11 | 0.03 | 2.12 | 3% | 1% | 0.51 |
| revolutionize | 0.08 | 0.00 | 2.52 | 2% | 0% | 0.51 |
| bridge | 0.34 | 0.57 | 0.63 | 10% | 8% | 0.51 |
| facilitate | 1.77 | 1.72 | 1.03 | 43% | 45% | 0.50 |
| unleash | 0.08 | 0.03 | 1.64 | 2% | 1% | 0.50 |

### informal / idiom / metaphor

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| simply adv | 1.66 | 0.66 | 2.43 | 44% | 15% | 0.65 |
| get | 1.96 | 1.01 | 1.90 | 44% | 15% | 0.64 |
| vanilla | 0.68 | 0.00 | 14.6 | 16% | 0% | 0.58 |
| very | 2.38 | 3.16 | 0.76 | 48% | 61% | 0.44 |
| big | 0.53 | 0.06 | 5.51 | 14% | 3% | 0.56 |
| bottleneck | 0.68 | 0.03 | 9.48 | 11% | 1% | 0.55 |
| black box | 0.64 | 0.03 | 8.99 | 10% | 1% | 0.54 |
| off the shelf | 0.38 | 0.19 | 1.78 | 10% | 1% | 0.54 |
| recipe | 1.47 | 0.00 | 30.4 | 8% | 0% | 0.54 |
| on the fly | 0.23 | 0.03 | 3.60 | 8% | 1% | 0.53 |
| just adv | 0.98 | 0.85 | 1.15 | 25% | 20% | 0.53 |
| landscape | 0.23 | 0.00 | 5.54 | 6% | 0% | 0.53 |
| thing | 0.15 | 0.30 | 0.57 | 6% | 1% | 0.53 |
| huge | 0.30 | 0.14 | 1.89 | 11% | 7% | 0.52 |
| contraction | 0.00 | 0.11 | 0.31 | 0% | 4% | 0.48 |
| naive | 0.53 | 5.67 | 0.10 | 13% | 10% | 0.52 |
| toy | 0.08 | 0.03 | 1.64 | 3% | 1% | 0.51 |
| knob | 0.15 | 0.03 | 2.61 | 3% | 1% | 0.51 |
| plug and play | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| out of the box | 0.04 | 0.00 | 1.76 | 2% | 0% | 0.51 |
| holy grail | 0.00 | 0.03 | 0.65 | 0% | 1% | 0.49 |
| in the wild | 0.00 | 0.06 | 0.48 | 0% | 1% | 0.49 |
| really | 0.04 | 0.22 | 0.33 | 2% | 3% | 0.49 |
| a lot | 0.23 | 0.16 | 1.29 | 6% | 5% | 0.51 |
| basically | 0.04 | 0.03 | 1.14 | 2% | 1% | 0.50 |
| for free | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |
| under the hood | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |
| sweet spot | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |
| rule of thumb | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |

### punctuation / symbol

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| en dash in numeric range (20–40) | 0.23 | 13.3 | 0.02 | 5% | 80% | 0.11 |
| opening parenthesis | 119 | 244 | 0.49 | 100% | 100% | 0.14 |
| e.g. | 9.21 | 2.32 | 3.91 | 86% | 36% | 0.81 |
| % sign | 11.0 | 37.4 | 0.29 | 56% | 92% | 0.19 |
| colon (not ratio) | 38.2 | 25.3 | 1.51 | 100% | 92% | 0.75 |
| i.e. | 11.5 | 3.38 | 3.36 | 79% | 46% | 0.74 |
| word/word slash (and/or sense) | 2.38 | 8.48 | 0.28 | 51% | 80% | 0.26 |
| et al. in running text | 13.4 | 2.51 | 5.27 | 70% | 35% | 0.73 |
| question mark | 3.44 | 0.49 | 6.44 | 49% | 11% | 0.70 |
| ~ before a number (approximately) | 0.19 | 5.62 | 0.04 | 6% | 40% | 0.32 |
| vs. / versus | 0.98 | 3.49 | 0.29 | 32% | 60% | 0.32 |
| number + × / x (3×, 10x) | 1.36 | 6.33 | 0.22 | 19% | 51% | 0.33 |
| and/or | 0.23 | 0.98 | 0.27 | 10% | 32% | 0.39 |
| ± sign | 0.30 | 3.85 | 0.09 | 3% | 24% | 0.39 |
| quoted short term (scare quotes) | 11.4 | 9.41 | 1.21 | 84% | 70% | 0.60 |
| & | 1.40 | 0.35 | 3.57 | 29% | 12% | 0.59 |
| semicolon | 12.0 | 26.1 | 0.46 | 89% | 81% | 0.42 |
| em dash — | 3.96 | 2.70 | 1.46 | 35% | 23% | 0.56 |
| etc. | 0.76 | 0.25 | 2.72 | 22% | 12% | 0.56 |
| ≈ | 0.04 | 1.06 | 0.08 | 2% | 11% | 0.45 |
| per cent / percent | 0.08 | 0.35 | 0.31 | 3% | 12% | 0.46 |
| cf. | 0.94 | 0.08 | 7.53 | 8% | 3% | 0.53 |
| ellipsis | 0.19 | 0.85 | 0.27 | 5% | 8% | 0.48 |
| w.r.t. | 0.64 | 0.00 | 13.8 | 3% | 0% | 0.52 |
| spaced en dash ' – ' (parenthetical) | 1.44 | 0.63 | 2.19 | 19% | 19% | 0.51 |
| arrows → ← ↑ ↓ ⇒ | 0.79 | 0.22 | 3.15 | 6% | 5% | 0.51 |
| exclamation mark | 0.11 | 0.03 | 2.12 | 2% | 1% | 0.50 |
| double hyphen -- | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |
| ✓ | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |

### typography

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| inline maths | 341 | 15.0 | 22.7 | 100% | 23% | 0.98 |
| paragraphs that begin with a bold lead-in phrase (per 100 paragraphs) | 16.3 | 0.08 | 129 | 71% | 3% | 0.85 |
| bold spans in running prose | 31.9 | 15.7 | 2.03 | 90% | 27% | 0.82 |
| footnotes | 4.19 | 3.46 | 1.21 | 62% | 10% | 0.75 |
| run-in paragraph headings (\paragraph{...}) per 10k words | 10.9 | 0.00 | 218 | 48% | 0% | 0.74 |
| italic/emph spans in running prose (JATS italic includes gene/species names) | 46.7 | 105 | 0.44 | 98% | 95% | 0.41 |

### citation

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| citation clusters per 10k words ([CIT] markers after merging adjacent references, plus textual 'et al.' citations) | 129 | 86.8 | 1.48 | 100% | 95% | 0.77 |
| citation elements per 10k words (C: one \cite command; J: one xref, so J is inflated for ranges) | 132 | 125 | 1.06 | 100% | 95% | 0.59 |
| share of paragraphs with >=1 citation (per 100 paragraphs) | 44.0 | 44.0 | 1.00 | 100% | 95% | 0.47 |

### sentence opener

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| sentence-initial This/These directly followed by a verb (no noun), per 1,000 sentences | 16.0 | 17.2 | 0.93 | 94% | 81% | 0.53 |
| sentence-initial 'But' per 1,000 sentences | 0.88 | 0.78 | 1.12 | 13% | 8% | 0.52 |
| sentence-initial 'Yet' per 1,000 sentences | 0.48 | 0.50 | 0.97 | 10% | 5% | 0.52 |
| sentence-initial 'Or' per 1,000 sentences | 0.00 | 0.07 | 0.41 | 0% | 1% | 0.49 |
| sentence-initial 'And' per 1,000 sentences | 0.56 | 0.35 | 1.50 | 6% | 5% | 0.51 |
| sentence-initial 'Also' per 1,000 sentences | 2.08 | 2.06 | 1.01 | 22% | 23% | 0.50 |
| sentence-initial 'Still' per 1,000 sentences | 0.16 | 0.28 | 0.63 | 3% | 4% | 0.50 |
| sentence-initial 'So' per 1,000 sentences | 0.32 | 0.92 | 0.38 | 6% | 5% | 0.50 |
| sentence-initial This/These (any), per 1,000 sentences | 56.4 | 56.4 | 1.00 | 100% | 100% | 0.50 |
| sentence-initial 'Plus' per 1,000 sentences | 0.00 | 0.00 | 1.00 | 0% | 0% | 0.50 |

## 5. Headings

Headings analysed (run-in paragraph headings excluded): C 867 (13.76 per paper), J 1141 (15.42 per paper). Run-in headings per paper: C 4.57, J 0.0. Mean heading length: C 2.87 words, J 4.36 words.

| heading class | C (all levels) | J (all levels) | C (top level) | J (top level) | papers with ≥ 1, C | papers with ≥ 1, J |
|---|---:|---:|---:|---:|---:|---:|
| conventional | 41% | 30% | 75% | 91% | – | – |
| descriptive noun phrase | 32% | 42% | 14% | 5% | 98% | 86% |
| short label | 16% | 18% | 7% | 3% | – | – |
| declarative sentence | 1% | 5% | 0% | 0% | 8% | 24% |
| question | 1% | 0% | 0% | 0% | 10% | 1% |
| colon/two-part | 4% | 3% | 2% | 0% | 33% | 18% |
| catchy/rhetorical | 0% | 0% | 0% | 0% | 5% | 0% |
| imperative/gerund | 3% | 2% | 1% | 1% | 22% | 23% |

Capitalisation of headings with ≥ 3 words: C Title Case 69%, sentence case 22%; J Title Case 17%, sentence case 69%. Headings containing a coined CamelCase/acronym name (non-conventional headings): C 13%, J 22% (J figure is mostly chemical formulae and technique acronyms such as XRD).

Examples by class:

- conventional, C: “Discussion and Conclusion  [arXiv:2305.10855]”; “Related Work  [arXiv:2504.11393]”; “Introduction  [arXiv:2211.15823]”; “Experiments  [arXiv:2401.08328]”
- conventional, J: “Introduction  [PMC9806034]”; “Results  [PMC6883070]”; “Introduction  [PMC8654029]”; “Results  [PMC7793280]”
- descriptive noun phrase, C: “Zero-shot evaluation on QA tasks  [arXiv:2310.07713]”; “Random Walk on Latent Reasoning Graph  [arXiv:2402.03268]”; “Scaling laws for benchmark data  [arXiv:2412.06540]”; “Overall Gains from Adaptive Elicitation  [arXiv:2504.04204]”
- descriptive noun phrase, J: “Early postnatal intracerebroventricular transplantations  [PMC7584603]”; “Task and stimulus material  [PMC8478201]”; “Design, Engineering, and in Vitro Characterization of the UGAcS  [PMC8554846]”; “Key resources table  [PMC9681661]”
- short label, C: “Pixel-level Classifier  [arXiv:2405.06525]”; “RGBA generation  [arXiv:2411.10913]”; “Computational complexity  [arXiv:2506.20024]”; “End-to-End Fine-tuning  [arXiv:2505.24088]”
- short label, J: “Community members  [PMC7759951]”; “Population Attrition  [PMC6902753]”; “Sex genotyping  [PMC9681661]”; “Antibacterial activity  [PMC9803788]”
- declarative sentence, C: “RepOptimizers are Model-Specific but Dataset-Agnostic  [arXiv:2205.15242]”; “KL Reduction on Hashed N-grams Predicts Downstream Performance  [arXiv:2302.03169]”; “ReDi is efficient in precompute and inference  [arXiv:2302.02285]”; “Use of Random Solution Traces Does Not Degrade Performance  [arXiv:2501.13545]”
- declarative sentence, J: “MHC Class IIhi DC Migration from the Skin to the dLN Is Required for iMO and NK Cell Accumulation in the dLN and Resistance to Lethal Viral Disease  [PMC6927544]”; “Cytosolically Delivered Anti-PTP1B Can Inhibit Endogenous PTP1B Activity  [PMC7760483]”; “Modeling the relationships between CD4+CD31+ and CD4+CD31− naive T cells suggests CD31− T cells are terminally expanded  [PMC6818757]”; “Tuning curl properties could facilitate rigorous testing of their importance for kinetochore motility  [PMC9799970]”
- question, C: “Why do we need optimistic sampling?  [arXiv:2512.00930]”; “Synergy between creation & comprehension?  [arXiv:2309.11499]”; “What is learned by DreamLLM?  [arXiv:2309.11499]”; “Is the answer more accurate if the model sees the image more? Not really.  [arXiv:2503.01773]”
- question, J: “What makes a good system-level metric?  [PMC9403369]”; “How do the proposed metrics measure up?  [PMC9403369]”
- colon/two-part, C: “Low Level: Adaptive to Unknown Niceness of Online Environments  [arXiv:2307.08360]”; “Preliminary: ICEBERG MS/MS Simulator  [arXiv:2502.17874]”; “Optimal Specific Representations: Ensuring Coverage and Disentanglement  [arXiv:2410.23996]”; “Minority guidance: tackling the preference  [arXiv:2301.12334]”
- colon/two-part, J: “Delay 2: delayed arrival at health facility  [PMC7759951]”; “Scenario 2: performance of QXR as a risk predictor of an osteoporosis diagnosis from DEXA  [PMC8713012]”; “Distributional inequality metrics: Definitions  [PMC9403369]”; “MSCAs: Fabrication and Mechanical and Electrochemical Properties  [PMC6662096]”
- catchy/rhetorical, C: “Beyond the Imitation Game Benchmark (BIG-bench)  [arXiv:2210.02414]”; “Sudoku Puzzle  [arXiv:2402.06918]”; “A General Recipe for OMD  [arXiv:2507.11847]”
- imperative/gerund, C: “Benchmarking GovSim  [arXiv:2404.16698]”; “Extending ReDi for Zero-Shot Domain Adaptation  [arXiv:2302.02285]”; “Selecting Data for Training General-Domain LMs  [arXiv:2302.03169]”; “Self-Refining Diffusion Samplers  [arXiv:2412.08292]”
- imperative/gerund, J: “Rewriting of holograms  [PMC9701213]”; “Quantifying specificity  [PMC7710036]”; “Moving from measuring model-level fairness to system-level outcomes  [PMC9403369]”; “Measuring outward curling of protofilaments from bovine brain microtubules  [PMC9799970]”

Declarative-sentence subheadings by journal group (share of papers with ≥ 1; share of headings):

| group | n papers | papers with declarative heading | share of headings |
|---|---:|---:|---:|
| family:ACS | 7 | 14% | 4% |
| family:BMJ | 4 | 25% | 2% |
| family:Elsevier | 14 | 29% | 4% |
| family:JAMA | 2 | 0% | 0% |
| family:Nature | 22 | 18% | 4% |
| family:PLOS | 8 | 50% | 7% |
| family:RSC | 8 | 0% | 0% |
| family:Wiley | 5 | 0% | 0% |
| family:eLife | 4 | 100% | 13% |
| field:biomedical | 12 | 25% | 2% |
| field:chemistry | 14 | 7% | 2% |
| field:cs-ai | 8 | 12% | 1% |
| field:energy | 14 | 0% | 0% |
| field:life | 14 | 93% | 11% |
| field:materials | 12 | 0% | 0% |

Most frequent top-level headings — C: introduction (100%); experiments (65%); conclusion (62%); related work (60%); method (16%); discussion (10%); background (10%); results (10%); related works (10%); preliminaries (10%); methodology (8%); conclusions (8%). J: introduction (96%); results (61%); discussion (61%); methods (36%); results and discussion (26%); conclusions (26%); materials and methods (20%); conclusion (15%); experimental section (5%); experimental (5%); star★methods (4%); results and discussions (4%).

**Rules:** (1) Top-level headings are fixed IMRaD labels (91% of J top-level headings are conventional, vs 75% in C, where the rest are method names and catchy titles). (2) Subheadings are descriptive noun phrases in sentence case (*Synthesis and characterization of Cu2(CuTCPP) nanosheets*); in life-science journals (eLife, Cell Reports, PLOS Biology, Nature Communications biology) Results subheadings are often full declarative findings (*Magnesium directly inhibits the breakage of protofilament curls*) — 93% of life-science papers had at least one. (3) No question headings, no title-case, no method brand names, no colon titles (*Part 1: …*, *Proposed Method: X*), no run-in bold paragraph headings.

## 6. Cohesion and repetition

| measure | C | J | AUC |
|---|---:|---:|---:|
| content-word Jaccard overlap of adjacent paragraphs (same section), mean | 0.0875 | 0.1032 | 0.357 |
| paragraphs opening with a transition word or demonstrative | 18% | 13% | – |
| repeated 4-gram tokens per 10k words (non-Methods prose, no digits), median paper | 235.3 | 284.7 | 0.43 |

Journal paragraphs share slightly more vocabulary with their neighbours (lexical chaining), whereas conference paragraphs more often announce the link with a transition word. Within-paper repetition of 4-grams does not differ reliably. Most widely shared formulaic 4-grams — C: in this section we (59%); in this paper we (48%); on the other hand (43%); in this work we (41%); can be found in (38%); large language models llms (32%); a wide range of (32%); as shown in figure (32%); as shown in table (29%); the effectiveness of our (29%); in the context of (27%); the goal is to (25%). J: as well as the (32%); on the other hand (30%); in the presence of (28%); has been shown to (26%); one of the most (23%); as a function of (23%); in addition to the (23%); in the case of (23%); the performance of the (22%); the surface of the (20%); can be found in (20%); as shown in figure (20%).

**Rule:** Link paragraphs by carrying a key noun phrase from the end of one paragraph into the topic sentence of the next, rather than by a transition word alone.

## 7. Differences between journal fields and families

| feature | C:all (n=63) | J:all (n=74) | chemistry (n=14) | materials (n=12) | energy (n=14) | life (n=14) | biomedical (n=12) | cs-ai (n=8) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| we/our/us per 10k | 244 | 74.0 | 72.1 | 37.7 | 38.3 | 86.4 | 94.7 | 106 |
| sentences with we per 1,000 | 346 | 134 | 105 | 77.3 | 74.3 | 168 | 152 | 192 |
| passive sentences per 1,000 | 208 | 491 | 478 | 516 | 520 | 535 | 419 | 432 |
| was/were per 10k | 6.90 | 157 | 156 | 126 | 150 | 218 | 170 | 48.3 |
| we + present verb per 10k | 162 | 19.6 | 11.7 | 15.6 | 12.7 | 13.3 | 17.4 | 57.1 |
| mean sentence length | 21.2 | 26.1 | 25.8 | 27.4 | 26.6 | 26.4 | 24.8 | 25.2 |
| may per 10k | 9.06 | 9.82 | 8.68 | 4.10 | 3.93 | 11.2 | 17.8 | 12.7 |
| suggest per 10k | 4.15 | 8.65 | 4.25 | 3.28 | 5.54 | 16.6 | 7.45 | 6.02 |
| em dash per 10k | 3.96 | 2.70 | 0.71 | 2.87 | 1.43 | 1.38 | 6.21 | 5.81 |
| colon per 10k | 38.2 | 25.3 | 30.1 | 11.7 | 13.4 | 38.6 | 17.6 | 25.3 |
| i.e. per 10k | 11.5 | 3.38 | 4.43 | 2.46 | 3.40 | 1.65 | 4.96 | 5.39 |
| bold spans per 10k | 31.9 | 15.7 | 59.0 | 23.8 | 5.72 | 0.09 | 0.00 | 19.1 |
| novel per 10k | 4.72 | 1.25 | 1.42 | 3.07 | 0.89 | 0.74 | 0.83 | 1.24 |
| our method/approach per 10k | 18.0 | 0.95 | 0.53 | 0.61 | 0.89 | 0.64 | 0.00 | 3.53 |
| idiomatic phrasal verbs per 10k | 5.93 | 2.81 | 3.90 | 2.46 | 2.68 | 1.10 | 3.72 | 4.98 |
| bare This/These + verb per 1,000 sent. | 16.0 | 17.2 | 21.5 | 14.6 | 8.57 | 14.3 | 19.5 | 28.1 |

| feature | Nature (n=22) | Elsevier (n=14) | ACS (n=7) | RSC (n=8) | Wiley (n=5) | PLOS (n=8) | eLife (n=4) | BMJ (n=4) | JAMA (n=2) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| we/our/us per 10k | 63.9 | 69.5 | 97.2 | 44.1 | 26.7 | 113 | 76.2 | 62.5 | 171 |
| passive sentences per 1,000 | 554 | 441 | 490 | 454 | 531 | 459 | 544 | 389 | 308 |
| was/were per 10k | 180 | 138 | 168 | 147 | 78.1 | 119 | 225 | 176 | 150 |
| mean sentence length | 25.5 | 25.1 | 25.6 | 25.9 | 34.2 | 27.3 | 26.8 | 23.1 | 25.9 |
| colon per 10k | 19.9 | 27.2 | 7.74 | 49.8 | 6.43 | 33.9 | 41.2 | 15.2 | 10.4 |
| bold spans per 10k | 5.97 | 3.05 | 87.5 | 24.6 | 53.9 | 8.43 | 0.00 | 0.00 | 0.00 |
| may per 10k | 6.42 | 8.29 | 11.8 | 4.71 | 0.99 | 19.7 | 7.53 | 20.0 | 31.2 |

Observations (small groups, treat as indicative): materials and energy papers use *we* least (≈ 38 per 10k, half the journal mean) and life-science and CS/AI journal papers most (86–106); Wiley (Advanced Science) is the most impersonal (27 per 10k) with the longest sentences (34 words). Life sciences have the most past tense, the most *suggest* and are the only field where declarative-finding subheadings are the norm. Biomedical/clinical papers (BMJ Open, JAMA Netw Open, PLOS Medicine) hedge most (*may* 18 per 10k). CS/AI papers published in journals (Patterns, PLOS Comput Biol, Sci Rep, Nat Commun) sit between the two registers: three times more *we* + present verbs than other journal fields and fewer past-tense copulas, but still no Appendix/Section references, no contribution bullets and IMRaD structure. Chemistry bold counts reflect bold compound numbers, not emphasis. Conference venues do not differ from one another on any of these measures.

## 8. Features that do NOT differ much (avoid over-correction)

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| em dash (eLife figure-supplement labels excluded) | 3.96 | 2.70 | 1.46 | 35% | 23% | 0.56 |
| not X but Y (excluding 'not only ... but also') | 0.57 | 0.41 | 1.34 | 19% | 15% | 0.53 |
| not only ... (but also) | 1.62 | 1.42 | 1.14 | 43% | 39% | 0.52 |
| ', not Y' corrective apposition | 0.23 | 0.30 | 0.79 | 10% | 14% | 0.48 |
| whether ... or | 0.72 | 0.93 | 0.79 | 24% | 31% | 0.47 |
| not just / not merely / not simply | 0.19 | 0.19 | 0.99 | 6% | 7% | 0.50 |
| may | 9.06 | 9.82 | 0.92 | 78% | 74% | 0.51 |
| possible / possibly | 4.27 | 4.09 | 1.04 | 73% | 72% | 0.51 |
| seem(s/ed) | 0.72 | 0.79 | 0.91 | 21% | 24% | 0.48 |
| significant(ly), all uses | 11.1 | 11.7 | 0.94 | 90% | 89% | 0.54 |
| significant(ly) with no statistical test in the same sentence (non-technical intensifier) | 10.8 | 8.81 | 1.22 | 90% | 88% | 0.59 |
| however | 12.3 | 10.6 | 1.16 | 100% | 93% | 0.56 |
| thus | 6.98 | 6.49 | 1.07 | 81% | 74% | 0.53 |
| moreover | 2.79 | 3.22 | 0.87 | 48% | 57% | 0.45 |
| sentence-initial This/These (any), per 1,000 sentences | 56.4 | 56.4 | 1.00 | 100% | 100% | 0.50 |
| sentence-initial This/These directly followed by a verb (no noun), per 1,000 sentences | 16.0 | 17.2 | 0.93 | 94% | 81% | 0.53 |
| Here(,) we | 1.55 | 1.15 | 1.34 | 36% | 35% | 0.53 |
| to summarize | 1.09 | 0.95 | 1.14 | 38% | 42% | 0.50 |
| share of paragraphs with >=1 citation (per 100 paragraphs) | 44.0 | 44.0 | 1.00 | 100% | 95% | 0.47 |
| quoted short term (scare quotes) | 11.4 | 9.41 | 1.21 | 84% | 70% | 0.60 |
| to (the best of) our knowledge | 0.72 | 0.52 | 1.35 | 22% | 19% | 0.52 |
| perform | 9.17 | 11.0 | 0.83 | 89% | 84% | 0.48 |
| obtain | 8.27 | 8.76 | 0.94 | 73% | 86% | 0.41 |
| take into account (cf. consider) | 0.30 | 0.38 | 0.81 | 11% | 11% | 0.50 |
| facilitate | 1.77 | 1.72 | 1.03 | 43% | 45% | 0.50 |
| sentence-initial 'And' per 1,000 sentences | 0.56 | 0.35 | 1.50 | 6% | 5% | 0.51 |
| sentence-initial 'But' per 1,000 sentences | 0.88 | 0.78 | 1.12 | 13% | 8% | 0.52 |
| sentence-initial 'So' per 1,000 sentences | 0.32 | 0.92 | 0.38 | 6% | 5% | 0.50 |
| sentence-initial 'Also' per 1,000 sentences | 2.08 | 2.06 | 1.01 | 22% | 23% | 0.50 |
| contraction | 0.00 | 0.11 | 0.31 | 0% | 4% | 0.48 |
| a lot | 0.23 | 0.16 | 1.29 | 6% | 5% | 0.51 |
| get | 1.96 | 1.01 | 1.90 | 44% | 15% | 0.64 |
| I/my/me per 10k words | 0.04 | 0.63 | 0.13 | 2% | 3% | 0.49 |

- **Em dashes, “not X but Y”, “not only … but also”, “X, not Y”, “whether … or”** are rare in both human corpora (< 5 per 10k words, AUC ≈ 0.5). Their over-use is an LLM habit rather than a property of the ML conference register, so a rule should cap their frequency (e.g. ≤ 1 per 1,000 words) rather than ban them.
- **Hedging with *may* / *possibly*** and the overall rate of **significant(ly)** are the same; what differs is that journals attach *significant* to statistics and prefer *suggest*, *could*, *consistent with*.
- **Sentence-initial This/These, including bare *This* + verb**, are equally common (~56 and ~16 per 1,000 sentences); a blanket ban on bare demonstratives would be an over-correction (a noun after *This* is still good style).
- **Sentence-initial And/But/So** are rare in both (< 1 per 1,000 sentences).
- **Contractions and informal words** (*a lot*, *huge*, *thing*, *basically*) are essentially absent from both; *get* is twice as frequent in C but still rare (2 per 10k words).
- **Priority claims** (*first*, *to the best of our knowledge*) occur in both (C 17%, J 11% of introductions); journal policies (ACS, Cell) restrict them, but they are not a corpus marker.
- **Funnel opening:** both registers begin the introduction with general context (*we/our* in the first paragraph in ~13% of papers in both).
- **Citation presence:** the share of paragraphs with a citation is identical (44%).
- **Within-paper 4-gram repetition** does not differ reliably.

## 9. LLM-associated vocabulary in C

| feature | rate C | rate J | C/J | docfreq C | docfreq J | AUC |
|---|---:|---:|---:|---:|---:|---:|
| delve | 0.38 | 0.00 | 8.56 | 11% | 0% | 0.56 |
| showcase | 0.76 | 0.06 | 7.67 | 21% | 3% | 0.59 |
| underscore | 0.49 | 0.06 | 5.15 | 14% | 3% | 0.56 |
| navigate | 0.34 | 0.00 | 7.80 | 8% | 0% | 0.54 |
| unlock | 0.34 | 0.03 | 5.07 | 10% | 1% | 0.54 |
| harness | 0.34 | 0.11 | 2.45 | 11% | 1% | 0.55 |
| landscape | 0.23 | 0.00 | 5.54 | 6% | 0% | 0.53 |
| seamless | 0.26 | 0.08 | 2.38 | 6% | 1% | 0.53 |
| foster | 0.15 | 0.03 | 2.61 | 6% | 1% | 0.53 |
| pivotal | 0.08 | 0.11 | 0.79 | 3% | 4% | 0.50 |

Apart from *pivotal*, these words are almost confined to C (2023–2025), and each occurs in ≤ 21% of C papers. They may partly reflect LLM-assisted editing rather than the ML register itself; they are rare enough in human journal prose (≤ 0.11 per 10k words) that an explicit block list costs nothing.

