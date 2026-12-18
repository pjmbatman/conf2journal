# Corpus study: conference vs journal register

An empirical, reproducible comparison of the writing of machine-learning conference papers (**C**) and of
traditional science journal articles (**J**). The findings are in [report.md](report.md); every number is in
[results.json](results.json). The study informs the rules in conf2journal; it does not ship with the tool.

## Reproduce

```bash
export C2J_CORPUS_DIR=/path/outside/the/repo/corpus   # raw text never goes into the repo
python3 -I research/corpus_study/fetch_conf.py 7      # 7 papers per venue x year (arXiv API + arxiv.org/html)
python3 -I research/corpus_study/fetch_journal.py     # Europe PMC search + NCBI efetch JATS XML
python3 -I research/corpus_study/analyze.py           # -> results.json
python3 -I research/corpus_study/make_report.py       # -> report.md
# validation of the conf2journal checker on the same corpus (needs the package installed)
python3 -I research/corpus_study/validate_linter.py > research/corpus_study/linter_validation.md
```

Stdlib Python only (3.10+; tested with 3.13). Downloads are cached in `$C2J_CORPUS_DIR/raw_*`; re-running the
fetchers with a warm cache reproduces the same sample (fixed random seeds). The default corpus directory is a
session scratch path; set `C2J_CORPUS_DIR` when reproducing.

## Corpora

| | C (conference) | J (journal) |
|---|---:|---:|
| documents | 63 | 74 |
| words of main-body prose | 264,896 | 366,581 |
| sentences | 12,529 | 14,080 |
| publication years | 2023–2025 | 2019–2022 |

**C — NeurIPS, ICML, ICLR main track, 2023–2025.** For each venue × year the arXiv API was queried for
`co:"<venue> <year>"` in cs.LG, cs.CL, cs.CV or stat.ML (up to 200 hits by relevance). Papers whose author comment
mentions a workshop, “@”, findings, Datasets & Benchmarks, tiny/short/position papers or “submitted/under review”
were excluded. Seven papers per cell were drawn with a fixed seed (9 cells → 63 papers); all 63 had an
arxiv.org/html (LaTeXML) rendering. Primary categories: cs.LG 28, cs.CV 13, cs.CL 15, stat.ML 4, cs.RO 1, cs.SD 1, cs.DS 1.

**J — open-access research articles, 2019–2022**, stratified by field (journal, optional topic query, n):
chemistry 14 (Chem Sci 4, ACS Cent Sci 4, RSC Adv 3, ACS Omega 3); materials 12 (Nat Commun 4, Adv Sci 3,
Sci Rep 2, Heliyon 3); energy — batteries, photovoltaics, electrocatalysis 14 (Nat Commun 7, Adv Sci 2, iScience 2,
Heliyon 2, Chem Sci 1); life sciences 14 (eLife 4, Cell Rep 4, PLoS Biol 3, Nat Commun 3); biomedical/clinical 12
(BMJ Open 4, PLoS Med 3, Sci Rep 3, JAMA Netw Open 2); CS/AI published in journals 8 (Patterns 3, PLoS Comput Biol 2,
Sci Rep 2, Nat Commun 1). Candidates came from the Europe PMC REST search (`OPEN_ACCESS:y AND HAS_FT:y`, one query per
journal × year, `pubType` research-article, titles with review/correction/protocol/editorial excluded), were shuffled
with a fixed seed and drawn round-robin across years. Publisher families: Nature 22, RSC 8, Wiley 5, ACS 7, Elsevier 14, PLOS 8, JAMA 2, eLife 4, BMJ 4. Years: 2019 25, 2020 24, 2021 17, 2022 8.

### Sources and blocked endpoints

- arXiv API (`export.arxiv.org/api/query`) and `arxiv.org/html/<id>`: worked; the ar5iv fallback was never needed.
- Europe PMC search (`www.ebi.ac.uk/europepmc/webservices/rest/search`): worked.
- Europe PMC full text (`/rest/{PMCID}/fullTextXML`): **returned HTTP 500 for every article during the study**, so
  the JATS XML was fetched from NCBI E-utilities (`eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc`)
  instead. Same PMC record, same JATS content.

## Text extraction

- **Kept:** section and subsection headings (with level), paragraphs, list items (flagged), inline bold/italic
  counts, footnote counts. Run-in `\paragraph{}` headings in LaTeXML are kept as level-4 headings flagged `runin`.
- **Replaced:** citations → `[CIT]` (natbib `\citet`/textual author–year citations keep their text, so
  “Smith et al. (2020)” stays); inline maths → `[MATH]` (except single symbols such as ×, ~, →, which are kept);
  display equations → `[EQ]`. Adjacent numeric citations in JATS are merged (`[1–3]` → one `[CIT]`).
- **Removed:** abstract (stored separately, not analysed), figures, tables, captions, references, appendices
  (LaTeXML `ltx_appendix`, and for C everything after an Acknowledgements/Appendix/Checklist top-level heading),
  JATS `<back>`, and administrative sections in both corpora (acknowledgements, funding, author contributions,
  competing interests, data/code availability, ethics/reproducibility/impact statements, supplementary material,
  NeurIPS checklist). Paragraphs with fewer than three alphabetic words are dropped.
- Sentences are split with an abbreviation-protecting regex (e.g., i.e., et al., Fig., Eq., …); fragments that
  start in lower case are re-attached.

## Measures

- Rates are pooled per 10,000 words (or per 1,000 sentences / per 100 paragraphs where stated). Each feature also
  has a document frequency (share of papers with ≥ 1 hit), per-paper medians, and a Mann–Whitney comparison of
  per-paper rates reported as AUC = U/(n₁n₂) (probability that a random C paper exceeds a random J paper) with a
  two-sided normal-approximation p value. AUC is used for ranking because one paper cannot drive it.
- Keyness: Dunning log-likelihood G² for unigrams, bigrams and trigrams (segments split at punctuation and
  placeholders; sentence starts marked `<s>`), kept if G² ≥ 15.13 (p < 10⁻⁴), frequency ≥ 10 and docfreq ≥ 15% in
  the over-using corpus. A *lexical* variant drops n-grams with digits, single letters and unit symbols.
- Hypothesis features are regular expressions in `lexicon.py` (phrasal verbs are inflected automatically and allow
  a pronoun object). Passive voice = *be* + up to two adverbs + past participle (regular -ed or an irregular list).
  Tense = the verb directly after *we* (optionally after also/then/first/…), and *was/were* vs *is/are*.
- Headings are classified by rules (conventional IMRaD/ML label, descriptive noun phrase, short label, declarative
  sentence, question, colon/two-part, catchy/rhetorical, gerund/imperative) and by capitalisation style.
- Introductions = the first top-level section titled Introduction/Background (or the untitled opening).

## Caveats

- **Sample size.** 63 + 74 papers; field and family subgroups have 2–22 papers, so per-group numbers are indicative.
- **Period and LLM contamination.** C is 2023–2025 and may include LLM-assisted prose; J was restricted to
  2019–2022 to reduce it. Some C–J differences could partly be period effects.
- **Topic confound.** C is all ML; J spans six fields. Topic words are listed separately in the keyness section and
  were not used for rules, but topic still influences some measures (e.g. inline maths, *naive* T cells, electrode
  *potential*, bold compound numbers in chemistry, × in washing protocols).
- **Genre within J.** Nature-family articles put Methods at the end, Chem Sci/ACS articles often put experimental
  details in the SI; J Methods prose (past tense, passive) therefore weighs on J averages. This reflects the genre.
- **Heuristics.** Passive, tense, bare-demonstrative and heading classifications are regex heuristics; spot checks
  of the examples in `results.json` look right in most cases but there are false positives (e.g. *naive*,
  *the first* as an ordinal, colons inside chemical names were excluded but some remain).
- **Citation counts are not comparable** across corpora (LaTeXML wraps several references in one cite element;
  some Wiley JATS files carry plain superscript numbers without xref markup). Use the share of paragraphs with a
  citation instead.
- **Not measured:** abstracts, figure captions, titles, and anything requiring syntactic parsing.

## Files

| file | purpose |
|---|---|
| `common.py` | HTTP fetch with cache, minimal DOM builder (HTML and JATS), document format, admin-section filter |
| `fetch_conf.py` | arXiv query, sampling and LaTeXML extraction (C) |
| `fetch_journal.py` | Europe PMC search, NCBI efetch and JATS extraction (J) |
| `lexicon.py` | hand-built pattern lists (phrasal verbs, templates, hedges, boosters, symbols, …) |
| `analyze.py` | all measurements → `results.json` |
| `make_report.py` | curated interpretation and tables → `report.md` |
| `results.json` | numbers, examples (≤ 30 words each), keyness lists, headings, document metadata |
| `report.md` | ranked findings with rules |

## Document list

| id | venue / journal | field | year | words | title |
|---|---|---|---:|---:|---|
| arXiv:2205.15242 | ICLR 2023 | cs.LG | 2023 | 4238 | Re-parameterizing Your Optimizers rather than Architectures |
| arXiv:2209.15264 | ICLR 2023 | cs.CV | 2023 | 3312 | Diffusion-based Image Translation using Disentangled Style and Content Represen… |
| arXiv:2210.02414 | ICLR 2023 | cs.CL | 2023 | 4349 | GLM-130B: An Open Bilingual Pre-trained Model |
| arXiv:2211.15823 | ICLR 2023 | cs.LG | 2023 | 3820 | Personalized Reward Learning with Interaction-Grounded Learning (IGL) |
| arXiv:2212.07383 | ICML 2023 | stat.ML | 2023 | 3956 | Sequential Kernelized Independence Testing |
| arXiv:2301.11305 | ICML 2023 | cs.CL | 2023 | 4764 | DetectGPT: Zero-Shot Machine-Generated Text Detection using Probability Curvatu… |
| arXiv:2301.11990 | NeurIPS 2023 | cs.LG | 2023 | 4511 | Alignment with human representations supports robust few-shot learning |
| arXiv:2301.12334 | ICLR 2024 | cs.LG | 2024 | 3909 | Don't Play Favorites: Minority Guidance for Diffusion Models |
| arXiv:2301.12860 | ICLR 2023 | cs.LG | 2023 | 3773 | Massively Scaling Heteroscedastic Classifiers |
| arXiv:2302.00864 | ICML 2023 | cs.LG | 2023 | 4645 | CLIPood: Generalizing CLIP to Out-of-Distributions |
| arXiv:2302.02285 | ICML 2023 | cs.CV | 2023 | 4260 | ReDi: Efficient Learning-Free Diffusion Inference via Trajectory Retrieval |
| arXiv:2302.03169 | NeurIPS 2023 | cs.CL | 2023 | 4311 | Data Selection for Language Models via Importance Resampling |
| arXiv:2302.12188 | ICLR 2023 | cs.CL | 2023 | 3822 | Simple and Scalable Nearest Neighbor Machine Translation |
| arXiv:2303.04185 | ICML 2023 | cs.LG | 2023 | 3625 | Gradient-Free Structured Pruning with Unlabeled Data |
| arXiv:2303.13664 | ICLR 2023 | cs.CV | 2023 | 4510 | Temperature Schedules for Self-Supervised Contrastive Methods on Long-Tail Data |
| arXiv:2305.01481 | ICML 2023 | cs.LG | 2023 | 3790 | Great Models Think Alike: Improving Model Reliability via Inter-Model Latent Ag… |
| arXiv:2305.10855 | NeurIPS 2023 | cs.CV | 2023 | 3876 | TextDiffuser: Diffusion Models as Text Painters |
| arXiv:2305.16934 | NeurIPS 2023 | cs.CV | 2023 | 3034 | On Evaluating Adversarial Robustness of Large Vision-Language Models |
| arXiv:2305.17235 | ICML 2023 | cs.CV | 2023 | 3511 | COMCAT: Towards Efficient Compression and Customization of Attention-Based Visi… |
| arXiv:2305.18436 | ICLR 2024 | stat.ML | 2024 | 4109 | Statistically Optimal K-means Clustering via Nonnegative Low-rank Semidefinite … |
| arXiv:2306.00392 | NeurIPS 2023 | cs.LG | 2023 | 3972 | Coneheads: Hierarchy Aware Attention |
| arXiv:2307.08360 | NeurIPS 2023 | cs.LG | 2023 | 4618 | Universal Online Learning with Gradient Variations: A Multi-layer Online Ensemb… |
| arXiv:2309.11499 | ICLR 2024 | cs.CV | 2024 | 3362 | DreamLLM: Synergistic Multimodal Comprehension and Creation |
| arXiv:2309.16020 | NeurIPS 2023 | cs.CV | 2023 | 5064 | GeoCLIP: Clip-Inspired Alignment between Locations and Images for Effective Wor… |
| arXiv:2310.07713 | ICML 2024 | cs.CL | 2024 | 4057 | InstructRetro: Instruction Tuning post Retrieval-Augmented Pretraining |
| arXiv:2310.11451 | ICLR 2024 | cs.CL | 2024 | 3526 | Seeking Neural Nuggets: Knowledge Transfer in Large Language Models from a Para… |
| arXiv:2311.01455 | ICML 2024 | cs.RO | 2024 | 4782 | RoboGen: Towards Unleashing Infinite Data for Automated Robot Learning via Gene… |
| arXiv:2311.11745 | ICML 2024 | cs.SD | 2024 | 4752 | ELF: Encoding Speaker-Specific Latent Speech Feature for Speech Synthesis |
| arXiv:2401.08328 | ICLR 2024 | cs.CV | 2024 | 3681 | Un-Mixing Test-Time Normalization Statistics: Combatting Label Temporal Correla… |
| arXiv:2401.16410 | ICLR 2024 | stat.ML | 2024 | 4011 | ReTaSA: A Nonparametric Functional Estimation Approach for Addressing Continuou… |
| arXiv:2402.03268 | ICML 2024 | cs.LG | 2024 | 4576 | Understanding Reasoning Ability of Language Models From the Perspective of Reas… |
| arXiv:2402.04625 | ICLR 2024 | cs.CV | 2024 | 3353 | Noise Map Guidance: Inversion with Spatial Context for Real Image Editing |
| arXiv:2402.06918 | ICML 2024 | cs.LG | 2024 | 5237 | Generating Chain-of-Thoughts with a Pairwise-Comparison Approach to Searching f… |
| arXiv:2404.16698 | NeurIPS 2024 | cs.CL | 2024 | 4542 | Cooperate or Collapse: Emergence of Sustainable Cooperation in a Society of LLM… |
| arXiv:2404.18400 | ICLR 2025 | cs.LG | 2025 | 4243 | LLM-SR: Scientific Equation Discovery via Programming with Large Language Models |
| arXiv:2405.06525 | NeurIPS 2024 | cs.CV | 2024 | 4362 | SSA-Seg: Semantic and Spatial Adaptive Pixel-level Classifier for Semantic Segm… |
| arXiv:2406.00048 | NeurIPS 2024 | cs.CL | 2024 | 4437 | Towards a theory of how the structure of language is acquired by deep neural ne… |
| arXiv:2406.00328 | ICML 2024 | cs.DS | 2024 | 4760 | Optimal bounds for $\ell_p$ sensitivity sampling via $\ell_2$ augmentation |
| arXiv:2406.07475 | ICLR 2025 | cs.LG | 2025 | 4426 | Partially Observed Trajectory Inference using Optimal Transport and a Dynamics … |
| arXiv:2407.04949 | ICML 2024 | cs.LG | 2024 | 3712 | Beyond the Federation: Topology-aware Federated Learning for Generalization to … |
| arXiv:2408.15545 | ICLR 2025 | cs.LG | 2025 | 3874 | SciLitLLM: How to Adapt LLMs for Scientific Literature Understanding |
| arXiv:2409.05816 | ICLR 2025 | cs.CL | 2025 | 4460 | Improving Pretraining Data Using Perplexity Correlations |
| arXiv:2410.03813 | NeurIPS 2024 | cs.LG | 2024 | 4212 | SOI: Scaling Down Computational Complexity by Estimating Partial States of the … |
| arXiv:2410.20290 | NeurIPS 2024 | cs.CL | 2024 | 4212 | Fast Best-of-N Decoding via Speculative Rejection |
| arXiv:2410.23996 | ICLR 2025 | cs.LG | 2025 | 4069 | An Information Criterion for Controlled Disentanglement of Multimodal Data |
| arXiv:2411.06390 | ICLR 2025 | cs.CV | 2025 | 4175 | SplatFormer: Point Transformer for Robust 3D Gaussian Splatting |
| arXiv:2411.10913 | NeurIPS 2024 | cs.CV | 2024 | 4405 | Generating Compositional Scenes via Text-to-image RGBA Instance Generation |
| arXiv:2412.06540 | NeurIPS 2025 | cs.LG | 2025 | 5022 | Sloth: scaling laws for LLM skills to predict multi-benchmark performance acros… |
| arXiv:2412.08292 | NeurIPS 2024 | cs.LG | 2024 | 3743 | Self-Refining Diffusion Samplers: Enabling Parallelization via Parareal Iterati… |
| arXiv:2501.13545 | ICLR 2025 | cs.CL | 2025 | 4164 | LLMs Can Plan Only If We Tell Them |
| arXiv:2502.17874 | ICML 2025 | cs.LG | 2025 | 4438 | Neural Graph Matching Improves Retrieval Augmented Generation in Molecular Mach… |
| arXiv:2502.19670 | NeurIPS 2025 | cs.LG | 2025 | 4378 | Training Robust Graph Neural Networks by Modeling Noise Dependencies |
| arXiv:2503.01773 | ICML 2025 | cs.CL | 2025 | 4054 | Why Is Spatial Reasoning Hard for VLMs? An Attention Mechanism Perspective on F… |
| arXiv:2504.04204 | ICML 2025 | cs.CL | 2025 | 6638 | Adaptive Elicitation of Latent Information Using Natural Language |
| arXiv:2504.11393 | ICML 2025 | cs.LG | 2025 | 3549 | DataDecide: How to Predict Best Pretraining Data with Small Experiments |
| arXiv:2505.07271 | ICML 2025 | cs.CL | 2025 | 3426 | On the Robustness of Reward Models for Language Model Alignment |
| arXiv:2505.24088 | ICML 2025 | cs.LG | 2025 | 4028 | Proxy-FDA: Proxy-based Feature Distribution Alignment for Fine-tuning Vision Fo… |
| arXiv:2506.20024 | NeurIPS 2025 | cs.LG | 2025 | 4014 | Elucidated Rolling Diffusion Models for Probabilistic Forecasting of Complex Dy… |
| arXiv:2506.20650 | ICML 2025 | cs.LG | 2025 | 4800 | Mastering Multiple-Expert Routing: Realizable $H$-Consistency and Strong Guaran… |
| arXiv:2507.11847 | NeurIPS 2025 | cs.LG | 2025 | 4954 | Generalized Linear Bandits: Almost Optimal Regret with One-Pass Update |
| arXiv:2509.17276 | NeurIPS 2025 | cs.CL | 2025 | 4087 | Probabilistic Token Alignment for Large Language Model Fusion |
| arXiv:2510.19934 | NeurIPS 2025 | cs.LG | 2025 | 4541 | Mitigating Privacy-Utility Trade-off in Decentralized Federated Learning via $f… |
| arXiv:2512.00930 | NeurIPS 2025 | stat.ML | 2025 | 4055 | Thompson Sampling for Multi-Objective Linear Contextual Bandit |
| PMC6347646 | Nat Commun | energy | 2019 | 4861 | Light- and bias-induced structural variations in metal halide perovskites. |
| PMC6385528 | Chem Sci | energy | 2019 | 2996 | Cathodized copper porphyrin metal-organic framework nanosheets for selective fo… |
| PMC6403242 | Nat Commun | cs-ai | 2019 | 4172 | Machine-learning reprogrammable metasurface imager. |
| PMC6499808 | Nat Commun | life | 2019 | 7993 | Differential methylation of enhancer at IGF2 is associated with abnormal dopami… |
| PMC6536494 | Sci Rep | materials | 2019 | 3466 | Thermally Stable Amorphous Oxide-based Schottky Diodes through Oxygen Vacancy C… |
| PMC6656735 | Nat Commun | energy | 2019 | 5573 | A safe and non-flammable sodium metal battery based on an ionic liquid electrol… |
| PMC6662096 | Adv Sci (Weinh) | materials | 2019 | 6083 | Kirigami Patterning of MXene/Bacterial Cellulose Composite Paper for All-Solid-… |
| PMC6662268 | Adv Sci (Weinh) | energy | 2019 | 2524 | Iron-Salen Complex and Co2+ Ion-Derived Cobalt-Iron Hydroxide/Carbon Nanohybrid… |
| PMC6682100 | ACS Omega | chemistry | 2019 | 3109 | Fabrication of Porous Hydrogenation Catalysts by a Selective Laser Sintering 3D… |
| PMC6690639 | iScience | energy | 2019 | 2943 | Surface Stabilization of O3-type Layered Oxide Cathode to Protect the Anode of … |
| PMC6712023 | Nat Commun | materials | 2019 | 4513 | A stable zirconium based metal-organic framework for specific recognition of re… |
| PMC6771996 | PLoS Med | biomedical | 2019 | 3548 | Community-based football in men with prostate cancer: 1-year follow-up on a pra… |
| PMC6812188 | Heliyon | energy | 2019 | 3031 | Pre-surgery urine metabolomics may predict late neurodevelopmental outcome in c… |
| PMC6813558 | ACS Cent Sci | chemistry | 2019 | 3282 | Reversible Spatiotemporal Control of Induced Protein Degradation by Bistable Ph… |
| PMC6814841 | Nat Commun | energy | 2019 | 5579 | Three-dimensional open nano-netcage electrocatalysts for efficient pH-universal… |
| PMC6818757 | PLoS Biol | life | 2019 | 8173 | Cell generation dynamics underlying naive T-cell homeostasis in adult humans. |
| PMC6876772 | PLoS Comput Biol | cs-ai | 2019 | 5849 | Predicting Meridian in Chinese traditional medicine using machine learning appr… |
| PMC6883070 | Sci Rep | biomedical | 2019 | 6059 | A downsampling strategy to assess the predictive value of radiomic features. |
| PMC6902753 | JAMA Netw Open | biomedical | 2019 | 3491 | Association of Dietary Patterns in Midlife and Cognitive Function in Later Life… |
| PMC6927544 | Cell Rep | life | 2019 | 5673 | Langerhans Cells Orchestrate the Protective Antiviral Innate Immune Response in… |
| PMC6934381 | Elife | life | 2019 | 9815 | Tritrophic metabolism of plant chemical defenses and its effects on herbivore a… |
| PMC6938523 | Sci Rep | cs-ai | 2019 | 6729 | Predicting Effective Diffusivity of Porous Media from Images by Deep Learning. |
| PMC6949258 | Nat Commun | energy | 2020 | 5117 | Charge distribution guided by grain crystallographic orientations in polycrysta… |
| PMC6957857 | iScience | energy | 2020 | 3835 | Oxygen Defects in β-MnO2 Enabling High-Performance Rechargeable Aqueous Zinc/Ma… |
| PMC7008411 | BMJ Open | biomedical | 2019 | 6033 | Supporting surgeons in patient-centred complex decision-making: a qualitative a… |
| PMC7068105 | Heliyon | energy | 2020 | 2795 | Investigation of the gamma ray shielding properties for polyvinyl chloride rein… |
| PMC7125134 | Sci Rep | cs-ai | 2020 | 3434 | Deep Learning Method for Mandibular Canal Segmentation in Dental Cone Beam Comp… |
| PMC7175272 | Adv Sci (Weinh) | energy | 2020 | 3088 | Magnetically Controlled On-Demand Switching of Batteries. |
| PMC7203948 | ACS Omega | chemistry | 2020 | 4851 | New Task-Specific and Reusable ZIF-like Grafted H6P2W18O62 Catalyst for the Eff… |
| PMC7297727 | Nat Commun | energy | 2020 | 3627 | Sn(IV)-free tin perovskite films realized by in situ Sn(0) nanoparticle treatme… |
| PMC7341082 | Adv Sci (Weinh) | materials | 2020 | 4004 | Dopant-Free Crossconjugated Hole-Transporting Polymers for Highly Efficient Per… |
| PMC7411053 | Nat Commun | energy | 2020 | 5808 | Spontaneous solar water splitting with decoupling of light absorption and elect… |
| PMC7499209 | Sci Rep | biomedical | 2020 | 3697 | Parvimonas micra as a putative non-invasive faecal biomarker for colorectal can… |
| PMC7584603 | Nat Commun | life | 2020 | 10488 | Gene expression and functional deficits underlie TREM2-knockout microglia respo… |
| PMC7595646 | PLoS Comput Biol | cs-ai | 2020 | 12256 | The covariance perceptron: A new paradigm for classification and processing of … |
| PMC7596522 | Sci Rep | materials | 2020 | 2857 | Metal-insulator transition tuned by oxygen vacancy migration across TiO<sub>2</… |
| PMC7660398 | Patterns (N Y) | cs-ai | 2020 | 2386 | BIAFLOWS: A Collaborative Framework to Reproducibly Deploy and Benchmark Bioima… |
| PMC7665198 | Nat Commun | materials | 2020 | 3026 | Water accelerated self-healing of hydrophobic copolymers. |
| PMC7710036 | PLoS Med | biomedical | 2020 | 4628 | Trade-offs between cost and accuracy in active case finding for tuberculosis: A… |
| PMC7752137 | Elife | life | 2020 | 8016 | Vanishing white matter disease expression of truncated EIF2B5 activates induced… |
| PMC7759951 | BMJ Open | biomedical | 2020 | 3993 | Applying the Three Delays Model to understand emergency care seeking and delive… |
| PMC7760483 | ACS Cent Sci | chemistry | 2020 | 7602 | Cell-Permeant Bioadaptors for Cytosolic Delivery of Native Antibodies: A "Mix-a… |
| PMC7772993 | Cell Rep | life | 2020 | 7272 | Gut Microbiota Composition Modulates the Magnitude and Quality of Germinal Cent… |
| PMC7773592 | Heliyon | materials | 2020 | 3603 | Bioconvection due to gyrotactic microbes in a nanofluid flow through a porous m… |
| PMC7793280 | PLoS Biol | life | 2020 | 7089 | Regulation of glial size by eicosapentaenoic acid through a novel Golgi apparat… |
| PMC8080054 | Heliyon | materials | 2021 | 3427 | Cu/SiO2-Pr-NH-Benz as a novel nanocatalyst for the efficient synthesis of 1,4-d… |
| PMC8096810 | Nat Commun | materials | 2021 | 4796 | The impact of alloying on defect-free nanoparticles exhibiting softer but tough… |
| PMC8145436 | Chem Sci | chemistry | 2019 | 2192 | Formyl-selective deuteration of aldehydes with D2O via synergistic organic and … |
| PMC8149689 | Nat Commun | energy | 2021 | 4166 | Amorphization-induced surface electronic states modulation of cobaltous oxide n… |
| PMC8162750 | Chem Sci | chemistry | 2020 | 5140 | A soft molecular 2Fe-2As precursor approach to the synthesis of nanostructured … |
| PMC8253819 | Nat Commun | life | 2021 | 9098 | Redirected nuclear glutamate dehydrogenase supplies Tet3 with α-ketoglutarate i… |
| PMC8276024 | Patterns (N Y) | cs-ai | 2021 | 6333 | Predicting hydrogen storage in MOFs via machine learning. |
| PMC8373097 | Adv Sci (Weinh) | materials | 2021 | 4530 | Infrared Plasmonic Biosensor with Tetrahedral DNA Nanostructure as Carriers for… |
| PMC8478201 | PLoS Biol | life | 2021 | 6139 | Stimulation of the left dorsolateral prefrontal cortex with slow rTMS enhances … |
| PMC8478258 | PLoS Med | biomedical | 2021 | 4543 | Neurocognitive outcomes in Malawian children exposed to malaria during pregnanc… |
| PMC8554846 | ACS Cent Sci | chemistry | 2021 | 3048 | Genetically Encoded Green Fluorescent Biosensors for Monitoring UDP-GlcNAc in L… |
| PMC8642468 | Sci Rep | biomedical | 2021 | 2650 | A cohort study investigating the occurrence of differences in care provided to … |
| PMC8654029 | Chem Sci | chemistry | 2021 | 2727 | Ligand-controlled regioselective and chemodivergent defluorinative functionaliz… |
| PMC8696999 | ACS Omega | chemistry | 2021 | 4059 | Enhancing the Overall Electrocatalytic Water-Splitting Efficiency of Mo2C Nanop… |
| PMC8703250 | JAMA Netw Open | biomedical | 2021 | 3245 | Association of Second-generation Antiandrogens With Depression Among Patients W… |
| PMC8713012 | BMJ Open | biomedical | 2021 | 3766 | Prospective comparative study of quantitative X-ray (QXR) versus dual energy X-… |
| PMC8728690 | Cell Rep | life | 2021 | 7194 | Decreased dopaminergic inhibition of pyramidal neurons in anterior cingulate co… |
| PMC8730721 | Elife | life | 2021 | 6652 | Hyaluronic acid fuels pancreatic cancer cell growth. |
| PMC9041351 | RSC Adv | chemistry | 2021 | 3494 | Tetrazol-Cu(i) immobilized on nickel ferrite catalyzed green synthesis of inden… |
| PMC9057439 | RSC Adv | chemistry | 2020 | 4005 | Green and facile sol-gel synthesis of the mesoporous SiO2-TiO2 catalyst by four… |
| PMC9073203 | RSC Adv | chemistry | 2019 | 4259 | The selective hydrosilylation of norbornadiene-2,5 by monohydrosiloxanes. |
| PMC9403369 | Patterns (N Y) | cs-ai | 2022 | 7035 | Measuring disparate outcomes of content recommendation algorithms with distribu… |
| PMC9681661 | Cell Rep | life | 2022 | 9146 | Gestationally dependent immune organization at the maternal-fetal interface. |
| PMC9686213 | ACS Cent Sci | chemistry | 2022 | 3773 | Peptide <i>Carbo</i>cycles: From -SS- to -CC- via a Late-Stage "Snip-and-Stitch… |
| PMC9701213 | Nat Commun | materials | 2022 | 4435 | Dynamic complex opto-magnetic holography. |
| PMC9728647 | Chem Sci | chemistry | 2022 | 4906 | Controlled monodefluorination and alkylation of C(sp<sup>3</sup>)-F bonds by la… |
| PMC9799970 | Elife | life | 2022 | 6081 | Working strokes produced by curling protofilaments at disassembling microtubule… |
| PMC9803788 | Heliyon | materials | 2022 | 4086 | Biosynthesis of zinc oxide and silver/zinc oxide nanoparticles from Urginea epi… |
| PMC9806034 | BMJ Open | biomedical | 2022 | 2689 | Sarcopenia and coexistent risk factors detected using the 'Yubi-wakka' (finger-… |
