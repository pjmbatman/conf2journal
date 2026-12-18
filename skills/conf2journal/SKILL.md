---
name: conf2journal
description: Draft or rewrite scientific manuscript text (abstracts, introductions, results, discussions, highlights, cover-letter-style summaries) in the register of traditional peer-reviewed journals such as Elsevier, Nature, Science, Cell Press, ACS, RSC, Wiley, PNAS, IEEE and ACM journals, instead of ML-conference style (hype words like "leverage", "unlock", "Crucially", "novel", bullet-point contribution lists, punchy fragments, metaphors). Use whenever the user asks to write, polish, edit, "journal-ize", de-hype or proofread manuscript prose for a journal submission, or asks to convert NeurIPS/ICML/ICLR-style text into chemistry, materials, energy, biology, medicine, physics, environmental, engineering or CS journal style.
---

# conf2journal

This skill makes manuscript prose read like a traditional journal article. It removes the promotional, compressed and metaphor-driven habits of ML conference writing; it does not force the passive voice, and it never changes the science.

## 1. Establish the task

Determine from the request (ask only if it cannot be inferred):

- Mode: **rewrite** (the user supplies text to convert or polish) or **draft** (the user supplies notes, results, figures or an outline and wants sections written).
- Target journal: match it to a profile in `references/journals/` by publisher or journal name (for example "Joule" -> `cell`, "Journal of Power Sources" -> `elsevier`, "JACS" -> `acs`, "Nature Energy" -> `nature`). If nothing matches, use `generic`.
- Field: match it to a profile in `references/fields/` (chemistry, materials, energy, life-sciences, biomedical, physics, environmental, engineering, cs-ai, generic). An AI method applied to a chemistry or biology problem and submitted to a domain journal takes the domain field, not `cs-ai`.
- Voice: the journal profile's default unless the user specifies active, balanced or passive. Nature, ACS and Cell Press journals favour the active voice; do not convert "we" sentences to the passive unless the user or the profile asks for it.
- Spelling: the profile default, or keep the spelling of the input.

## 2. Load the guidance

Read, in this order:

1. `references/rewrite.md` or `references/draft.md` (the task procedure)
2. `references/core.md` (the rules shared by all targets, including the integrity constraints)
3. `references/journals/<journal>.md` and `references/fields/<field>.md`
4. `references/lexicon.md` (conference-register wording and alternatives)

Alternatively, run `python scripts/c2j.py prompt --mode rewrite --journal <id> --field <id>` to print all of the above for a target as a single text.

## 3. Write

Apply the procedure. The essentials:

- Phenomena, materials, organisms and results are the subjects of observations; "we" is used for the authors' actions where the voice setting allows it.
- Explicit causal and conditional connectives instead of chains of short sentences; no emphatic openers, promotional verbs, evaluative adjectives, metaphors or coined method names.
- Verbs calibrated to evidence (demonstrate > indicate > suggest > may); "significant" only with statistics; no priority claims without verification.
- Introductions follow the funnel from broad context to the specific gap and end with the aim and principal finding in prose; no bulleted contribution lists unless the field profile (cs-ai, engineering) permits them.
- Front-matter elements (Highlights, Significance Statement, Broader context, eTOC blurb) only when asked, to the profile's limits.

Integrity constraints override everything: do not add, remove or change data, numbers, units, statistics, conditions, equations, formulas or citations; do not invent references or results; insert `[CITATION NEEDED]` or `[AUTHOR: ...]` placeholders where information is missing; never strengthen a claim; keep LaTeX commands and citation keys intact.

## 4. Check

Save the draft to a temporary file and run the linter with the same target:

```bash
python scripts/c2j.py lint --journal <id> --field <id> --fail-on never draft.md
```

Revise every `error` and every `warning` unless the flagged word is a legitimate technical term in context (for example "ablation" in surgery, "significant" next to a P value, "landscape" in "energy landscape"). `info` findings are prompts to reconsider, not mandatory changes. The linter needs only the Python standard library (Python 3.11 or later). If Python is unavailable, check the text manually against `references/lexicon.md`.

Also verify by comparison with the input that every number, unit, citation marker and cross-reference is unchanged.

## 5. Respond

Return the text in the user's markup (Markdown, LaTeX or plain text), followed, unless the user asked for the text only, by:

- rewrite: "Revision notes", at most ten items: main categories of change, every placeholder inserted, every claim weakened;
- draft: "Author checklist": every placeholder and every interpretation the authors should confirm.

Answer in the language the user writes in, but keep the manuscript text in English unless asked otherwise.
