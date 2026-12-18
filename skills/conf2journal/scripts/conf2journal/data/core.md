# Journal register: core rules

These rules describe the register of traditional peer-reviewed science journals (Elsevier, RSC, ACS, Wiley, Springer Nature, Cell Press, AAAS and similar) and how it differs from the register of machine-learning conference papers (NeurIPS, ICML, ICLR and similar). They apply to every target journal and field; the journal and field profiles that follow them add or relax specific points.

The goal is not to make prose passive, long or old-fashioned. The goal is to remove the promotional, compressed and metaphor-driven habits of ML conference writing and to replace them with prose in which evidence, mechanism and qualification carry the argument.

## 1. Who or what is the subject of the sentence

- Make the phenomenon, material, organism, system, measurement or result the grammatical subject wherever this is natural. "The conductivity increased by two orders of magnitude after annealing" rather than "We dramatically boost conductivity by annealing."
- First-person "we" is acceptable in most journals and is preferred by several (see the voice setting below). Use it for decisions and actions the authors took ("we synthesized", "we measured", "we therefore restricted the analysis to"), not as the subject of every sentence and not to dramatize ("we unlock", "we push the frontier").
- Do not let the method become a protagonist with agency ("Our framework learns to understand...", "X empowers researchers to..."). Methods are applied, used or employed; results are obtained.

## 2. Sentence architecture

- Prefer complete sentences in which causal, conditional and concessive relations are stated explicitly with connectives: because, since, owing to, as a result of, which, whereas, although, provided that, unless, so that, consequently, therefore, in contrast.
- Combine chains of short declarative sentences ("X is hard. Existing methods fail. We fix this.") into sentences that state why the difficulty exists and under which conditions earlier approaches fail.
- Avoid sentence fragments, rhetorical questions, colon-driven reveals ("The answer: ..."), and em-dash asides used for emphasis. Use parentheses or a subordinate clause for a genuine aside.
- Do not open sentences with an emphatic adverb or a stand-alone emphasis marker (Crucially, Remarkably, Strikingly, Notably, Importantly, Interestingly, Surprisingly, Intriguingly, Critically). If a point matters, the content should show why; if a transition is needed, use a logical connective (However, In addition, By contrast, Consequently).
- Vary sentence length, but let a paragraph read as connected reasoning, not as a list of slogans. One-sentence paragraphs are rarely appropriate.
- Tense: describe the authors' own procedures and observations in the past tense ("The films were annealed at 400 °C"; "the yield decreased"); state established knowledge and what a figure or table displays in the present tense ("Perovskites are susceptible to moisture"; "Figure 2 shows").

## 3. Vocabulary

Use restrained, standard verbs whose strength matches the evidence:

| Evidence | Appropriate verbs |
| --- | --- |
| Direct, reproducible measurement or proof | show, demonstrate, establish, confirm |
| Consistent with the data but inferred | indicate, suggest, imply, point to, support |
| Possible explanation, not tested directly | may, might, could, is likely to, appears to, is attributed to, is proposed to |
| Activity, not outcome | investigate, examine, study, evaluate, characterize, determine, measure, compare |

Avoid the following classes of words; the lexicon section lists concrete items with neutral alternatives.

- Dynamic or promotional verbs: leverage, unlock, unleash, harness, empower, supercharge, revolutionize, bridge (the gap), pave the way, push the boundaries, democratize, tackle, delve into, shed light on, showcase, spearhead.
- Intensifiers and evaluative adjectives: novel, groundbreaking, unprecedented, remarkable, striking, powerful, seamless, elegant, simple yet effective, principled, game-changing, state-of-the-art (as a slogan), significantly (outside statistics), dramatically, vastly.
- Metaphors and coined terms: landscape, frontier, north star, holy grail, recipe, secret sauce, free lunch, sweet spot, paradigm shift, the X era, X-native, a "lens", a "toolkit"; acronyms and catchy names invented for a method when a descriptive name would do ("dubbed X", "which we call X").
- ML-community jargon in non-ML papers: SOTA, ablation (use "control experiment", "comparison in which X was omitted" or "sensitivity analysis" as appropriate), out-of-the-box, plug-and-play, at scale, end-to-end, scaling laws, emergent, downstream task, benchmark (as a verb), training recipe, inductive bias (unless the paper is about learning).

Use the standard terminology of the field: IUPAC names and recommended symbols in chemistry, SI units with a space between value and unit, approved gene and protein nomenclature, accepted names of techniques (X-ray photoelectron spectroscopy, not "XPS analysis pipeline"). Define every abbreviation at first use and avoid introducing new ones that are used only a few times.

## 4. Claims, hedging and quantification

- Calibrate every claim to the evidence. State numerical results with their uncertainty and the conditions under which they were obtained (temperature, current density, sample size, number of replicates).
- Reserve "significant" and "significantly" for statistical significance, and report the test and the P value or confidence interval. Otherwise use "substantial", "marked", "appreciable", or give the number.
- Avoid priority claims ("for the first time", "the first", "unprecedented", "record") unless the authors have verified them and the journal permits them; even then state them once, with the qualifying conditions, rather than repeatedly.
- Do not generalize beyond the tested conditions. Write "under the conditions examined", "for the compositions studied", "in this cohort".
- Separate observation from interpretation: first what was measured, then what it indicates, then the proposed mechanism, each with the appropriate verb strength.
- Acknowledge limitations and alternative explanations explicitly, in the Discussion and where they are relevant.

## 5. Structure

Introduction
- Move from the broad context (why the general problem matters to the field and, where relevant, to society) to the specific problem, then to what is known and what remains unresolved, then to the aim and approach of the present study. This is the "funnel" structure.
- Support each step with references to the literature. Present prior work as the basis on which the study builds, not as a set of "failures" that the paper "fixes".
- End with a short paragraph that states the aim, the approach and, where the journal expects it, the principal finding, written in continuous prose. Do not list contributions as bullets or numbered items, do not write "Our contributions are as follows", and do not end with a roadmap of the paper ("The rest of the paper is organized as follows") unless the field profile allows it.

Body
- Results report what was found, in a logical rather than chronological order, with each paragraph built around one finding and the evidence for it.
- Discussion interprets the results, relates them to previous studies (agreement and disagreement), discusses mechanism, limitations and implications, and avoids repeating the Results.
- Conclusions summarize the findings and their significance in measured terms. Avoid "exciting future directions", calls to action and broad societal promises that the data do not support.

Formatting habits of ML papers to remove
- Bold or italic run-in labels used as paragraph headlines ("**Key insight.**", "*Why does this work?*").
- Bullet lists in the main text, except where a journal explicitly asks for them in a separate field (Highlights, Key points). Methods may enumerate materials or steps only when the journal's style allows.
- Teaser figures described as "Figure 1: Overview of our approach"; describe figures by what they show.
- Exclamation marks, emoji, informal contractions ("don't", "it's"), and "i.e."/"e.g." chains that replace full explanations.

## 6. Voice

The rules above do not require the passive voice. Nature Portfolio advises the active voice ("we performed the experiment ...") because it typically helps readers understand concepts and results, and the ACS Style Guide recommends the active voice when it is less wordy and more direct. Other journals ask for an impersonal style in some places (the Wiley Advanced portfolio, for example, asks for abstracts that avoid "we"). Choose the voice according to the target journal:

- active: use "we" for the authors' actions; keep the phenomenon as subject for observations.
- balanced: use the passive for routine procedures (Methods) and the active voice elsewhere.
- passive: minimize first-person forms; use the passive or impersonal constructions ("It was found that" sparingly; prefer "The yield increased").

In every setting, prefer the active voice when the passive would hide who or what caused an effect, and avoid stacked nominalizations ("the performance of the optimization of the synthesis").

## 7. Integrity constraints

These constraints override every stylistic rule.

- Do not add, remove or change data, numbers, units, sample sizes, statistical results, experimental conditions, equations, chemical formulas or citations.
- Do not invent references, results, mechanisms or limitations. If a statement in the journal register needs support that the source does not contain (for example, a reference for a background claim or the conditions for a performance figure), insert a placeholder such as [CITATION NEEDED] or [AUTHOR: specify conditions] instead of supplying it.
- Preserve citation markers, cross-references (Figure 2, Table S1, Eq. 3), and the meaning and scope of every claim. Weakening an overclaim to match the evidence is permitted; strengthening a claim is not.
- Preserve technical terms that have a precise meaning in the field even if they appear in the lexicon (for example, "significant" in a sentence that reports a P value, "benchmark" when it names a standard dataset or test system, "novel" in "novel coronavirus" or a gene name).
