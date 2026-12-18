# Design notes

## The problem

When asked to write a paper, general-purpose LLMs tend to produce the register of machine-learning conference papers: first-person announcements ("We propose ..."), short topic-first sentences, emphatic adverbs ("Crucially", "Remarkably"), dynamic verbs (leverage, unlock, bridge), a bulleted list of contributions at the end of the Introduction, metaphors and coined names. This is plausibly a consequence of the large share of arXiv ML papers in their training data. Researchers who submit to traditional science journals (Elsevier, RSC, ACS, Wiley, Springer Nature, Cell Press, AAAS ...) then have to rewrite the style by hand. Studies of word frequencies in the scientific literature have also documented a sharp post-2023 increase in words that LLMs over-use (for example "delve", "showcase", "underscore", "intricate", "pivotal"); see `docs/conventions.md` for references.

## What the tool changes, and what it does not

The target is the *promotional and compressed* register, not the first person. Several major publishers recommend the active voice: Nature Portfolio advises that using the active voice ("we performed the experiment ...") typically helps readers better understand concepts and results, and the ACS Style Guide recommends the active voice when it is more direct. Others differ: the Wiley Advanced portfolio asks for impersonal abstracts that avoid "we". Making every sentence passive would therefore be wrong for many targets. Voice is a per-target option (active, balanced, passive) with a default per journal profile.

The tool rewrites wording, sentence structure and paragraph organization. It never changes data, numbers, citations or the scope of claims, and it does not do journal-specific formatting (reference styles, templates). Missing information is marked with placeholders rather than invented.

## Architecture: a harness around a feature catalogue

```
src/conf2journal/data/
  features.toml                 THE CATALOGUE: dimensions and features (register | quality | integrity),
                                each with conference habit, journal convention, rule, examples,
                                target variation, checks (lint:/integrity:/metric:) and a review question
  core.md                       purpose statement
  modes/draft.md, rewrite.md    task procedures
  lexicon.toml                  regex lexicon (wording, phrasal verbs, templates, symbols, wordiness ...)
  journals/*.toml, fields/*.toml  target profiles (conventions + severity adjustments)
src/conf2journal/
  doc.py         document model: headings, paragraphs, list items, sentences (Markdown/LaTeX/plain)
  lint.py        register checks: lexicon + structure + headings
  quality.py     writing-quality checks: cohesion, redundancy, consistency, clarity, figure order
  integrity.py   source vs output: numbers, citations, cross-references, LaTeX keys, placeholders
  catalog.py     loads the catalogue; maps findings to features; scorecard; rules text; review rubric
  compose.py     system prompts (role + target + procedure + catalogue rules + profiles + lexicon)
  harness.py     check(); CommandLLM; run(): generate -> check (+ review) -> feedback -> revise
  evaluate.py    evaluation cases (eval/cases) -> eval/results
  cli.py, mcp_server.py
```

The loop:

1. The prompt is generated from the catalogue, the mode procedure and the target profiles.
2. The model's draft is checked: register lint, quality checks and integrity comparison with the source.
3. Optionally, the same or another model scores the judgement features with the rubric.
4. Every finding is mapped to a catalogue feature and fed back in a revision prompt.
5. The loop stops when no warning, error or zero score remains, or after N rounds.

Tests enforce three things:

- Every feature has at least one check or a review question.
- Every rule maps to a feature.
- Every reference in the catalogue exists.

The prompts and the checks therefore cannot drift apart.

## Profiles

A target is the combination of a journal profile and a field profile. The journal profile supplies house conventions (voice preference, spelling, abstract and front-matter elements, section structure, policies on novelty claims); the field profile supplies disciplinary conventions (reporting of conditions and statistics, causal language, nomenclature, technical terms that must not be "corrected"). Where they conflict, the journal profile wins, and the user's explicit instructions win over both, except for the integrity constraints.

Profiles also adjust the linter: `relax` lowers the severity of a rule or category by one level, `ignore` removes it, `strict` raises it. For example the cs-ai field relaxes ML jargon and roadmap paragraphs, which are normal in CS journals; the energy field relaxes "harness" (as in harnessing solar energy); the biomedical field makes priority claims stricter.

A profile can also **keep** a catalogue feature with a `[[keep]]` entry (feature id and an instruction). The general rule is then overridden everywhere: the prompt states the override in the target block, the feature's deterministic checks are switched off, the review rubric does not score it, and the scorecard reports it as `kept`. IEEE, ACM and the cs-ai field keep the contribution list at the end of the Introduction this way; hype inside the list (*novel*, *first*, *state-of-the-art*) is still flagged.

## The linter

The linter is a set of regular expressions (from `lexicon.toml`) plus structural rules (contribution lists and bullets, roadmap paragraphs, run-in bold headings, colon reveals, rhetorical questions, fragmented sentence runs, "significant" without statistics, em-dash density, "We"-initial sentence ratio against the chosen voice). Code, math, citation commands, URLs and comments are masked before matching. It is deliberately conservative and reports severities rather than rewriting: it exists so that a model (or a person) can verify a draft or rewrite, and so that the tool can be evaluated.

## Evidence and validation

The catalogue began with style guides and with the habits LLMs show when they write papers. It was then compared with a corpus of 63 ML conference papers and 74 journal articles ([`research/corpus_study/`](../research/corpus_study/)), which was used in three ways:

1. **New rules** for the largest measured differences: tense of the authors' own procedures, the work presented as a product (*our method*, *this paper*, *we propose a*), appendix and numbered-section pointers, lecture-style openers, and Title Case headings. Feature entries carry an `evidence` field with the measured rates, which appears in [`features.md`](features.md).
2. **Calibration.** Rules were relaxed or capped where the corpus shows that journals use a form as much as conference papers do, or more:
   - Symbols such as `~`, `×`, `%` and `±`.
   - *Not X but Y* and *not only … but also*, which are rare in both corpora and are flagged only when repeated.
   - Em dashes, *This/These* openers and *may*.
   - *We*, which is capped rather than removed.
3. **Validation of the checker.** `validate_linter.py` runs every rule on both corpora and reports, per rule, the share of papers flagged in each corpus and an AUC ([`linter_validation.md`](../research/corpus_study/linter_validation.md)). A register rule that flags many human journal articles is either a false positive, which is fixed and covered by a regression test in `tests/test_corpus_rules.py`, or a field-dependent convention, which becomes an `info` finding or a profile setting. Quality rules are expected to fire in both corpora. Methods sections and back matter are exempt from the repetition, abbreviation and lexicon rules that misfire on reagent lists and templated characterisation data.

## Extending

- Add a term: append a `[[term]]` to `lexicon.toml` with a test in `tests/test_lint.py` that it fires on a positive example and not on a legitimate technical use. If the corpus is available, rerun `validate_linter.py` and check the term's docfreq in journal articles.
- Add a journal or field: add a TOML file in `data/journals` or `data/fields` (see existing files for the schema), cite official sources in `sources`, then run `python scripts/build.py` and `pytest`.
