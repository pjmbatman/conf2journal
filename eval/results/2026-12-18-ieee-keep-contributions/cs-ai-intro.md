<!-- cs-ai-intro: journal=ieee field=cs-ai mode=rewrite -->

## I. Introduction

Vision transformers have been widely adopted in computer vision [1, 2]. However, they require large amounts of training data, and training them from scratch on small datasets is difficult [CITATION NEEDED]. Data-efficient training methods have been proposed to address this requirement, but their effectiveness has not been shown for models with more than 100M parameters [3, 4].

In this study, we developed a knowledge-distillation method for vision transformers, referred to here as DeiT-Lite [AUTHOR: confirm the name, which resembles the existing DeiT method]. Instead of distilling the teacher's output logits, the method distills its attention maps. We expect attention-map distillation to account for most of the improvement [AUTHOR: point to the experiment that supports this, e.g., the ablation study in Section IV]. On ImageNet-1k, DeiT-Lite reached a top-1 accuracy of 82.9% [AUTHOR: give mean ± standard deviation and number of runs]. This accuracy is higher than that of the baselines we evaluated [AUTHOR: name the baselines and give their accuracies; cite them] and higher than the best previously reported result under comparable conditions [CITATION NEEDED; AUTHOR: verify this claim and state the conditions]. Training required 2.4-fold less compute [AUTHOR: specify the reference method and the compute measure, e.g., GPU-hours].

The main contributions of this work are as follows:
- We developed a distillation method for vision transformers that transfers attention maps rather than output logits from the teacher to the student.
- We evaluated the method on five benchmarks [AUTHOR: name the benchmarks] and conducted an ablation study of each component.
- We released the code and pretrained models [AUTHOR: give the repository URL].

The rest of this paper is organized as follows. Section II reviews related work, Section III describes the method, and Section IV reports the experimental results.

---

1. **Register:** I removed the metaphors and informal language: "taken the computer vision world by storm", "data-hungry", "nightmare", "dead-simple yet powerful", "recipe", the sentence-initial "But" and the contraction "they're". I replaced them with literal statements.
2. **Emphasis and framing:** I deleted "Crucially". I turned the claim that existing methods "struggle to scale" into a referenced statement: their effectiveness "has not been shown" beyond 100M parameters [3, 4].
3. **Weakened claim:** "beats all baselines by a large margin" now reads "higher than that of the baselines we evaluated". The baselines and their values still need to be added.
4. **Weakened claim:** I replaced "achieves SOTA" with a comparison to the best previously reported result. It carries a [CITATION NEEDED] and asks you to verify the claim and state the conditions.
5. **Weakened claim:** The colon reveal "Our key insight: distilling attention maps, not logits, is what matters" is now stated as an expectation. A placeholder asks you to point to the experiment that supports it.
6. **Coined name:** I kept DeiT-Lite but introduced it neutrally ("referred to here as"). I added a placeholder because the name resembles the existing DeiT method.
7. **Contribution list (IEEE override):** I kept it as bullets, but each item now states what was done. "We propose" became "We developed", and I dropped "extensive". I kept "ablation study" because it is a standard term in this field.
8. **Notation:** "2.4x reduction" became "2.4-fold less compute". All numbers (100M, 82.9%, 2.4, five), citations [1, 2] and [3, 4], and Sections II–IV are unchanged. I kept the paper outline because IEEE journals commonly include one.
9. **Placeholders inserted:**
   - two [CITATION NEEDED] markers (difficulty of training from scratch; best previously reported result);
   - an [AUTHOR] note to confirm the method name;
   - an [AUTHOR] note for evidence that attention-map distillation accounts for the improvement;
   - an [AUTHOR] note for the mean ± standard deviation and number of runs;
   - an [AUTHOR] note for the baseline names, accuracies and citations;
   - an [AUTHOR] note to verify the comparison with the best reported result and its conditions;
   - an [AUTHOR] note for the reference method and compute measure behind the 2.4-fold figure;
   - an [AUTHOR] note for the benchmark names;
   - an [AUTHOR] note for the repository URL.
