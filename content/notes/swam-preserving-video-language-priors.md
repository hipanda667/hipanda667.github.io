---
title: "The Role of Language in Pretraining: Notes on SWAM"
title_zh: "Language在预训练中的作用"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档"
date: "2026-12-17"
note_id: "6b2400e5000000000401be42"
category: "wam"
category_label: "World-Action Models"
category_label_zh: "世界动作模型 (WAM)"
tags: ["WAM", "SWAM", "Language", "Pretraining"]
reading_time: "3 min read"
likes: "5"
featured: true
source_title: "Language在预训练中的作用"
source_url: "https://www.xiaohongshu.com/explore/6b2400e5000000000401be42"
excerpt: "Sharing a very interesting paper (SWAM) examining how much pretrained video-language capability survives action training, from both data-side caption richness and model-side architecture decoupling."
excerpt_zh: "上海交大、上海创智学院与穹彻智能推出的 SWAM：从数据侧语言描述丰富度与模型侧去掉动作分支文本通路两方面，研究如何保住视频预训练先验。"
---

Sharing a very interesting piece of work: recent discussions around World-Action Models (WAM) mostly focus on architecture—such as how to fuse video and action streams, or whether to generate future frames at inference time. Yet a more fundamental question has rarely been answered: **after introducing action training, how much of the language–video capability learned during video pretraining is still preserved?**

**SWAM**, released jointly by Shanghai Jiao Tong University, Shanghai Innovation Institute, and Noematrix, investigates this question from both the data and model sides—studying how to preserve this prior and extend it into generalizable robot control.

1. **Data side: increasing the richness and diversity of language supervision.** Based on roughly 47,000 hours of multi-source data, the team re-segmented sub-tasks using Qwen and Seed and annotated three levels of detail (*Brief / Medium / Detailed*) for action descriptions plus scene and lighting descriptions. The results show that more detailed descriptions yield higher randomized-scene success rates: `47.20%`, `49.60%`, `53.52%` across the three tiers, reaching `55.04%` after adding environment descriptions. Clean-scene success remained almost unchanged (`83.60%` to `83.92%`), indicating that language quality primarily drives out-of-distribution generalization. Motivated by this, the team checked open-source robot datasets and found severe instruction homogeneity: **145,000 trajectories corresponded to only 592 instructions**. Simple synonym paraphrasing alone lifted randomized-scene success from `50.80%` to `54.96%`, and rewriting per-trajectory detailed descriptions pushed it further to `56.16%`.
2. **Model side: the action branch does not directly read language.** The model uses `Wan2.2-TI2V-5B` as the video branch paired with a randomly initialized Action DiT in a dual-stream MoT structure. Language enters only the video branch via cross-attention, while the action branch reads video tokens through layer-wise shared masked attention to obtain language information indirectly. The authors argue that adding a newly initialized, unpretrained text pathway directly to the action branch may interfere with reusing the video branch's existing semantics. Empirically, randomized-scene success rates for single-stream and standard dual-stream structures were `52.56%` and `52.48%`, rising to `57.36%` after removing the action branch's text pathway.

The VLA field already has quite a few *"what matters"* studies, while the WAM direction is still mainly in an architecture-exploration phase. Together, these two results from the data and model sides point to the same conclusion: **WAM generalization relies primarily on preserving video-pretraining priors, rather than adding extra modules.**

<!-- ZH_ORIGINAL -->

帮转一篇很有意思的工作：近期关于世界动作模型（WAM）的讨论多集中在架构上，如视频与动作如何融合、推理时是否生成未来画面。但一个更基础的问题少有人回答：视频预训练获得的语言–视频能力，在引入动作训练后还能保留多少？上海交大联合上海创智学院和穹彻智能推出的 SWAM 围绕这一问题，从数据和模型两侧研究如何保住这份先验，并将其扩展为可泛化的机器人控制能力。

① 数据侧：提升语言监督的丰富度与多样性。团队基于约 47,000 小时多源数据，用 Qwen 和 Seed 重新切分子任务，并标注三档详细程度（Brief / Medium / Detailed）的动作描述及场景、光照描述。结果显示，描述越详细，随机场景成功率越高：三档依次为 47.20%、49.60%、53.52%，加入环境描述后达到 55.04%。干净场景成功率则几乎不变（83.60% 至 83.92%），说明语言质量主要作用于分布外泛化。据此，团队检查了开源机器人数据，发现指令严重单一：14.5 万条轨迹仅对应 592 条指令。仅做同义改写，随机场景成功率即从 50.80% 升至 54.96%；改为逐条轨迹的详细描述后，进一步升至 56.16%。

② 模型侧：动作分支不直接读取语言。模型以 Wan2.2-TI2V-5B 为视频分支，接入随机初始化的动作 DiT，组成 MoT 双流结构。语言仅通过交叉注意力输入视频分支，动作分支通过逐层共享的掩码注意力读取视频 token，间接获取语言信息。作者认为，若为动作分支新增未经预训练的文本通路，可能干扰对视频分支已有语义的复用。实验中，单流与标准双流结构的随机场景成功率分别为 52.56% 和 52.48%，去掉动作分支的文本通路后升至 57.36%。

VLA 领域已有较多"what matters"类研究，而 WAM 方向仍以架构探索为主。上述两组结果从数据和模型两侧指向同一结论：WAM 的泛化主要依赖于保持视频预训练先验，而非增加模块。
