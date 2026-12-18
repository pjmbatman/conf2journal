# Evaluation results

Each directory holds one run of `conf2journal eval`: the final text and notes per case (`<id>.md`), the full run report (`<id>.json`: rounds, findings, scorecard, review) and `summary.md`.

- `2026-12-18-baseline-claude`: `claude -p`, up to 2 revision rounds, LLM review on. Run before three harness false positives were fixed (citations reused in draft mode, digits inside compound names such as Me-4PACz, and the unit-spacing rule flagging the correct form "65 °C"); the model identified all three in its revision notes. The remaining failures in that summary (energy-draft, materials-results) are those false positives.
