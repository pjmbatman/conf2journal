# Journal conventions: sources and verification status

This file records the evidence behind the journal profiles. **[F]**: read on the official page or file. **[S]**: the official page blocks automated access, so the fact comes from search-engine snippets of the official page; treat it as likely but check it. Checked in December 2026. Author guidelines change; when in doubt, the journal's current Guide for Authors takes precedence over this tool.

## Voice

| Source | Guidance | Status |
| --- | --- | --- |
| Nature Portfolio, "Write" | "Using the active voice ('we performed the experiment...') typically helps readers better understand concepts and results described in a paper." (Older copies circulate as "Nature journals prefer authors to write in the active voice".) | F |
| ACS Style Guide, 2nd ed. (1997) | Use the active voice when it is less wordy and more direct; use the first person to express a purpose or a decision; avoid "we believe", "we feel", "we concluded", "we can see". Past tense for what was done, present for facts. | F (older edition) |
| Wiley Advanced portfolio | Abstract in the present tense and impersonal style, "avoiding we"; Advanced Materials ToC text in the third person. | S |
| IEEE Editorial Style Manual (2024) | No voice or first-person rule. | F |

Consequence: voice is a per-target option (active for Nature, ACS, IEEE, ACM; passive for the Wiley Advanced portfolio; balanced elsewhere), never a global rule.

## Novelty, priority and hype

| Source | Rule | Status |
| --- | --- | --- |
| Cell, Joule final-file checklists | "The words 'new' or 'novel' should not be used as priority claims or to refer to chemical compounds or structures." | F |
| JACS, ACS Nano | Titles may not contain "First" or "Novel"; ACS Nano: no novelty claims in the article or abstract. | F |
| ACS Energy Letters | Avoid "First", "Novel", "Facile", "Highly Efficient", "One-Pot". | F |
| Science manuscript template (Dec 2025) | "Please avoid statements of future work, claims of priority, and repetition of conclusions at the end." | F |
| ICMJE Recommendations | "Avoid claiming priority"; avoid unqualified statements not supported by the data. | F |
| IEEE Author Center | Avoid "new" or "novel" in titles, but "highlight what is novel" in the abstract and introduction. | F |
| Nature Human Behaviour 5, 175 (2021) | Novelty and priority claims removed at acceptance; no self-laudatory language. doi:10.1038/s41562-021-01068-x | F |
| Nature formatting guide | No effusive acknowledgements ("excellent assistance", "insightful comments"). | F |

## Front matter and structure

| Journal | Element | Status |
| --- | --- | --- |
| Nature | Referenced summary paragraph, ideally <= 200 words, "Here we show"; OED spelling; jargon avoided; subheadings <= 40 characters | F |
| Nature Communications | Abstract <= 200 words, unreferenced; headed Introduction; Discussion without subheadings | F |
| Nature Energy | Abstract <= 150 words; introduction without heading | F |
| Nature Portfolio | Reporting summaries for solar cells and lasing claims | F |
| Science | Abstract 100-125 words, one paragraph; no heading before the first paragraph; title <= 96 characters; structured abstract in published Research Articles | F / S |
| Cell | Summary <= 150 words; Highlights 3-4 x <= 85 characters; "Limitations of the study" subsection; STAR Methods | F |
| Joule | Context & Scale <= 300 words; eTOC blurb <= 80 words; PV or battery checklist | F |
| Chem / Matter | Bigger Picture box (Chem <= 300 words); Matter: US spelling | S / F (2018 document) |
| Elsevier | Highlights 3-5 x <= 85 characters, no jargon or acronyms; graphical abstract | F |
| ACS | Abstract about <= 250 words (ACS Energy Letters Letters <= 150); TOC graphic; ACS Nano unheaded introduction | F |
| RSC | UK or US spelling, consistent; EES Broader context for specialists and non-specialists (length commonly ~200 words, unverified) | S |
| PNAS | Abstract <= 250 words; Significance Statement 50-120 words, no references, for an undergraduate-educated scientist outside the field | F / S |
| IEEE | Abstract 150-250 words, no abbreviations, references or equations; Index Terms required | F |
| ACM | acmart template; CCS Concepts and keywords | S |
| ICMJE (clinical) | IMRaD; structured abstracts for original research; CONSORT, STROBE, PRISMA via EQUATOR | F |
| JAMA Network | Causal language only for randomized clinical trials (as quoted in Flanagin et al., JAMA 2024;331:1812, doi:10.1001/jama.2024.8107) | S |

## Not verified

- Science: one-sentence summary length, spelling, first-person guidance.
- Elsevier: the common line "American or British usage is accepted, but not a mixture" (not fetched); abstract and keyword limits vary by journal.
- RSC: Broader context word limit; any first-person guidance.
- Angewandte Chemie: ToC text length and Communication format.
- No official guidance was found from any publisher that explicitly prohibits bulleted contribution lists in introductions. The profiles discourage them because the required structures of Nature (summary paragraph), Science (introduction, scope statement, results) and unheaded introductions (Nature Energy, ACS Nano) leave no place for them, and because they are characteristic of ML conference papers. CS journals (IEEE, ACM) and the cs-ai and engineering field profiles allow them.

## Evidence on LLM vocabulary and hype

- Kobak D, González-Márquez R, Horvát E-Á, Lause J. Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances* 11, eadt3813 (2025). doi:10.1126/sciadv.adt3813. Strongest excess words in 2024 PubMed abstracts include *delves*, *underscores*, *showcasing*; the larger set includes *intricate*, *pivotal*, *meticulous*, *realm*, *groundbreaking*, *transformative*, *seamless*, *leveraging*, *harnessing*, *unlocking*, *unveiling*, *paving*, *fostering*, *multifaceted*, *commendable*, *remarkable*. The same set also contains ordinary academic words (*investigates*, *examines*, *reveals*, *elucidate*), so the conf2journal lexicon is curated rather than copied from it.
- Liang W et al. Quantifying large language model usage in scientific papers. *Nature Human Behaviour* 9, 2599-2609 (2025). doi:10.1038/s41562-025-02273-8 (preprint arXiv:2404.01268). Top LLM-preferred words: *realm*, *intricate*, *showcasing*, *pivotal*.
- Liang W et al. Monitoring AI-modified content at scale: a case study on the impact of ChatGPT on AI conference peer reviews. ICML 2024; arXiv:2403.07183 (*commendable*, *meticulous*, *intricate*).
- Vinkers CH, Tijdink JK, Otte WM. Use of positive and negative words in scientific PubMed abstracts between 1974 and 2014. *BMJ* 351, h6467 (2015). doi:10.1136/bmj.h6467 (*robust*, *novel*, *innovative*, *unprecedented*).
