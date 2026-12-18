<!-- Append to dist/prompts/draft.md or rewrite.md to target this field. -->

## Field: Computer science, AI and machine learning (journal articles)

Journal articles in computer science and AI (for example IEEE Transactions, ACM journals, JMLR, Elsevier AI journals such as Artificial Intelligence or Pattern Recognition, and AI-for-science papers in domain journals). ML terminology is legitimate here, and an explicit list of contributions and a paper outline are common and often expected; the task is to keep the technical register while removing hype and conference compression.

- Technical ML vocabulary is acceptable when it is the correct term: ablation study, zero-shot, few-shot, end-to-end, downstream task, inductive bias, scaling law, baseline, benchmark. Define terms at first use for a journal readership, which is broader than a conference audience.
- A concise list of contributions and a paragraph outlining the paper are common in CS journals; keep them factual (what was done and shown), without "novel", "first" or evaluative adjectives, and make sure each item corresponds to evidence in the paper.
- Journal articles are expected to be more complete than conference papers: a thorough related-work section that positions the work fairly, full experimental details for reproducibility (data splits, hyperparameters, compute, number of runs and seeds), and an explicit limitations section.
- Report results with variability across runs (mean ± standard deviation over N seeds) and, when claiming an improvement, a statistical test or confidence interval; avoid "SOTA" and "beats"; say "achieves a higher F1 score than X (0.83 vs 0.79)".
- If the paper is an extended version of a conference paper, the journal usually requires substantial new material and a statement of the differences.
- When AI methods are applied in a domain journal (chemistry, materials, biology, energy, medicine), write for the domain reader: explain the model in terms of its inputs, outputs and validation, and do not use ML jargon without definition. In that case choose the domain field profile instead of this one.
- CS and AI articles in journals sit between the two registers: in the corpus study they used "we" with present-tense verbs three times as often as other journal articles, but still about one third as often as conference papers, and they followed the journal section structure without appendix pointers or contribution bullets.
