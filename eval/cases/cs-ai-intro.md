+++
id = "cs-ai-intro"
journal = "ieee"
field = "cs-ai"
mode = "rewrite"
description = "ML journal introduction (IEEE TPAMI): contribution list and roadmap may stay, ML terms may stay; hype, SOTA and 'beats' must go."
must_keep = ["82.9%", "ImageNet"]
+++
## I. Introduction

Vision transformers have taken the computer vision world by storm [1, 2]. But they're data-hungry: training them from scratch on small datasets is a nightmare. Crucially, existing data-efficient methods struggle to scale beyond 100M parameters [3, 4].

In this paper, we propose DeiT-Lite, a dead-simple yet powerful distillation recipe. Our key insight: distilling attention maps, not logits, is what matters. DeiT-Lite beats all baselines by a large margin and achieves SOTA on ImageNet-1k with 82.9% top-1 accuracy, a 2.4x reduction in training compute.

Our contributions are as follows:
- We propose attention-map distillation for vision transformers.
- We conduct extensive experiments on five benchmarks and an ablation study of each component.
- We release code and pretrained models.

The rest of this paper is organized as follows. Section II reviews related work, Section III presents the method, and Section IV reports experiments.
