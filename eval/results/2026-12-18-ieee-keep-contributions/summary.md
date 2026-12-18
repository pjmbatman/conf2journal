# conf2journal evaluation
LLM command: `claude -p`; max revision rounds: 2; LLM review: on.
Counts are errors/warnings/info. 'Before' is the input text (in draft mode, the notes themselves).

| Case | Target | Register before → after | Quality before → after | Integrity (after) | Rounds | Failed features after | must_keep missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cs-ai-intro | ieee/cs-ai (rewrite) | 0/5/7 → 0/0/3 | 0/0/1 → 0/0/0 | 0/0/9 | 0 | - | - |

| Case | Metric | Before | After |
| --- | --- | --- | --- |
| cs-ai-intro | mean_sentence_length | 11.2 | 13.7 |
| cs-ai-intro | connectives_per_sentence | 0.0 | 0.07 |
| cs-ai-intro | we_initial_sentence_ratio | 0.0 | 0.07 |
| cs-ai-intro | adjacent_paragraph_overlap | 0.0 | 0.38 |
| cs-ai-intro | repeated_4grams_per_1000_words | 0.0 | 0.0 |
