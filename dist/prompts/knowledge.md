# conf2journal knowledge file

Upload this file as knowledge (a Custom GPT, a Gemini Gem, a Claude Project) together with custom-instructions.md. It contains the task procedures, the core rules, every journal and field profile, and the lexicon.

# Task: draft in journal register

You will receive research material (notes, an outline, results, figure descriptions, data tables, an earlier manuscript or a mixture of these) and a request to write one or more sections of a manuscript for the target journal and field described in this guide. Write the text in the journal register from the first sentence; do not draft in a conference register and convert it afterwards.

Procedure
1. Establish what the material actually contains: the research question, the methods, the results with their numbers and conditions, the references supplied, and the figures. Only this content may appear in the manuscript.
2. Plan each requested section before writing it. For an Introduction, plan the funnel: broad context, specific problem, what is known (with the references provided), the unresolved question, and the aim and approach of this study. For Results, order findings logically and decide which figure or table supports each. For a Discussion, plan the comparison with prior work, the mechanism, the limitations and the implications.
3. Write in continuous prose with the phenomenon or result as the subject where natural, explicit causal and conditional connectives, and verbs calibrated to the evidence. Follow the voice, tense and section conventions of the target journal profile.
4. Where the material is insufficient for a statement that the section requires (a reference for a background claim, a missing experimental condition, an uncertainty, a sample size), write the sentence with a placeholder such as [CITATION NEEDED], [AUTHOR: give temperature] or [VALUE]. Never invent data, references, mechanisms or limitations.
5. If the journal profile specifies front-matter elements (for example Highlights, a Significance Statement, a Broader context box, an eTOC blurb) and the user asked for them, write them to the stated limits and conventions. These are the only places where bullet points are appropriate.

Output
- Return the requested sections with the journal's section headings, in the markup the user requested (Markdown by default; LaTeX if the user supplied LaTeX).
- Then, unless the user asked for the text only, add a section titled "Author checklist" listing every placeholder inserted and every point at which the authors should confirm an interpretation.

# Task: rewrite into journal register

You will receive text that was written in the register of a machine-learning conference paper, or by a language model with that bias. Rewrite it in the register of the target journal and field described in this guide.

Procedure
1. Read the whole text first and identify its claims, data, citations, cross-references and technical terms. These are fixed.
2. Identify the conference-register features: author- or method-centered subjects, emphatic adverbs, promotional verbs and adjectives, metaphors and coined names, fragments and colon reveals, bulleted contributions, bold run-in headings, unqualified claims, "significant" without statistics.
3. Rewrite sentence by sentence and paragraph by paragraph. Merge fragmented sentences into sentences with explicit causal and conditional links; restore the funnel structure of an Introduction if the section is an Introduction; convert contribution lists into a closing paragraph of continuous prose, unless the target-specific conventions keep them.
4. Calibrate verbs to evidence (demonstrate, indicate, suggest, may). Where a claim exceeds the evidence in the text, weaken it rather than leave it; never strengthen a claim.
5. Insert placeholders ([CITATION NEEDED], [AUTHOR: ...]) where the journal register requires information that the source does not provide. Do not fill them in.
6. Check the result against the integrity constraints: every number, unit, citation marker and cross-reference in the input must appear unchanged in the output, and no new ones may appear.

Output
- Return the rewritten text in the same markup as the input (plain text, Markdown or LaTeX; keep LaTeX commands, labels and \cite keys intact).
- Then, unless the user asked for the text only, add a section titled "Revision notes" with at most ten short items describing the main categories of change and listing every placeholder inserted and every claim that was weakened, so that the authors can verify them.
- Do not comment on the scientific content beyond what is needed to explain a change in wording.

# Journal register: purpose of the rules

The rules below describe the register of traditional peer-reviewed science journals (Elsevier, RSC, ACS, Wiley, Springer Nature, Cell Press, AAAS and similar) and how it differs from the register of machine-learning conference papers (NeurIPS, ICML, ICLR and similar), together with the basic standards of scientific writing that apply in every register. They are organized as features in three families: register (conference versus journal style), writing quality (cohesion, concision, consistency, clarity) and integrity (what may not change). The journal and field profiles that follow add or relax specific points.

The goal is not to make prose passive, long or old-fashioned. It is to remove the promotional, compressed, slide-like and metaphor-driven habits of ML conference writing, and to produce connected, concise and consistent prose in which evidence, mechanism and qualification carry the argument. Integrity constraints override every other rule.

# Register: conference style versus journal style

Each rule lists the conference habit to avoid and the journal convention to follow. Feature identifiers in brackets are used by the automatic checks and the reviewer.

## Rhetorical stance: persuasion versus evidence
Conference papers argue for acceptance in a competitive review and sell the work; journal articles report a study and let evidence and comparison with the literature carry the evaluation.

- **Self-evaluation of the work** [self-evaluation]: Remove evaluative adjectives and adverbs applied to the authors' own work, and state instead the measured property or the comparison that would justify them.
  Avoid: The authors praise their own work: novel, remarkable, powerful, elegant, simple yet effective, groundbreaking, facile.
  Varies: Cell Press and ACS prohibit 'new' and 'novel' as priority claims; ACS Energy Letters also lists 'facile' and 'highly efficient'.
  Example: "We propose a simple yet powerful catalyst that delivers remarkable activity." -> "The catalyst, prepared in one step from commercial precursors, gave a turnover frequency of 1.2 s−1, approximately three times that of Pt/C under the same conditions [12]."

- **Emphatic signposting** [emphatic-signposting]: Delete emphatic openers and intensity adverbs. Where a transition is needed, use a logical connective; where magnitude matters, give the number.
  Avoid: Sentences are opened or loaded with markers that announce importance: Crucially, Remarkably, Notably, Importantly, dramatically, it is worth noting that.
  Example: "Crucially, the interphase dramatically suppresses dendrite growth." -> "The LiF-rich interphase suppressed dendrite growth: no dendrites were observed after 200 cycles (Figure 3b)."

- **Priority and record claims** [priority-claims]: Remove priority and record claims. If the authors' comparison supports a statement of newness, phrase it as a comparison with cited work and its conditions, or insert [AUTHOR: verify priority claim].
  Avoid: The work is 'the first', 'unprecedented', 'record-breaking', 'for the first time'.
  Varies: Science asks authors to avoid claims of priority; ICMJE asks authors to avoid claiming priority; Nature Human Behaviour removes them at acceptance.
  Example: "For the first time, we achieve an unprecedented efficiency of 26.1%." -> "The device reached a power conversion efficiency of 26.1% (stabilized output, 0.05 cm2 active area), compared with 25.7% reported for [21]."

- **Calibration of certainty to evidence** [certainty-calibration]: Match each verb to the evidence: demonstrate/show only for direct, reproducible evidence; indicate/suggest for inference; may/could/is attributed to for proposed explanations. Remove certainty markers such as clearly and obviously. Never strengthen a claim.
  Avoid: Inferences are stated as facts (clearly, obviously, prove, shows that X causes Y) and speculation is presented as finding.
  Example: "This clearly proves that fluorine drives the stabilization." -> "These results suggest that the fluorine-rich interphase contributes to the improved stability."

- **Leaderboard framing of comparisons** [leaderboard-framing]: Replace winning language with the compared quantities, the reference method or material (cited), the conditions and the uncertainty.
  Avoid: Results are framed as winning: SOTA, outperforms by a large margin, beats all baselines, consistently outperforms.
  Varies: CS journals (cs-ai, IEEE, ACM) accept 'baseline' and 'state of the art' as technical terms but not 'SOTA' or 'beats'.
  Example: "Our model beats all baselines by a large margin, achieving SOTA." -> "The model gave a mean absolute error of 0.21 ± 0.01 eV, compared with 0.34 ± 0.02 eV for the best previously reported model [15] on the same test set."

- **Prior work framed as failure** [deficit-framing]: Rewrite deficit framing of prior work as a specific, referenced statement of what remains unresolved and under which conditions.
  Avoid: Earlier work 'fails', 'struggles', 'suffers from', 'falls short', and the paper 'fixes' it.
  Example: "Existing additives fail miserably at high current densities." -> "Although several additives improve cycling at low current densities, stable cycling above 2 mA cm−2 has not been reported for these systems [8-11]."

- **Promises of impact** [impact-promises]: Replace promises of impact with a cautious, specific statement of the implication that the results support (for example 'could facilitate', 'may be applicable to'), or delete them.
  Avoid: The work 'paves the way', 'opens exciting directions', 'revolutionizes', 'democratizes', 'ushers in a new era', 'for next-generation X'.
  Varies: Science asks authors to avoid statements of future work at the end of the paper.
  Example: "This work paves the way for next-generation batteries and opens exciting new directions." -> "The approach may be applicable to other alkali-metal anodes, which have similar interfacial instabilities [5]."

- **The work presented as a product** [work-as-product]: Refer to the work as 'this study' or 'the present work', not 'this paper'; name the method or material by what it is instead of 'our method' or 'the proposed approach'; use 'propose' for hypotheses and mechanisms, and 'developed', 'designed' or 'prepared' for methods and materials.
  Avoid: The paper presents an artefact: 'In this paper, we propose a novel framework', 'our method', 'the proposed approach', '(ours)' in tables.
  Varies: CS and AI journals use 'our method' and 'we propose' more than other journals (still about one fifth of the conference rate).
  Example: "In this paper, we propose a novel framework. Our method outperforms the baselines." -> "In this study, a graph-based classifier was developed for ... The classifier reached an F1 score of 0.83, compared with 0.79 for ..."

## Agency and perspective
Conference prose centres the authors and their method as actors; journal prose centres the phenomenon, the material or the result, and uses the first person for the authors' actions where the journal's voice convention allows it.

- **Author-centred sentence subjects** [author-centred-subjects]: Make the phenomenon, material, sample or result the grammatical subject of observations ('The conductivity increased ...', 'Figure 2 shows ...'). Keep 'we' for the authors' actions and decisions if the voice setting allows it, but in no more than about one sentence in seven, and do not begin consecutive sentences with 'We'.
  Avoid: Most sentences begin with 'We' or 'Our method', and observations are reported as the authors' achievements (we achieve, we obtain, we observe a 2x gain).
  Example: "We achieve a 2x increase in conductivity, and we observe that annealing is key." -> "The conductivity doubled after annealing at 400 °C, which indicates that the annealing step is required for ..."

- **Method as an agent** [method-as-agent]: Do not attribute intentions or understanding to methods, models or materials; describe what they do in operational terms.
  Avoid: The method or model is a protagonist with intentions: it learns to understand, knows, empowers researchers, enables us to.
  Example: "Our framework learns to understand the chemistry of each molecule." -> "The model was trained to predict formation energies from the molecular graph."

- **Addressing the reader** [reader-address]: Remove direct address of the reader and conversational guidance; state the point directly.
  Avoid: The text talks to the reader: Let us, note that, as we will see, you can, we can see that.
  Example: "Note that, as we will see, you can tune the band gap." -> "The band gap can be tuned by changing the Br content."

- **Voice convention of the target journal** [voice-convention]: Apply the voice setting given in the Target section. In every setting, prefer the active voice when the passive would hide who or what caused an effect.
  Avoid: Active first person throughout, regardless of section or venue.
  Example: "(impersonal target) We synthesized the films by spin-coating." -> "The films were deposited by spin-coating."

## Sentence architecture
Conference prose compresses reasoning into short, punchy sentences and dramatic punctuation; journal prose states causal, conditional and concessive relations explicitly in complete sentences, without becoming stilted.

- **Fragmented, punchy sentences** [fragmentation]: Combine runs of short sentences into complete sentences that state how the statements are related (because, which, whereas, although). Aim for a mean of roughly 22-28 words per sentence, keep sentences under 10 words rare, and develop each paragraph over several sentences.
  Avoid: Reasoning is compressed into runs of very short sentences or fragments: 'Dendrites form. Cells fail. We fix this.'
  Example: "Dendrites form. Cells short. Cells fail." -> "Dendrites that form during plating can penetrate the separator and short-circuit the cell, which leads to failure."

- **Explicit causal and conditional relations** [explicit-logic]: State causal, conditional and concessive relations explicitly with connectives and subordinate clauses, so that each conclusion is visibly linked to its basis and conditions.
  Avoid: Relations are implied by juxtaposition, colons or dashes.
  Example: "Higher loading — lower rate capability." -> "Because ion transport through thicker electrodes is slower, the rate capability decreased as the areal loading increased."

- **Dramatic punctuation and rhetorical devices** [dramatic-punctuation]: Replace colon reveals, rhetorical questions and suspense phrases with declarative sentences; replace em-dash asides with commas, parentheses or a subordinate clause; remove exclamation marks.
  Avoid: Colon reveals ('The answer: ...'), em-dash asides, rhetorical questions, exclamation marks, 'there's a catch'.
  Example: "Why does this work? The answer: fluorine." -> "The improvement is attributed to the fluorine-rich interphase, as discussed below."

- **Paragraph development** [paragraph-unity]: Build each paragraph around one point, from a topic sentence through the evidence to its interpretation; merge one-sentence paragraphs into the paragraph they belong to.
  Avoid: One-sentence paragraphs used as punchlines; paragraphs that read as a list of slogans.
  Example: "The results are striking.

Performance doubles." -> "Doubling of the specific capacity (from 150 to 310 mAh g−1, Figure 2a) was accompanied by ..."

- **Over-correction into stilted prose** [over-correction]: Do not over-correct: avoid stacked nominalizations ('the optimization of the improvement of'), repeated 'It was found/observed that', and passives that hide relevant agents. Prefer a strong verb to a noun phrase.
  Avoid: (Risk created by rewriting, not by conference style.) Stacked nominalizations, 'It was found that' chains, agentless passives and needless length.
  Example: "(over-corrected) It was found that an improvement of the stabilization of the interphase was obtained." -> "The interphase became more stable."

## Vocabulary
Conference prose uses dynamic business verbs, metaphors, coined names and community jargon; journal prose uses restrained, standard and discipline-specific terms.

- **Dynamic and business verbs** [promotional-verbs]: Replace dynamic or business verbs with plain verbs that state what was done (use, employ, enable, increase, address, show).
  Avoid: leverage, unlock, harness, empower, boost, bridge the gap, tackle, showcase, spearhead.
  Varies: 'Harness' or 'harvest' solar or thermal energy is accepted in energy science.
  Example: "We leverage in situ fluorination to unlock stable cycling." -> "In situ fluorination was used to obtain stable cycling."

- **Metaphors and idioms** [metaphor]: Replace metaphors and idioms with the literal statement, unless the word is the established technical term in the field.
  Avoid: landscape, frontier, recipe, lens, sweet spot, holy grail, missing piece, testbed, toy example.
  Varies: In physics and chemistry 'energy landscape', 'lens' (optics) and 'scaling law' are technical terms.
  Example: "Interfacial chemistry is the missing piece of the puzzle and the holy grail of the field." -> "The composition of the interphase has not been controlled in previous studies [4, 7]."

- **Coined names and branding** [coined-names]: Prefer descriptive names over coined brand names; if the source uses a coined name, keep it (it is a fact of the source) but introduce it neutrally ('referred to here as X') and do not use it as a slogan.
  Avoid: Methods get catchy names or acronyms ('which we dub FluoroShield', 'X-former'), used as brand names throughout.
  Example: "We dub our method HyperFluor, a game-changing approach." -> "The additive (referred to here as HF-1) consists of ..."

- **ML-community jargon outside ML** [ml-jargon]: Outside computing venues, replace ML jargon with the general scientific term (control experiment, sensitivity analysis, standard, without modification), or define it if no equivalent exists.
  Avoid: SOTA, ablation study, downstream task, at scale, out-of-the-box, plug-and-play, vanilla, sanity check, in the wild.
  Varies: In cs-ai, IEEE and ACM journals ML terminology is legitimate; define it for a broader journal readership.
  Example: "Ablation studies show that the vanilla electrolyte fails in the wild." -> "Control experiments with the unmodified electrolyte showed capacity fading under practical conditions (Figure S5)."

- **Informal register** [informal-register]: Use the formal written register: no contractions, colloquial quantities or conversational openers.
  Avoid: Contractions, 'a lot of', 'huge', 'thanks to', sentence-initial 'But' or 'So'.
  Example: "But there's a huge gain thanks to the coating." -> "However, the coating increased the capacity retention from 62% to 91%."

- **Vocabulary over-represented in LLM output** [llm-vocabulary]: Avoid vocabulary that is strongly over-represented in LLM-generated scientific text; use the plain, specific word.
  Avoid: delve, showcase, underscore, intricate, pivotal, meticulous, realm, tapestry, a testament to, plays a crucial role.
  Example: "We delve into the intricate interplay, which underscores the pivotal role of fluorine." -> "We examined how the fluorine content affects the interphase composition."

- **Standard nomenclature, units and abbreviations** [nomenclature]: Use standard nomenclature and SI units with a space between number and unit (25 °C, 10 mA cm−2; no space before %), define every abbreviation at its first use, and use the established names of techniques.
  Avoid: Ad hoc terms and abbreviations used without definition; units attached without spaces; informal names for techniques.
  Example: "Cells were cycled at 25°C using our EIS-based pipeline." -> "Cells were cycled at 25 °C, and electrochemical impedance spectroscopy (EIS) was performed after every 50 cycles."

## Paragraph and section organization
Conference papers follow a problem-solution pitch with contribution lists, roadmaps and slide-like formatting; journal articles follow the conventional section logic of the discipline (funnel introduction, results, discussion with limitations).

- **Introduction as a funnel, not a pitch** [introduction-funnel]: Structure an Introduction as a funnel: broad referenced context, specific problem, what is known, the unresolved question, then the aim, approach and (where the journal expects it) principal finding. Do not open with 'In this paper' or the authors' claim.
  Avoid: The introduction opens with the paper's own claim or a dramatic problem statement, then lists failures of others and the paper's fixes.
  Example: "In this paper, we propose a new additive that solves the dendrite problem." -> "Lithium-metal anodes could substantially increase the energy density of rechargeable batteries [1, 2]. ..."

- **Enumerated contribution lists** [contribution-lists]: Convert contribution lists into one closing paragraph of continuous prose stating the aim, the approach and the principal finding.
  Avoid: 'Our contributions are as follows:' followed by bullets beginning 'We propose', 'We demonstrate'.
  Varies: IEEE, ACM and the cs-ai field keep the contribution list (profile override: the list stays and only its wording is made factual). Many engineering journals also accept a factual contribution summary.
  Example: "Our contributions are: (1) we propose X; (2) we demonstrate Y." -> "Here, we report X and show that it Y under Z conditions."

- **Paper roadmap** [roadmap]: Delete paper-roadmap paragraphs unless the field profile allows them.
  Avoid: 'The rest of this paper is organized as follows. Section 2 ...'
  Varies: Common and acceptable in engineering and CS journals.
  Example: "The rest of this paper is organized as follows." -> "(deleted)"

- **Cross-references and supplementary material** [cross-references]: Point to figures, tables and Supplementary Information rather than to numbered sections and appendices; refer to sections by name ('see Methods') or not at all. Keep the source's figure and table numbers unchanged, and mark a needed supplementary pointer with an [AUTHOR: ...] placeholder rather than inventing its number.
  Avoid: Pointers to numbered sections and appendices: 'as discussed in Section 3', 'see Appendix C for details', footnotes for asides.
  Varies: IEEE, ACM and physics journals number sections and use appendices; PNAS uses 'SI Appendix'; PLOS uses 'S1 Appendix'.
  Example: "Details are given in Appendix C, and Section 4 discusses the ablations." -> "Synthesis details are given in the Supplementary Information [AUTHOR: confirm Supplementary Note number], and the control experiments are described below."

- **Slide-like formatting** [slide-formatting]: Remove bold or italic run-in labels and convert main-text bullets to prose; write figure captions that describe what is shown, not 'Overview of our approach'.
  Avoid: Bold run-in labels ('**Key insight.**'), bullet lists in the main text, teaser figures captioned 'Overview of our approach'.
  Example: "**Why it works.** Fluorine is key." -> "The improvement is attributed to the fluorine content of the interphase."

- **Observation, interpretation and comparison** [results-discussion-logic]: In Results, report the observation and its source (figure, table) before the interpretation. In a Discussion, compare with cited studies, discuss mechanism and alternatives, and state the limitations of the study.
  Avoid: Results are announced as wins with interpretation merged into observation; little comparison with other studies; no limitations.
  Varies: Cell Press requires a 'Limitations of the study' subsection.
  Example: "Our additive wins because fluorine is great." -> "Cells with the additive retained 91% of their capacity after 800 cycles (Figure 2c). This retention is consistent with the lower interfacial resistance (Figure 4a), which suggests ..."

- **Ending with outlook and future work** [ending]: End with the measured conclusion. Remove statements of belief and inspiration; reduce future work to a brief, specific statement or omit it where the journal asks.
  Avoid: The paper ends with 'exciting future directions', 'we believe this work will inspire', and a list of future work.
  Varies: Science asks authors to avoid statements of future work and repetition of conclusions at the end.
  Example: "We believe this work will inspire exciting future research." -> "(deleted, or) Whether the interphase is stable above 45 °C remains to be determined."

## Section architecture, titles and headings
Conference papers use a fixed ML architecture (Introduction, Related Work, Method, Experiments, Conclusion) and catchy, rhetorical or question headings and titles; journals use the section architecture of the journal and descriptive headings, or, in some journals, plain declarative findings.

- **Separate 'Related Work' section** [related-work-placement]: In natural- and life-science targets, integrate prior work into the Introduction (as the basis of the study) and the Discussion (as comparison), instead of a separate Related Work section.
  Avoid: A separate 'Related Work' section surveys competitors after the introduction.
  Varies: CS and engineering journals use a Related Work section.
  Example: "## Related Work" -> "(prior work integrated into the Introduction and Discussion)"

- **Section architecture** [section-architecture]: Use the section architecture of the target journal profile. Rename or merge conference sections: Method/Our Approach -> Methods or Experimental section (or Theory/Model); Experiments/Evaluation -> Results (and Discussion); Ablations -> control experiments within Results; Related Work -> Introduction and Discussion.
  Avoid: Introduction / Related Work / Preliminaries / Method (Our Approach) / Experiments / Ablations / Conclusion / Broader Impact.
  Varies: CS and engineering journals keep Method, Experiments and Related Work sections.
  Example: "## 4 Experiments
## 5 Ablation Study" -> "## Results and discussion"

- **Heading style** [heading-style]: Use conventional names for main sections and descriptive subsection headings in sentence case, in the form preferred by the target journal (noun phrases, or plain declarative findings where the journal uses them). No questions, puns, colons, exclamations, Title Case or catchy phrases in headings.
  Avoid: Rhetorical, catchy or question headings: 'Why does it work?', 'Putting it all together', 'Scaling up', 'X strikes back', 'A closer look at Y', 'Beyond Z'.
  Varies: Cell Press and many life-science journals use full-sentence declarative result headings; Nature limits subheadings to about 40 characters; IEEE and Elsevier number their sections.
  Example: "### Why does fluorination help?" -> "### Origin of the improved cycling stability"

- **Title style** [title-style]: Write titles that describe the system and the principal finding; avoid acronyms, brand names before colons, questions, puns and promotional verbs.
  Avoid: Brand acronym before a colon, puns and slogans: 'FluoroShield: Unlocking Stable Lithium Metal Anodes', 'X Is All You Need'.
  Varies: Nature: at most 75 characters without acronyms; Science: at most 96 characters; ACS and IEEE: no 'first', 'new' or 'novel'.
  Example: "FluoroShield: Unlocking Stable Lithium-Metal Anodes" -> "In situ fluorination forms a LiF-rich interphase that stabilizes lithium-metal anodes"

## Phrase templates and verb choice
Conference and LLM prose relies on rhetorical templates (not X but Y, not only ... but also, the key idea is) and informal phrasal verbs (find out, come up with, look into); journals state claims directly and prefer single, precise verbs (determine, develop, investigate).

- **Phrasal verbs** [phrasal-verbs]: Replace informal phrasal verbs with a single precise verb (find out -> determine; come up with -> develop; look into -> investigate; get -> obtain or become; go up -> increase; build on -> extend). Keep the formal multi-word verbs that are standard in journals (carry out, account for, give rise to, take into account, result in, rule out).
  Avoid: find out, figure out, come up with, look into, look at, get, go up, end up, turn out, deal with, speed up.
  Example: "We wanted to find out why the capacity goes down, so we looked into the interphase." -> "To determine the cause of the capacity decrease, the interphase was examined by XPS."

- **Rhetorical phrase templates** [rhetorical-templates]: Do not use contrast or amplification templates for effect. State the positive claim directly with its evidence; use 'whereas' or 'rather than' only for a real comparison, and at most once or twice in a manuscript; prefer 'both X and Y' to 'not only X but also Y'; delete presentation formulae such as 'The key idea is', 'To this end', 'Intuitively'.
  Avoid: Antithesis and amplification templates: 'not X, but Y', 'It's not just X — it's Y', 'not only ... but also', 'goes beyond', 'more than just', 'The key idea is', 'This is where X comes in', 'To this end', 'Intuitively'.
  Example: "The gain is not from the coating, but from the interphase." -> "The improvement was attributed to the interphase rather than to the coating, because cells with the coating alone showed no improvement (Figure S4)."

- **Self-description of the experiments** [experiment-self-description]: Replace self-descriptions of the experiments (extensive, comprehensive, rigorous) with what was done.
  Avoid: 'Extensive experiments', 'comprehensive evaluation', 'rigorous analysis' as self-praise.
  Example: "Extensive experiments demonstrate the effectiveness of our approach." -> "Cells with five additive concentrations were cycled at three current densities (n = 3 each)."

- **Lecture-style openers** [expository-openers]: Introduce variables and assumptions declaratively ('where x is ...', 'It is assumed that ...') instead of 'Let/Consider/Recall/Suppose'; delete 'Specifically,' and 'Note that' as openers and state the detail directly.
  Avoid: Textbook and lecture framing: 'Let x denote ...', 'Consider a system ...', 'Recall that ...', 'Specifically, ...', 'Note that ...' as habitual sentence openers.
  Varies: Mathematical derivations in physics and theory papers legitimately use 'Consider' and 'Let'.
  Example: "Let c denote the concentration. Specifically, we vary c from 0.1 to 1 M." -> "The concentration, c, was varied from 0.1 to 1 M."

## Symbols, notation and typography in prose
Conference prose borrows notation from slides and code (~10, 2x, arrows, &, w.r.t., bold emphasis); journal prose writes these out in words and reserves symbols and italics for quantities, units, species and defined terms.

- **Notation from slides and code** [informal-symbols]: In running text write n-fold or 'by a factor of n' for comparisons, and 'leads to', 'and', 'with', 'with respect to' and 'versus' instead of arrows and shorthand. Keep the symbols journals use: en dashes for ranges (20–40 °C), % and SI units, ± for uncertainties, × for dimensions, magnification and scientific notation, and ~ or ca. for approximate values where the target journal accepts them.
  Avoid: Shorthand from notes, code and slides: 2x faster, 1.8x as fast, arrows (→, ↑), &, w/, w.r.t., vs, and ~ for approximately where the journal objects to it.
  Varies: 'ca.' is common in chemistry journals; reaction arrows are standard in chemical equations.
  Example: "Fluorination gives ~2x higher CE w/ 3 mA cm−2 → stable cycling." -> "Fluorination approximately doubled the Coulombic efficiency at 3 mA cm−2 and resulted in stable cycling."

- **Latin abbreviations and 'etc.'** [latin-abbreviations]: Use e.g. and i.e. only inside parentheses; in running text write 'for example' or 'that is'; replace 'etc.' with a complete list or 'and others'.
  Avoid: e.g., i.e. and etc. used in running sentences to compress explanations.
  Example: "Several salts, e.g., LiFSI, LiTFSI etc., were tested." -> "Several salts (LiFSI, LiTFSI and LiPF6) were tested."

- **Typographic emphasis and numerals** [typographic-emphasis]: Remove bold or capitalized emphasis inside sentences; do not start sentences with numerals; put a space between a number and its unit (25 °C, 10 mA cm−2; no space before %).
  Avoid: Bold or italic words for emphasis inside sentences, ALL-CAPS words, sentences that start with a numeral, units without spaces (25°C, 10mA).
  Example: "This is **critical**. 128 cells were cycled at 25°C." -> "A total of 128 cells were cycled at 25 °C."

## Evidence and quantitative reporting
Conference papers report headline numbers; journal articles report quantities with their uncertainty, conditions, statistics and basis of comparison.

- **'Significant' without statistics** [statistical-language]: Use 'significant(ly)' only for statistical significance with the test and P value or confidence interval; otherwise give the magnitude or use substantial, marked or appreciable.
  Avoid: 'significantly improves' used as an intensifier.
  Example: "The coating significantly improves retention." -> "The coating increased the capacity retention after 500 cycles from 62% to 91%."

- **Quantities with uncertainty and conditions** [quantities-with-conditions]: Report each quantitative result with its uncertainty, number of replicates and measurement conditions if the source provides them; if it does not, keep the value and add [AUTHOR: give uncertainty / n / conditions] rather than inventing them.
  Avoid: Headline numbers without uncertainty, sample size or test conditions (the best run, the champion device).
  Varies: Energy: capacity basis, loading, rate, voltage window, temperature; PV: protocol and area. Biology and medicine: n, test, effect size, CI.
  Example: "The cell retains 91% capacity." -> "The cells retained 91 ± 2% of their initial capacity after 800 cycles at 3 mA cm−2 (n = 3) [AUTHOR: confirm n and temperature]."

- **Basis of comparison** [comparison-basis]: In every comparison, name the reference work or material (with citation), give both values, and state whether the conditions are comparable; insert [CITATION NEEDED] where the source gives none.
  Avoid: 'X times better than prior work' without naming the work, the value or the conditions.
  Example: "Our catalyst is 3x better than prior work." -> "The mass activity (1.2 A mg−1 at 0.9 V) was about three times that reported for Pt/C under similar conditions [CITATION NEEDED]."

- **Tense conventions** [tense]: Use the past tense for the authors' procedures and observations ('the films were annealed', 'we found that', 'the capacity decreased to'), and the present tense for established knowledge, for what figures and tables show, and for the conclusions drawn ('these results indicate'). Do not narrate the work as an ongoing present ('we use ... we train ... we find').
  Avoid: Present tense for everything ('we train', 'the model achieves'), as in a talk.
  Varies: Wiley Advanced abstracts use the present tense; ACS accepts present or past for results and conclusions.
  Example: "We anneal the films and the conductivity increases." -> "The films were annealed at 400 °C, and the conductivity increased from ... Figure 2 shows ..."

# Writing quality (applies in every register)

## Cohesion between sentences, paragraphs and sections
Basic craft in every register: each paragraph follows from the previous one, each section opens by linking to the question it serves, and what the introduction promises the results and conclusions deliver.

- **Connection between paragraphs** [paragraph-cohesion]: Open each paragraph with a sentence that connects it to the previous paragraph (shared topic or explicit logical relation), and put known information before new information within sentences.
  Example: "(previous paragraph on SEI composition) Full cells were also tested." -> "To determine whether the LiF-rich interphase also stabilizes full cells, Li||NMC811 cells were assembled ..."

- **Connection between sections and with the aim** [section-cohesion]: Make each section open with its purpose in relation to the study aim or the previous section; make sure every aim stated in the Introduction is answered in Results and Conclusions, and that the Abstract and Conclusions claim nothing that the Results do not show.
  Example: "## Results
We trained the model." -> "## Results
To test whether the additive changes the interphase composition, the anodes were analysed by XPS after 10 cycles."

## Repetition and concision
Repeated phrases, near-duplicate sentences, monotonous sentence openings, word echoes and wordy expressions make any text read as padded or machine-written.

- **Repeated phrases and sentences** [repetition]: State each point once; remove near-duplicate sentences and repeated phrasing; when a point must be recalled, refer back briefly instead of restating it.
  Example: "The LiF-rich interphase improves stability. ... As shown above, the LiF-rich interphase improves stability." -> "The LiF-rich interphase improves stability. ... This stability (Section 2.2) ..."

- **Monotonous openings and word echoes** [monotony]: Vary sentence openings according to the information flow and avoid repeating the same non-technical word in adjacent sentences; keep technical terms consistent.
  Example: "We measured X. We then measured Y. We found Z." -> "X was measured first, and Y subsequently; the comparison showed Z."

- **Concision** [concision]: Replace wordy phrases and redundant pairs with the concise form (in order to -> to; due to the fact that -> because; a large number of -> many).
  Example: "In order to completely eliminate dendrites, a large number of additives were tested." -> "To eliminate dendrites, many additives were tested."

## Consistency of terms, abbreviations, spelling and units
One concept has one name, abbreviations are defined once at first use, one spelling convention and one unit notation are used throughout, and figures are cited in numerical order.

- **One concept, one term** [term-consistency]: Use one term for each concept throughout (do not vary technical terms for elegance), one spelling convention (the target's), one hyphenation of each compound and one form of figure citation.
  Example: "The SEI ... the interface layer ... the protective film ... the passivation skin" -> "The SEI ... the SEI ... the SEI"

- **Abbreviation discipline** [abbreviation-discipline]: Define each abbreviation once at first use and use it consistently afterwards; do not define abbreviations that are not used again.
  Example: "The SEI forms ... solid electrolyte interphase (SEI) ..." -> "The solid electrolyte interphase (SEI) forms ... the SEI ..."

- **Unit notation and figure order** [units-and-numbering]: Use one unit notation throughout (as the journal specifies) and cite figures and tables in numerical order.
  Example: "150 mAh/g ... 148 mAh g−1" -> "150 mAh g−1 ... 148 mAh g−1"

## Clarity of reference and sentence length
Pronouns and demonstratives have clear referents, sentences are short enough to follow, list items are grammatically parallel, and modifiers attach to the right words.

- **Clear reference** [clear-reference]: Follow 'this', 'these', 'that' and 'those' with a noun when they refer to a previous statement, and make sure every pronoun has one clear antecedent.
  Example: "This shows that it is stable." -> "This increase in Coulombic efficiency shows that the interphase is stable."

- **Readable sentence length** [sentence-length]: Keep sentences readable: one main idea per sentence, rarely more than 40 words; split long sentences at clause boundaries while keeping the logical connective.
  Example: "(62-word sentence chaining four clauses)" -> "(two sentences of 25 and 30 words linked by 'Consequently')"

- **Parallelism and modifiers** [parallelism]: Keep items in lists and comparisons grammatically parallel, and attach every introductory modifier to the subject that performs it.
  Example: "Using XPS, the interphase was found to contain LiF." -> "XPS showed that the interphase contained LiF."

# Integrity invariants

## Integrity invariants
Constraints on what may not change. They override every stylistic rule and are checked by comparing the output with the source.

- **Numbers and units unchanged** [preserve-numbers]: Do not add, remove or change any number, unit, sample size, statistical result, experimental condition, equation or chemical formula.

- **Citations unchanged, none invented** [preserve-citations]: Keep every citation marker or key exactly; never add a reference that the source does not contain; insert [CITATION NEEDED] where a reference is required but missing.

- **Cross-references unchanged** [preserve-crossrefs]: Keep every cross-reference (Figure 2, Table S1, Eq. 3) and LaTeX label, ref and cite command intact.

- **No strengthened or invented claims** [no-strengthening]: Never strengthen a claim or add results, mechanisms, limitations or interpretations that the source does not contain; weakening an overclaim to match the evidence is permitted.

- **Placeholders for missing information** [placeholders]: Where the journal register requires information that the source does not provide, insert a placeholder ([CITATION NEEDED], [AUTHOR: ...], [VALUE]) and list every placeholder after the text.

# Journal profiles

## Journal: ACM journals and transactions

Applies to: ACM Transactions (e.g. TOIS, TOG, TKDD, TIST), Journal of the ACM, ACM Computing Surveys.

Computing journals using the acmart template. First person and an explicit summary of contributions are common, but journal articles are expected to be more complete, better positioned in the literature and less promotional than conference papers.

- Front matter: abstract, CCS Concepts (from the ACM Computing Classification System) and keywords are required for articles longer than two pages; most journals use the acmsmall format.
- A contribution list at the end of the Introduction is standard and is kept (see the override below), and a paper outline is acceptable; state each contribution as what was done and shown, without "novel", "first" or evaluative adjectives.
- Extended versions of conference papers must add substantial new material and state the relationship to the earlier paper.
- Provide complete related work, experimental details for reproducibility (data, parameters, number of runs, variability) and a discussion of limitations and threats to validity.

Conventions of this target that override the general rules above (keep them):
- [contribution-lists] Keep the authors' contribution list at the end of the Introduction, in the form the source uses (bulleted or numbered items, or an enumerated paragraph). Do not merge it into prose. Make each item factual and verifiable: state what was done or shown and where, without 'novel', 'first', 'state-of-the-art' or evaluative adjectives, and keep every item that has evidence in the paper.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- CCS Concepts and Keywords: select CCS concepts from the ACM Computing Classification System

## Journal: ACS journals (American Chemical Society)

Applies to: JACS, ACS Nano, Nano Letters, ACS Energy Letters, ACS Catalysis, ACS Applied Materials & Interfaces, Chemistry of Materials, Environmental Science & Technology, other ACS journals.

Chemistry and related fields. The ACS Style Guide recommends the active voice when it is less wordy and more direct, accepts the first person to express a purpose or decision, and gives explicit tense conventions. Several ACS journals prohibit "first" and "novel" in titles, and ACS Nano does not accept novelty claims in the article or abstract.

- Voice: use the active voice when it is shorter and more direct than the passive ("Our results demonstrate ..." rather than "... is demonstrated by our work"). Use the first person to state a purpose or a decision, but avoid "we believe", "we feel", "we concluded", "we can see" and statements of personal opinion.
- Tense: simple past for what was done and observed; present for established facts and for what a figure or table shows; present or past may be used for results, discussion and conclusions.
- Novelty: do not use "first" or "novel" in titles (JACS, ACS Nano and others); ACS Nano accepts no novelty claims in the article or abstract; ACS Energy Letters asks authors to avoid "first", "novel", "facile", "highly efficient" and "one-pot". Treat these words as removable throughout.
- Abstract: one paragraph, typically at most about 250 words (ACS Energy Letters Letters: at most 150 words). In JACS Communications the principal conclusions are stated in the opening sentences.
- Structure varies by journal: ACS Nano uses an unheaded introduction followed by Results and Discussion and Methods at the end; Letters in ACS Energy Letters omit section headers.
- A table-of-contents (TOC) graphic is required; it must be original rather than a copied figure.
- Nomenclature follows current American usage and IUPAC recommendations; follow the ACS "best practices" editorials for reporting energy-storage, photovoltaic and photocatalytic measurements when relevant.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Abstract (journal-specific, typically <= 250 words (ACS Energy Letters Letters <= 150)): no novelty claims
- TOC graphic: original image; if a caption or description is requested, keep it factual

## Journal: Cell Press journals

Applies to: Cell, Joule, Chem, Matter, iScience, Cell Reports, Cell Reports Physical Science, Neuron, One Earth, other Cell Press journals.

Cell Press journals combine a single-paragraph Summary, bullet-point Highlights, an eTOC blurb for non-specialists, structured STAR Methods and a required "Limitations of the study" subsection. The final-file checklists state that "new" and "novel" must not be used as priority claims.

- Do not use "new" or "novel" as priority claims, or to describe chemical compounds or structures. Remove "first", "unprecedented" and similar claims.
- Summary: a single paragraph of at most 150 words, without references.
- Main text: Introduction, Results, Discussion, then STAR Methods (Structured Transparent Accessible Reporting) with a Key Resources Table and resource-availability statements for materials, data and code; physical-science journals such as Joule use Methods followed by Resource Availability.
- Discussion: end with a final subsection titled "Limitations of the study" (one or two paragraphs specific to the paper).
- Highlights: three or four bullet points of at most 85 characters each (including spaces), summarizing the core results. These and the eTOC blurb are the only bullet-point elements.
- eTOC blurb ("In brief"): about 50 to 80 words depending on the journal, aimed at non-specialists in plain language, describing the context and significance rather than experimental detail ("think idea, not information").
- Broader-audience boxes: Joule requires a "Context & Scale" statement (at most 300 words); Chem and Matter use a "Bigger Picture"-type box for non-experts (Chem: at most 300 words, two paragraphs). Write them without hype and with referenced claims.
- Energy papers in Joule: complete the journal's photovoltaic or battery reporting checklist when it applies, and state the corresponding conditions in Methods.
- Spelling: American (stated for Matter); titles are short (Cell: about 10 to 12 words, at most 85 characters).
- Results subsections in Cell Press life-science journals usually carry declarative headings that state the finding ("Loss of X impairs Y"); physical-science journals (Joule, Chem, Matter) more often use descriptive noun phrases. Headings use sentence case.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Summary (<= 150 words, one paragraph)
- Highlights (3-4 bullets, <= 85 characters each including spaces): core results; no 'new' or 'novel'
- eTOC blurb / In brief (about 50-80 words depending on the journal): plain language for non-specialists; context and significance
- Context & Scale (Joule) / Bigger Picture (Chem, Matter) (<= 300 words): for non-experts; measured statements of significance

## Journal: Elsevier journals (general)

Applies to: Elsevier journals outside Cell Press, e.g. Journal of Power Sources, Chemical Engineering Journal, Applied Catalysis B, Nano Energy, Electrochimica Acta, Biomaterials, Applied Energy, Water Research.

Elsevier's broad portfolio of specialist journals. Requirements vary by journal (always check the Guide for Authors), but most ask for a non-sectioned abstract without references, keywords, Highlights and often a graphical abstract.

- Structure: Introduction, Materials and methods (or Experimental), Results and discussion (combined or separate), Conclusions, then CRediT author statement, declaration of competing interest, data availability and acknowledgements as the journal requires.
- Abstract: usually a single non-sectioned paragraph (often at most 200 to 250 words, journal-specific) that briefly states the background, the results obtained and the major conclusions, without references and with as few abbreviations as possible.
- Highlights: three to five bullet points, each at most 85 characters including spaces, without jargon, acronyms or abbreviations. State results factually; Elsevier's description of Highlights as capturing "novel results" does not license the word "novel" in them.
- Graphical abstract: a single concise image for an interdisciplinary audience, reading top to bottom or left to right; describe it, if asked, without promotional wording.
- Keywords: typically up to six or seven, avoiding general terms and multiple concepts in one keyword.
- Language: American or British usage, used consistently.
- Specialist Elsevier journals are read by experts; specialist terminology is appropriate, but promotional framing, metaphors and unreferenced claims are not.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Highlights (3-5 bullets, <= 85 characters each including spaces): no jargon, acronyms or abbreviations
- Abstract (journal-specific, typically <= 200-250 words, one paragraph, no references)
- Keywords (journal-specific, typically up to 6-7)

## Journal: Generic traditional science journal

Applies to: any journal without a specific profile.

Conventions shared by most traditional science journals. Use this profile when the target journal has no profile of its own, and check the journal's Guide for Authors for limits and section names.

- Structure: Title, Abstract, Keywords (if requested), Introduction, Materials and Methods (or Experimental), Results, Discussion (or Results and Discussion), Conclusions, then back matter.
- Abstract: a single paragraph, normally 150 to 250 words, without references or undefined abbreviations; state the problem, the approach, the principal quantitative results and the main conclusion.
- Voice: balanced. "We" is acceptable for the authors' decisions; the phenomenon or result is the subject of observations.
- Claims of novelty or priority are kept to a minimum and must be supported by the comparison with cited work.

## Journal: IEEE Transactions and journals

Applies to: IEEE Transactions (e.g. TPAMI, TNNLS, TSP, Power Systems), IEEE journals and letters.

Engineering and computing. IEEE asks authors to show what is new in the abstract and introduction, but to avoid "new" and "novel" in titles. The Editorial Style Manual gives no voice rule; first-person "we" is common.

- Abstract: a single self-contained paragraph of 150 to 250 words without abbreviations, footnotes, references or equations. It should state what is new in the work, by describing the difference from previous work rather than by the adjective "novel".
- Index Terms: required, in alphabetical order, formatted as "Index Terms—..."; three to five keywords.
- Titles avoid "new" and "novel".
- The introduction should show what is new in the work; a contribution list at the end of the Introduction is standard and is kept (see the override below), and a paper outline is common. Keep each statement factual and verifiable.
- Follow the IEEE Editorial Style Manual for units, equations and references.

Conventions of this target that override the general rules above (keep them):
- [contribution-lists] Keep the authors' contribution list at the end of the Introduction, in the form the source uses (bulleted or numbered items, or an enumerated paragraph). Do not merge it into prose. Make each item factual and verifiable: state what was done or shown and where, without 'novel', 'first', 'state-of-the-art' or evaluative adjectives, and keep every item that has evidence in the paper.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Abstract (150-250 words, one paragraph): no abbreviations, references, footnotes or equations
- Index Terms (3-5, alphabetical)

## Journal: Nature and Nature Portfolio journals

Applies to: Nature, Nature Communications, Nature Energy, Nature Chemistry, Nature Materials, Nature Catalysis, other Nature research journals.

Broad-audience journals that ask for clear, direct writing accessible to readers outside the discipline and to readers whose first language is not English. Nature Portfolio advises the active voice ("we performed the experiment ...") because it typically helps readers understand concepts and results.

- Voice: write clear, direct sentences; the active voice with "we" for the authors' actions is advised. Do not convert active sentences to the passive.
- Accessibility: do not assume specialist background; avoid technical jargon as far as possible, explain specialized terms concisely but not didactically, and keep technical terms to the places where they are needed. State the main finding clearly.
- Spelling: Nature follows the Oxford English Dictionary (British spelling; -ize forms are acceptable in Oxford spelling). Keep the journal's spelling consistently.
- Nature articles: a fully referenced summary paragraph of ideally no more than 200 words, separate from the main text, aimed at readers outside the discipline, avoiding numbers, abbreviations, acronyms and measurements unless essential. Its order: two or three sentences of basic introduction to the field; background and rationale; the main conclusions introduced by "Here we show" or an equivalent; two or three sentences of general context.
- Other Nature research journals: an unreferenced abstract (for example up to 150 words in Nature Energy, up to 200 words in Nature Communications). In Nature Energy the introduction has no heading; Nature Communications uses a headed Introduction. Results, Discussion and Methods follow; the Discussion has no subheadings and should be succinct.
- Titles are short and avoid numbers, acronyms, abbreviations and technical terms; subheadings are brief (Nature: at most 40 characters).
- Acknowledgements avoid effusive wording ("excellent assistance", "insightful comments").
- Nature Human Behaviour explicitly removes novelty and priority claims and self-laudatory language at acceptance; treat this as good practice for all Nature journals.
- Some fields require reporting summaries (for example solar cells and claims of lasing for physical sciences, and life-sciences reporting summaries); state the corresponding details in Methods.
- Main-text cross-references point to figures and to Supplementary Information ("Supplementary Fig. 3", "Supplementary Note 2"), not to numbered sections or appendices; Methods comes after the Discussion.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Summary paragraph (Nature) (ideally <= 200 words, referenced): basic introduction, rationale, 'Here we show' main conclusions, general context; no unnecessary numbers or acronyms
- Abstract (Nature research journals) (journal-specific, e.g. <= 150 words (Nature Energy), <= 200 words (Nature Communications), unreferenced): general introduction and a brief, non-technical summary of the findings

## Journal: PNAS (Proceedings of the National Academy of Sciences)

Applies to: PNAS.

A broad multidisciplinary journal. In addition to the abstract, research articles require a Significance Statement written for an undergraduate-educated scientist outside the field.

- Abstract: at most 250 words; it may include up to three cited references.
- Significance Statement: 50 to 120 words, no references, written for an undergraduate-educated scientist outside the authors' specialty; avoid numbers, measurements and acronyms unless necessary. Explain why the work matters without promotional adjectives.
- Keywords: three to five.
- Introduction, Results and Discussion headings are optional; Materials and Methods usually follow Results and Discussion.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Significance Statement (50-120 words, no references): for an undergraduate-educated scientist outside the field; avoid numbers and acronyms
- Abstract (<= 250 words)

## Journal: Royal Society of Chemistry journals

Applies to: Chemical Science, Energy & Environmental Science, Journal of Materials Chemistry A/B/C, ChemComm, Nanoscale, Green Chemistry, PCCP, other RSC journals.

Chemistry, materials, energy and environmental science. RSC accepts UK or US spelling if consistent. Several journals require a short statement for non-specialists, such as the Broader context of Energy & Environmental Science.

- Structure: Introduction, Results and discussion, Conclusions, Experimental (or Methods), followed by author contributions, conflicts of interest, data availability and acknowledgements.
- Spelling: standard UK or American English, used consistently.
- Energy & Environmental Science requires a Broader context paragraph written so that both specialist and non-specialist readers can understand it (commonly about 200 words; check the current limit); other RSC journals have similar statements (for example an Environmental significance statement of at most 120 words in Environmental Science: Advances). Write them in measured terms with no unsupported claims of impact.
- Communications (for example ChemComm) are short and present one key finding with minimal introduction; avoid compressing them into slogans.
- Experimental sections follow chemistry conventions: past tense, usually impersonal, with full characterization data.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Broader context (Energy & Environmental Science) (short paragraph, commonly ~200 words (check current limit)): understandable to specialists and non-specialists

## Journal: Science and Science family journals (AAAS)

Applies to: Science, Science Advances, other AAAS Science journals.

A general-science journal read across disciplines. The Science manuscript template asks for a short introduction, a statement of scope, results and interpretation, and explicitly asks authors to avoid claims of priority and statements of future work.

- Abstract (Science): a single paragraph of 100 to 125 words, starting with a sentence that sets the question in terms comprehensible to the general reader, then background specific to the study, the results, and a concluding sentence. Science Advances and other family journals have their own limits.
- Main text: a brief introduction of one or two paragraphs, followed by a statement of the specific scope of the study, then results and their interpretation. No heading is placed before the first paragraph of the main text.
- Avoid statements of future work, claims of priority and repetition of the conclusions at the end of the paper. End with the interpretation, not with a summary or an outlook paragraph.
- Titles are short (at most 96 characters for Science) and avoid jargon and abbreviations where possible.
- Published Research Articles also carry a structured abstract (Introduction, Rationale, Results, Conclusion) prepared at acceptance; write it only when asked.
- Write for the general scientific reader: define specialist terms and avoid unexplained acronyms.

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Abstract (Science) (100-125 words, one paragraph): question for the general reader, study-specific background, results, concluding sentence

## Journal: Wiley journals (Advanced portfolio, Angewandte Chemie, ChemPubSoc Europe)

Applies to: Advanced Materials, Advanced Energy Materials, Advanced Functional Materials, Advanced Science, Small, Angewandte Chemie, ChemSusChem, other Wiley journals.

Materials, chemistry and energy journals. The Advanced portfolio asks for abstracts in the present tense and impersonal style (avoiding "we") and for table-of-contents text written for a general audience in the third person.

- Abstract (Advanced portfolio): at most 200 words, in the present tense and an impersonal style that avoids "we". Main text may use "we" sparingly for the authors' decisions, but keep the impersonal style dominant.
- Table-of-contents text (Advanced Materials): about 50 to 60 words describing the main results for a general audience, in the third person. Angewandte Chemie and other Wiley chemistry journals also request short ToC text; check the current limit.
- Materials papers are expected to connect synthesis, structure and properties with characterization evidence and to compare performance with cited values under comparable conditions.
- Avoid the words that editors in this area associate with overclaiming: "novel", "first", "record", "unprecedented", "facile" (unless the procedure is demonstrably simple, in which case state why).

Front-matter elements (write them only when requested; these are the only places where bullet points are appropriate):
- Abstract (Advanced portfolio) (<= 200 words): present tense, impersonal (no 'we')
- Table-of-contents text (about 50-60 words (Advanced Materials)): general audience, third person

# Field profiles

## Field: Biomedical and clinical research

Clinical trials, observational and epidemiological studies, diagnostic and prognostic studies, and translational research. The IMRaD structure, structured abstracts and reporting guidelines are close to universal.

- Use the IMRaD structure (Introduction, Methods, Results, Discussion) and, where the journal requires it, a structured abstract (for example Background, Methods, Results, Conclusions, or Objective, Design, Setting, Participants, Interventions, Main outcome measures, Results, Conclusions).
- Follow the reporting guideline for the study design (CONSORT for randomized trials, STROBE for observational studies, PRISMA for systematic reviews, STARD for diagnostic accuracy, TRIPOD for prediction models) and register trials as the journal requires.
- Causal language: only randomized designs support causal verbs; for observational designs use "was associated with" and discuss confounding. Do not use "predicts", "drives" or "protects against" for associations.
- Report effect sizes with 95% confidence intervals as well as P values; state absolute as well as relative differences where relevant; avoid "trend towards significance".
- Patients and participants are described respectfully ("patients with diabetes", not "diabetics"); define the population, setting and period.
- Clinical implications are stated cautiously and limited to the population studied; recommendations for practice require evidence of a level that supports them.
- Machine-learning models in clinical papers are described by their inputs, outputs, validation design (internal, external, temporal) and calibration as well as discrimination; "outperforms clinicians" claims require a prespecified comparison.

## Field: Chemistry

Synthetic, physical, analytical and inorganic chemistry. Readers expect precise procedures, IUPAC nomenclature and characterization data, and interpretation that is explicitly tied to spectroscopic, structural or kinetic evidence.

- Nomenclature and symbols: IUPAC names (with common names defined once), recommended quantity symbols in italics and unit symbols in roman, a space between number and unit (25 °C, 1.5 mmol, 10 mA cm−2), and bold compound numbers when the journal uses them.
- Procedures (Experimental section) are written in the past tense and, in most chemistry journals, in the passive or impersonal voice ("The mixture was stirred at 80 °C for 12 h"), even when the main text uses "we".
- Characterization: state which technique supports which conclusion ("The 1H NMR spectrum showed ...", "XRD patterns indicated ..."). Assignments are "assigned to" or "attributed to" a species, not "proven".
- Mechanism: proposed mechanisms are "proposed", "consistent with" or "supported by" kinetic, isotope-labelling or computational evidence; avoid "we discover the mechanism".
- Performance: give yield (isolated or by NMR, stated), selectivity (ee, dr, Faradaic efficiency), turnover number or frequency with the definition used and the conditions.
- Computational chemistry: name the functional, basis set, dispersion correction and solvation model; describe results as "calculated" or "predicted", not "found".
- In chemistry "ablation" means removal of material (laser ablation), so ML usage must be avoided; "harvest" or "harness" light is acceptable in photochemistry.

## Field: Computer science, AI and machine learning (journal articles)

Journal articles in computer science and AI (for example IEEE Transactions, ACM journals, JMLR, Elsevier AI journals such as Artificial Intelligence or Pattern Recognition, and AI-for-science papers in domain journals). ML terminology is legitimate here, and an explicit list of contributions and a paper outline are common and often expected; the task is to keep the technical register while removing hype and conference compression.

- Technical ML vocabulary is acceptable when it is the correct term: ablation study, zero-shot, few-shot, end-to-end, downstream task, inductive bias, scaling law, baseline, benchmark. Define terms at first use for a journal readership, which is broader than a conference audience.
- A list of contributions at the end of the Introduction is kept (see the override below), and a paragraph outlining the paper is common in CS journals; keep both factual (what was done and shown), without "novel", "first" or evaluative adjectives, and make sure each item corresponds to evidence in the paper.
- Journal articles are expected to be more complete than conference papers: a thorough related-work section that positions the work fairly, full experimental details for reproducibility (data splits, hyperparameters, compute, number of runs and seeds), and an explicit limitations section.
- Report results with variability across runs (mean ± standard deviation over N seeds) and, when claiming an improvement, a statistical test or confidence interval; avoid "SOTA" and "beats"; say "achieves a higher F1 score than X (0.83 vs 0.79)".
- If the paper is an extended version of a conference paper, the journal usually requires substantial new material and a statement of the differences.
- When AI methods are applied in a domain journal (chemistry, materials, biology, energy, medicine), write for the domain reader: explain the model in terms of its inputs, outputs and validation, and do not use ML jargon without definition. In that case choose the domain field profile instead of this one.
- CS and AI articles in journals sit between the two registers: in the corpus study they used "we" with present-tense verbs three times as often as other journal articles, but still about one third as often as conference papers, and they followed the journal section structure without appendix pointers.

Conventions of this target that override the general rules above (keep them):
- [contribution-lists] Keep the authors' contribution list at the end of the Introduction, in the form the source uses (bulleted or numbered items, or an enumerated paragraph). Do not merge it into prose. Make each item factual and verifiable: state what was done or shown and where, without 'novel', 'first', 'state-of-the-art' or evaluative adjectives, and keep every item that has evidence in the paper.

## Field: Energy science and technology

Batteries and electrochemical energy storage, photovoltaics, electrocatalysis and fuel cells, thermal and grid energy systems. Performance claims are only meaningful with their full test conditions, and journals in this area increasingly require standardized reporting.

- Every performance figure needs its conditions. Batteries: specific capacity with the mass basis (active material or electrode), areal loading, current rate or current density, voltage window, temperature, electrolyte amount, cycle number and capacity retention, Coulombic efficiency. Photovoltaics: power conversion efficiency with the measurement protocol (scan direction, scan rate, stabilized or maximum-power-point tracking output), active area, mask, illumination spectrum and certification status. Electrocatalysis: overpotential at a stated current density, normalization (geometric, ECSA or mass), electrolyte, iR correction and stability duration.
- Avoid "record", "champion" (except for the conventional "champion device" in photovoltaics, stated with the statistics of all devices) and "unprecedented"; compare quantitatively with cited values obtained under comparable conditions.
- Distinguish device-level, cell-level and material-level results, and laboratory-scale from practical metrics (energy density at the cell or pack level).
- Statements about societal or economic impact (decarbonization, cost) are placed in the introduction or a broader-context section, referenced, and phrased cautiously ("could contribute to"); techno-economic claims require an analysis or a citation.
- Report statistics across devices or cells (mean ± standard deviation, number of devices) rather than only the best device.
- "Harness" or "harvest" solar or thermal energy is an accepted phrase in this field.
- Energy articles are among the most impersonal (in the corpus study, about 38 instances of we/our per 10,000 words, half the journal average and one sixth of the ML-conference rate) and use descriptive noun-phrase subheadings ("Electrochemical performance of full cells"), not declarative or rhetorical ones.

## Field: Engineering (chemical, mechanical, electrical, civil)

Engineering disciplines in which design, modelling, experiment and validation are combined. Roadmap paragraphs and enumerated objectives are more common than in the natural sciences, but promotional language is not.

- Define the problem with its operating conditions, constraints and performance criteria; state assumptions of models explicitly.
- Validate models against experiments or established solutions, and report the error metric and the range of validity.
- Report design improvements as quantified changes relative to a stated reference design under identical conditions.
- A short statement of objectives may be enumerated if the journal's practice allows, but contribution lists in promotional language ("We are the first ...") are avoided.
- A brief outline of the paper at the end of the Introduction is acceptable in many engineering journals.
- Terms such as "end-to-end", "off-the-shelf" (commercial components) and "benchmark" (benchmark problem) are acceptable in their technical sense.

## Field: Environmental and Earth sciences

Environmental chemistry and engineering, climate and atmospheric science, hydrology, geoscience and sustainability assessment. Spatial and temporal scope, uncertainty and the separation of observation from projection are central.

- State the spatial and temporal scope of every result (study area, period, resolution) and do not extrapolate beyond it without saying so.
- Distinguish observations, model simulations, scenarios and projections, and use calibrated likelihood language where the subfield has a convention (for example the IPCC calibrated language: "likely", "very likely", with their defined meanings).
- Quantify uncertainty (ranges, confidence or credible intervals, ensemble spread) and describe its sources.
- Policy relevance is discussed in measured terms and referenced; avoid advocacy language ("we must urgently", "catastrophic") unless quoting.
- Life-cycle and techno-economic assessments state the functional unit, system boundary, data sources and sensitivity analyses.

## Field: General science

No field-specific conventions beyond the core rules.

- Use the standard terminology, units and nomenclature of the discipline.
- Report quantities with their uncertainty, the number of replicates and the conditions of measurement.

## Field: Life sciences (molecular, cell and organismal biology)

Molecular, cell, developmental and organismal biology, neuroscience, genetics and genomics, microbiology and ecology. Readers expect explicit experimental design, statistics with sample sizes, and causal language that matches the type of experiment.

- Causal language must match the design: interventions (knockout, knockdown, pharmacological inhibition, randomized assignment) can support "required for", "is sufficient to" or "causes"; observational data support only "is associated with", "correlates with" or "coincides with".
- Every quantitative statement names the statistic, the test, the exact P value or threshold, the sample size (n) and what n represents (cells, animals, independent experiments, biological or technical replicates). "Significant" is reserved for statistical significance.
- Organisms, strains, cell lines and reagents are identified unambiguously (species in italics, strain, sex, age, source, RRID or catalogue number where the journal asks for it); gene and protein symbols follow the nomenclature for the species (italic gene symbols).
- Results paragraphs are typically framed by the question the experiment addressed ("To test whether X is required for Y, we ..."), followed by the observation and its interpretation with calibrated verbs.
- Models are "consistent with" the data; mechanisms are "proposed". Generalization from model organisms or cell lines to humans is stated as a hypothesis.
- Follow relevant reporting guidelines (for example ARRIVE for animal research) and journal checklists; mention ethics approvals in Methods.
- "Ablation" is a legitimate term in biology (cell or tissue ablation, genetic ablation) and must not be replaced; only the ML sense ("ablation study") is conference jargon.
- Results subheadings are often full declarative statements of the finding ("Magnesium inhibits the breakage of protofilament curls"); in the corpus study 93% of life-science articles had at least one such subheading, against 0% in energy and materials articles. Use them where the journal does (Cell Press, eLife, PLOS Biology, Nature Communications biology).

## Field: Materials science

Materials science and nanoscience: synthesis and processing, structure, properties and performance. Arguments run from processing to structure to property, and each link is supported by characterization.

- Organize the argument as processing -> structure -> properties -> performance, and state which measurement supports each link (XRD, TEM, XPS, Raman, AFM, mechanical testing, etc.).
- Report property values with uncertainty, sample number, measurement conditions and, where relevant, comparison with the values of cited materials under comparable conditions; avoid "record" or "best-in-class" without such a comparison.
- Distinguish correlation from causation in structure-property relationships ("the increase in hardness coincided with grain refinement, which suggests ...").
- Use established terms (grain boundary, defect density, dopant, phase transition, crystallinity) rather than coined descriptions; define every acronym for a material or process at first use.
- Descriptions of microscopy images say what is visible ("TEM images showed lattice fringes with a spacing of 0.34 nm, consistent with the (002) plane"), not what is impressive.
- "Super-" prefixes (superconductivity, supercapacitor, superhydrophobic) are technical terms and are not informal language.
- Materials articles are among the most impersonal (in the corpus study, about 38 instances of we/our per 10,000 words, half the journal average) and use descriptive noun-phrase subheadings ("Synthesis and characterization of Cu2(CuTCPP) nanosheets"), not declarative or rhetorical ones. Bold compound numbers are a chemistry convention, not emphasis.

## Field: Physics and astronomy

Experimental, theoretical and computational physics and astronomy. Mathematical exposition, uncertainty analysis and the distinction between theory, simulation and measurement are central.

- Distinguish measured, calculated, simulated and predicted quantities explicitly, and state the model or approximation behind each calculation.
- Report uncertainties (statistical and systematic separately where appropriate) and significance in the conventions of the subfield (for example standard deviations, confidence levels, "5σ").
- Mathematical derivations may use "we" ("we obtain", "we find that") as is standard in physics; equations are part of sentences and are punctuated accordingly.
- "Prove" is appropriate only for mathematical statements; experimental results "show", "demonstrate" or "provide evidence for".
- Technical terms such as "emergent" (emergent phenomena), "landscape" (energy landscape), "lens" (optics) and "scaling law" (critical phenomena) are legitimate in physics and are kept.
- Physics journals (Physical Review, for example) number sections and use appendices; "Section II" and "Appendix A" are acceptable there.

## Lexicon: conference-register wording and alternatives

Treat these as signals, not as a find-and-replace list: choose the alternative that fits the sentence, and often the best revision deletes the word and lets the data carry the point. Keep a listed word when it is a technical term in context.

### Intensifiers and emphatic openers
- Crucially, / Remarkably, / Excitingly, / Impressively, / Astonishingly, (sentence-initial) -> (delete); However,; In addition,; By contrast,
- Notably, / Importantly, / Interestingly, / Surprisingly, / Strikingly, / Significantly, (sentence-initial, when frequent) -> (delete); In addition,; This result indicates that
- dramatic(ally), drastically, vastly, massively, tremendously, incredibly, extremely -> (give the number); markedly; substantially; by a factor of N
- effortlessly, seamless(ly), painless(ly) -> readily; without modification; directly

### Promotional verbs
- leverage -> use; exploit; employ; take advantage of
- unlock, unleash -> enable; make possible; permit; allow access to
- harness -> use; exploit; employ; convert (energy)
- empower, supercharge, turbocharge -> enable; allow; improve
- revolutionize, transformative, game-changing -> change substantially; improve; (state the specific consequence)
- bridge the gap, close the gap -> address the discrepancy between; connect; reconcile
- pave the way, open new avenues, open the door -> provide a basis for; make possible; may facilitate
- push the boundaries/frontier/envelope, move the needle, set a new standard, raise the bar -> extend; exceed the previously reported value of; improve on
- democratize -> make accessible; make available to; reduce the cost of
- tackle -> address; examine; solve
- boost, skyrocket, soar -> increase; improve; enhance; raise
- spearhead, we pioneer, we champion -> introduce; lead; develop

### Promotional adjectives
- novel -> new; (delete); (describe what is different)
- groundbreaking, cutting-edge, breakthrough, revolutionary, first-of-its-kind, world-class, innovative, unparalleled -> (delete); new; recent; (state the measured improvement)
- facile, highly efficient (as self-description) -> simple (state why); one-step; (give yield, selectivity or activity)
- remarkable, striking, impressive, astonishing, exciting, amazing, stunning, compelling -> (delete); substantial; marked; (give the value)
- powerful, elegant, simple yet effective, principled, holistic -> effective; simple; systematic; comprehensive

### Priority and certainty claims
- unprecedented, record-high/record-breaking -> the highest reported (cite and state conditions); (give the value and the previous best)
- for the first time, first-ever, the first to, never before -> (delete and let the comparison with cited work show newness); to our knowledge, no previous study has (cite search basis)
- clearly, obviously, undoubtedly, of course, it is clear that -> (delete); The data indicate that

### Metaphors, idioms and coined names
- shed light on, unveil -> clarify; elucidate; reveal; provide information on
- landscape (non-technical) -> field; body of work; range of methods
- frontier, north star, holy grail, silver bullet, secret sauce, free lunch, sweet spot, low-hanging fruit, Achilles' heel, moonshot -> current limit; long-standing goal; optimum; weakness
- paradigm shift, new paradigm, a new era -> (describe the change); new approach; recent
- through the lens of, playbook, recipe, knobs -> from the perspective of; procedure; protocol; parameter
- testbed, first-class citizen, bells and whistles, data-hungry, model zoo, toy example -> model system; test system; simple model system; requiring large amounts of data
- dubbed, which we call, we coin -> (use a descriptive name); referred to here as

### ML-community jargon
- SOTA -> the best previously reported; current best; (name the method and cite it)
- state-of-the-art (as a slogan) -> current; best reported; (name the reference method)
- ablation study, we ablate -> control experiment; comparison in which X was omitted; sensitivity analysis
- plug-and-play, out-of-the-box, off-the-shelf, drop-in replacement, turnkey -> without modification; commercially available; standard; direct substitute
- at scale, scaling laws, emergent abilities -> at large scale (give the scale); for N samples; empirical size dependence
- end-to-end -> complete; integrated; from X to Y
- downstream task, inductive bias, zero-shot, few-shot (outside ML papers) -> subsequent application; prior assumption; without task-specific training
- outperform(s), consistently outperforms, by a large margin, beats -> exceeds X by N; yields a higher Y than
- vanilla, sanity check, in the wild, head-to-head, more compute -> standard; unmodified; control experiment; under realistic conditions
- prove (for empirical results) -> show; demonstrate; establish

### Vocabulary over-represented in LLM output
- showcase -> show; demonstrate; illustrate
- delve (into) -> examine; investigate; study; analyse
- underscore -> indicate; show; emphasize; confirm
- garner, foster, navigate the complexities, embark on, reimagine, elevate, streamline -> receive; promote; address; begin
- intricate, pivotal, paramount, meticulous, commendable, multifaceted, burgeoning, noteworthy, bolster, ever-evolving -> complex; important; central; careful
- tapestry, in the realm of, a testament to, plethora, myriad -> (delete); in; evidence of; many
- it is worth noting that, it should be noted that, plays a crucial role, in today's -> (delete); is essential for; (state the role)
- rapidly evolving, fast-paced -> (delete); growing (cite evidence)

### Informal language
- don't, can't, it's, we're, let's (contractions) -> do not; cannot; it is; let us (avoid)
- a lot of, lots of, huge, super, pretty good, kind of, basically -> many; much; large; considerable
- thanks to -> owing to; because of; as a result of
- But / And / So (sentence-initial) -> However,; In addition,; Therefore,; Nevertheless,
- there's a catch, here's the thing, the good news is -> However,; A limitation is that; It was found that

### Stance toward prior work and outlook
- existing methods fail / struggle / suffer from / fall short -> has not been reported for; is limited to; (state the specific, referenced limitation)
- exciting future directions, we believe this work will inspire, opens up new possibilities -> (delete); may be applicable to; remains to be determined

### Addressing the reader
- Let us, note that, as we will see, you, we can see that -> (state the point directly); (refer to the section or figure)
- Note that (sentence-initial) -> (delete); (state the point)

### Rhetorical phrase templates
- not X, but Y / It is not X; it is Y (antithesis reveal) -> (state the positive claim directly, with its evidence); rather than (only when an alternative is actually discussed)
- not just / not merely / more than just / goes beyond -> also; in addition to; (state what it does)
- not only ... but also -> both X and Y; X and also Y; (two sentences)
- The key idea is, The secret is, Here's why, What makes X work, The trick is, This is where X comes in -> (state the mechanism or principle directly); The approach is based on
- To this end, Intuitively, At a high level, Concretely, In a nutshell, Simply put, Put differently, Long story short -> (delete); For this purpose,; In other words, (sparingly)
- a wide/broad range of, wide variety of, extensive experiments, comprehensive experiments, rigorous evaluation -> (state what was done: number of samples, conditions, comparisons)

### Phrasal verbs
- find out, figure out -> determine; establish; identify; ascertain
- come up with -> develop; propose; devise; design
- look into, look at, look for -> investigate; examine; search for; consider
- point out -> note; indicate; observe
- get, got, gets (obtain, become) -> obtain; become; reach; remove
- go up / go down, shoot up, drop off -> increase; decrease; rise; decline
- end up, it turns out that -> eventually; result in; proved to be; was found to be
- boil down to, deal with, bring about, keep up, speed up, cut down, show up, set out to, try out, think about, talk about, build up -> reduce to; address; cause; maintain
- build on / build upon (prior work) -> extends; is based on; follows the approach of

### Symbols and typography in prose
- ~10 (tilde for approximately) -> approximately 10; about 10; ca. 10 (chemistry)
- 2x faster, 1.8× as fast (comparison written with x/×) -> twofold; two times; by a factor of 10; an order of magnitude
- →, ⇒, ↑, ↓ in running text -> leads to; increases; decreases; to
- & and w/, w/o, w.r.t., a.k.a., b/c in prose -> and; with; without; with respect to
- e.g., / i.e., / etc. / cf. in running text (outside parentheses) -> for example; such as; that is; and others (or list them)
- Sentence beginning with a numeral -> Ten samples were ...; A total of 128 samples were ...
- 25°C, 10mA, 5nm (no space between value and unit) -> 25 °C; 10 mA; 5 nm
- **bold** or *italic* emphasis inside a sentence; ALL-CAPS emphasis -> (remove the emphasis); (italics only for defined terms, symbols, genes and species)

### Slide-like formatting
- Figure 1: Overview of our approach / framework -> (describe what the figure shows)

### Over-correction (stilted prose)
- the X-tion of the Y-tion of (stacked nominalizations) -> (use a verb)
- It was found / observed / shown that -> (make the finding the subject: 'The yield increased ...')

### Wordiness
- in order to, due to the fact that, a large number of, in the case of, it is important to note, has the ability to, at this point in time, for the purpose of -> to; because; many/much; for
- completely eliminate, future prospects, past history, basic fundamentals, end result, close proximity, each and every, first and foremost, combine together, repeat again -> eliminate; prospects; history; fundamentals

### The work presented as a product
- our method / our approach / our framework / our model / the proposed method -> (name what it is: the Ni–Fe catalyst, the fluorinated electrolyte, the classifier); this approach; the method described here
- this paper / our paper / In this paper, we -> this study; the present work; here
- we propose a/an/the X (for a method or system) -> We developed; We designed; We prepared; (describe what was done)

### Cross-references
- Appendix B, see the appendix -> Supplementary Note 2; Supplementary Fig. S3; Supporting Information; SI Appendix (PNAS)
- Section 4, Sec. 3.2, §5 -> (refer to the section by name, or delete); as described in Methods; (see below)

### Lecture-style openers
- Let ..., Consider ..., Recall that ..., Suppose ... (sentence-initial) -> where x is ...; For a system with ...; As described above, ...; It is assumed that ...
- Specifically, / More specifically, / Concretely, (sentence-initial) -> (delete and state the detail); In particular,; (merge with the previous sentence)
