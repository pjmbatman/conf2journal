<!-- cs-ai-intro: journal=ieee field=cs-ai mode=rewrite -->

## I. Introduction

Vision transformers have been widely adopted in computer vision [1, 2]. However, they require large amounts of training data, and training them from scratch on small datasets remains difficult [CITATION NEEDED]. Several data-efficient training methods have been developed to address this requirement, but their effectiveness has been limited for models with more than 100M parameters [3, 4] [AUTHOR: verify that the cited works support this characterization].

In this study, we develop a knowledge distillation procedure for vision transformers, referred to here as DeiT-Lite, in which the student is trained to reproduce the attention maps of the teacher rather than its output logits. On ImageNet-1k, DeiT-Lite reaches a top-1 accuracy of 82.9%, compared with [VALUE] for the best previously reported method [CITATION NEEDED] under the same training conditions [AUTHOR: specify model size, training schedule and number of runs, and give mean ± standard deviation]. The procedure also reduces training compute by a factor of 2.4 [AUTHOR: specify the reference method and the compute measure, for example GPU-hours].

The main contributions of this study are as follows. We develop the attention-map distillation procedure described above for vision transformers. We evaluate the procedure on five benchmarks [AUTHOR: name the benchmarks] against [AUTHOR: name the baseline methods], and we report an ablation study of each component of the procedure [AUTHOR: confirm how the components were ablated]. Code and pretrained models are publicly available [AUTHOR: provide repository URL].

The remainder of this paper is organized as follows. Section II reviews related work, Section III describes the distillation procedure, and Section IV reports the experimental results.

---

Revision notes

1. Citation counts now match the source. Citations [1, 2] and [3, 4] each appear once, and the placeholder that repeated "[3, 4]" now reads "[AUTHOR: verify that the cited works support this characterization]".
2. Removed the rationale I had added in the previous draft ("on the premise that the attention maps carry the information most relevant to data-efficient training"). Also removed the added sentence about existing distillation methods transferring logits, with its [CITATION NEEDED]. The source's contrast now appears only as "rather than its output logits".
3. Removed the added description of the ablation ("each component ... is removed in turn to determine its effect on accuracy"). The text keeps the source's wording, "an ablation study of each component", and adds [AUTHOR: confirm how the components were ablated].
4. The first contribution now points back to the procedure described in the second paragraph instead of explaining it again.
5. Weakened claims:
   - "Struggle to scale beyond 100M parameters" became "effectiveness has been limited for models with more than 100M parameters".
   - "Beats all baselines by a large margin and achieves SOTA" became a comparison with a named reference method, with a [VALUE] placeholder.
   - The "key insight" statement is now a factual description of the method.
6. Removed self-evaluation and metaphor: "dead-simple yet powerful", "recipe", "taken the computer vision world by storm", "nightmare", "data-hungry" and "Crucially". The coined name DeiT-Lite is kept and introduced neutrally.
7. The contribution list is now prose. The outline paragraph and numbered sections are kept, because IEEE and CS journals accept both. "Ablation study" is kept because it is a legitimate technical term in this field.
8. "2.4x reduction" became "reduces ... by a factor of 2.4". All numbers are unchanged: 100M, 82.9%, 2.4, five.
9. Placeholders inserted:
   - [CITATION NEEDED], twice: the difficulty of training on small datasets, and the best previously reported method.
   - [VALUE]: the comparison accuracy.
   - [AUTHOR: verify that the cited works support this characterization]
   - [AUTHOR: specify model size, training schedule and number of runs, and give mean ± standard deviation]
   - [AUTHOR: specify the reference method and the compute measure, for example GPU-hours]
   - [AUTHOR: name the benchmarks]
   - [AUTHOR: name the baseline methods]
   - [AUTHOR: confirm how the components were ablated]
   - [AUTHOR: provide repository URL]
