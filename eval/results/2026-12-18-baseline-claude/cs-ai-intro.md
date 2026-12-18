<!-- cs-ai-intro: journal=ieee field=cs-ai mode=rewrite -->

## I. Introduction

Vision transformers (ViTs) have been widely adopted for computer vision tasks [1, 2]. However, ViTs typically require large amounts of training data, and training them from scratch on small datasets remains difficult [CITATION NEEDED]. Data-efficient training methods have been proposed to reduce this requirement, but the methods in [3, 4] have not been shown to scale beyond 100M parameters.

In this study, we examine whether knowledge distillation from attention maps can improve the data efficiency of ViTs. We propose a distillation procedure, referred to here as DeiT-Lite, in which the student is trained to match the teacher's attention maps rather than its output logits. Our results suggest that distilling attention maps contributes more to the student's accuracy than distilling logits [AUTHOR: specify the comparison, for example the ablation study, that supports this statement]. On ImageNet-1k, DeiT-Lite reached a top-1 accuracy of 82.9% [AUTHOR: give mean ± standard deviation and number of runs or seeds], which is higher than that of the baselines evaluated in this study [AUTHOR: name the strongest baseline, give its accuracy and cite it], while reducing the training compute by a factor of 2.4 [AUTHOR: state the reference method and the compute measure, for example GPU-hours]. We evaluated the method on five benchmarks and report an ablation study of each component. The code and pretrained models are publicly available [AUTHOR: add repository URL].

The rest of this paper is organized as follows. Section II reviews related work, Section III presents the method, and Section IV reports the experiments.

---

Revision notes

1. Contribution list: We removed the sentence "The contributions of this paper are as follows" and folded the three contributions into the paragraph that states the aim, approach and principal findings. IEEE accepts a short contribution summary, but the reviewer flagged this one, so it is now continuous prose.
2. Ablation description: We restored the source wording, "an ablation study of each component". The previous draft said each component was "removed in turn", which describes a leave-one-out design the source does not state. If the study used that design, the authors can describe it explicitly.
3. Coined name: We introduce DeiT-Lite neutrally ("referred to here as DeiT-Lite"). We removed "dead-simple yet powerful" and "recipe", and replaced "Our key insight" with a hedged statement ("Our results suggest").
4. Leaderboard language: We replaced "beats all baselines by a large margin" and "achieves SOTA" with a comparison against the baselines evaluated in the study, and added placeholders for the missing values and citations. We kept "baseline" and "ablation study" because they are standard technical terms in this field.
5. Weakened claims: "distilling attention maps, not logits, is what matters" became "results suggest … contributes more … than distilling logits". "SOTA … beats all baselines by a large margin" became "higher than that of the baselines evaluated in this study". "Existing data-efficient methods struggle to scale beyond 100M parameters" became "have not been shown to scale beyond 100M parameters".
6. Hype and metaphors: We removed "taken the computer vision world by storm", "data-hungry", "nightmare" and "Crucially", and replaced them with literal statements.
7. Notation: "2.4x reduction" is now "by a factor of 2.4". All numbers (100M, 82.9%, 2.4, five benchmarks) and citations ([1, 2], [3, 4]) are unchanged.
8. Roadmap: We kept the roadmap paragraph because IEEE journals commonly include one.
9. Placeholders inserted:
   - [CITATION NEEDED] for the difficulty of training ViTs on small datasets
   - [AUTHOR: specify the comparison … that supports this statement]
   - [AUTHOR: give mean ± standard deviation and number of runs or seeds]
   - [AUTHOR: name the strongest baseline, give its accuracy and cite it]
   - [AUTHOR: state the reference method and the compute measure …]
   - [AUTHOR: add repository URL]
