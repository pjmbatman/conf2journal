# conf2journal evaluation
LLM command: `claude -p`; max revision rounds: 2; LLM review: on.
Counts are errors/warnings/info. 'Before' is the input text (in draft mode, the notes themselves).

| Case | Target | Register before → after | Quality before → after | Integrity (after) | Rounds | Failed features after | must_keep missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| chemistry-abstract | acs/chemistry (rewrite) | 1/15/1 → 0/0/0 | 0/0/2 → 0/0/2 | 0/0/6 | 1 | - | - |
| clinical-discussion | generic/biomedical (rewrite) | 1/5/0 → 0/0/0 | 0/1/4 → 0/0/0 | 0/0/7 | 1 | - | - |
| cs-ai-intro | ieee/cs-ai (rewrite) | 0/9/7 → 0/0/2 | 0/0/1 → 0/0/1 | 0/0/6 | 1 | - | - |
| energy-draft | nature/energy (draft) | 0/3/12 → 0/1/0 | 0/0/7 → 0/0/2 | 3/0/13 | 2 | preserve-citations, typographic-emphasis | - |
| energy-intro | cell/energy (rewrite) | 6/16/9 → 0/0/0 | 0/0/2 → 0/0/2 | 0/0/11 | 0 | - | - |
| environmental-intro | elsevier/environmental (rewrite) | 4/9/9 → 0/0/1 | 0/0/3 → 0/0/2 | 0/0/7 | 0 | - | - |
| lifesci-results | cell/life-sciences (rewrite) | 0/9/10 → 0/0/0 | 0/0/0 → 0/0/1 | 0/0/5 | 1 | - | - |
| materials-results | wiley/materials (rewrite) | 0/11/3 → 0/1/1 | 0/0/3 → 0/0/3 | 0/0/6 | 2 | typographic-emphasis | - |
| physics-intro | nature/physics (rewrite) | 0/6/5 → 0/0/0 | 0/0/0 → 0/0/1 | 0/0/7 | 0 | - | - |

| Case | Metric | Before | After |
| --- | --- | --- | --- |
| chemistry-abstract | mean_sentence_length | 15.3 | 17.3 |
| chemistry-abstract | connectives_per_sentence | 0.14 | 0.14 |
| chemistry-abstract | we_initial_sentence_ratio | 0.14 | 0.14 |
| chemistry-abstract | adjacent_paragraph_overlap | None | None |
| chemistry-abstract | repeated_4grams_per_1000_words | 0.0 | 0.0 |
| clinical-discussion | mean_sentence_length | 13.2 | 18.1 |
| clinical-discussion | connectives_per_sentence | 0.11 | 0.2 |
| clinical-discussion | we_initial_sentence_ratio | 0.0 | 0.0 |
| clinical-discussion | adjacent_paragraph_overlap | 0.0 | 0.23 |
| clinical-discussion | repeated_4grams_per_1000_words | 25.21 | 0.0 |
| cs-ai-intro | mean_sentence_length | 11.2 | 17.5 |
| cs-ai-intro | connectives_per_sentence | 0.0 | 0.36 |
| cs-ai-intro | we_initial_sentence_ratio | 0.0 | 0.18 |
| cs-ai-intro | adjacent_paragraph_overlap | 0.0 | 0.1 |
| cs-ai-intro | repeated_4grams_per_1000_words | 0.0 | 0.0 |
| energy-draft | mean_sentence_length | 8.1 | 21.0 |
| energy-draft | connectives_per_sentence | 0.0 | 0.23 |
| energy-draft | we_initial_sentence_ratio | 0.0 | 0.23 |
| energy-draft | adjacent_paragraph_overlap | None | 0.37 |
| energy-draft | repeated_4grams_per_1000_words | 0.0 | 0.0 |
| energy-intro | mean_sentence_length | 10.4 | 19.8 |
| energy-intro | connectives_per_sentence | 0.0 | 0.62 |
| energy-intro | we_initial_sentence_ratio | 0.07 | 0.12 |
| energy-intro | adjacent_paragraph_overlap | 0.0 | 0.07 |
| energy-intro | repeated_4grams_per_1000_words | 0.0 | 0.0 |
| environmental-intro | mean_sentence_length | 8.8 | 20.3 |
| environmental-intro | connectives_per_sentence | 0.0 | 0.22 |
| environmental-intro | we_initial_sentence_ratio | 0.2 | 0.11 |
| environmental-intro | adjacent_paragraph_overlap | 0.0 | 0.09 |
| environmental-intro | repeated_4grams_per_1000_words | 0.0 | 0.0 |
| lifesci-results | mean_sentence_length | 12.8 | 17.4 |
| lifesci-results | connectives_per_sentence | 0.25 | 0.45 |
| lifesci-results | we_initial_sentence_ratio | 0.12 | 0.09 |
| lifesci-results | adjacent_paragraph_overlap | 0.11 | 0.33 |
| lifesci-results | repeated_4grams_per_1000_words | 0.0 | 0.0 |
| materials-results | mean_sentence_length | 8.7 | 13.3 |
| materials-results | connectives_per_sentence | 0.08 | 0.0 |
| materials-results | we_initial_sentence_ratio | 0.31 | 0.0 |
| materials-results | adjacent_paragraph_overlap | 0.29 | None |
| materials-results | repeated_4grams_per_1000_words | 8.85 | 0.0 |
| physics-intro | mean_sentence_length | 15.0 | 18.9 |
| physics-intro | connectives_per_sentence | 0.14 | 0.12 |
| physics-intro | we_initial_sentence_ratio | 0.14 | 0.0 |
| physics-intro | adjacent_paragraph_overlap | 0.0 | 0.0 |
| physics-intro | repeated_4grams_per_1000_words | 0.0 | 0.0 |
