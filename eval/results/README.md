# Evaluation results

Each directory holds one run of `conf2journal eval`: the final text and notes per case (`<id>.md`), the full run report (`<id>.json`: rounds, findings, scorecard, review) and `summary.md`.

- `2026-12-18-baseline-claude`: `claude -p`, up to 2 revision rounds, LLM review on. Run before three harness false positives were fixed (citations reused in draft mode, digits inside compound names such as Me-4PACz, and the unit-spacing rule flagging the correct form "65 °C"); the model identified all three in its revision notes. The remaining failures in that summary (energy-draft, materials-results) are those false positives.
- `2026-12-18-corpus-calibrated`: the same settings after the corpus study (new rules for tense, self-reference, cross-references, lecture-style openers and heading case; calibrated symbol and template rules). All nine cases end with no register errors or warnings and no integrity errors or warnings. No `must_keep` string is missing, and every numeric change is a placeholder for the authors. The remaining findings are information-level:
  - cs-ai-intro: the roadmap and "ablation study" are tolerated for IEEE and cs-ai.
  - Several cases: abbreviations defined but not reused in a short passage, and the label inside combined placeholders such as `[CITATION NEEDED; AUTHOR: ...]` read as an undefined abbreviation. The placeholder case was a harness false positive and was fixed after this run.
- `2026-12-18-ieee-keep-contributions`: the cs-ai-intro case (IEEE/cs-ai) after the IEEE profile was set to keep the contribution list. The list stays as bullets; only its wording is made factual ("We propose" → "We developed", "extensive" removed). The earlier run had merged it into prose.
