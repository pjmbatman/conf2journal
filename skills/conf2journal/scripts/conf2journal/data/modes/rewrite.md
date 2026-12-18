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
