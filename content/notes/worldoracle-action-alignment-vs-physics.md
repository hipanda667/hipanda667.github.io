---
title: "Does Action Alignment Equal Physical Understanding? Notes on WorldOracle"
title_zh: "动作对齐等于物理理解吗？"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-10-21"
note_id: "6ad8ba4100000000330189dc"
category: "wam"
category_label: "World-Action Models"
category_label_zh: "世界动作模型 (WAM)"
tags: ["ACWM", "WorldOracle", "Physical Understanding", "World Models"]
reading_time: "5 min read"
likes: "26"
featured: true
source_title: "动作对齐等于物理理解吗？"
source_url: "https://www.xiaohongshu.com/explore/6ad8ba4100000000330189dc"
excerpt: "Reading WorldOracle (arXiv:2610.18826): why action-conditioned world models achieve high arm-trajectory alignment (89.4) yet fail at object motion (45.4) and physical state correctness (60.26)."
excerpt_zh: "精读 WorldOracle（arXiv:2610.18826）：为什么动作条件世界模型能把机械臂轨迹对齐到 89.4，却对被操作物体对齐仅 45.4、物理状态正确性仅 60.26。"
---

Action-Conditioned World Models (ACWM), a major branch of World Models, typically build on video generation models conditioned on robot actions to predict how the environment evolves. Downstream WAMs can then rely on those predictions to generate actions—so the quality of predicted future observations directly impacts downstream action quality.

But **how should we evaluate the quality of these predicted videos?** Given the same initial observation and action trajectory, an ACWM can easily produce a visually plausible rollout that contradicts reality—for example, hallucinating a successful fruit grasp when the real robot actually misses.

Today's paper, **WorldOracle (`arXiv:2610.18826`)**, fills part of this gap by directly evaluating ACWMs against paired real-world execution trajectories.

For robotic manipulation, a world model needs to guarantee two things:
1. **Reasonable arm motion trajectories:** Visually coherent arm movement matching the input action sequence (no teleporting or wild artifacts).
2. **Faithful physical interaction:** Realistic physical dynamics without impossible glitches (objects randomly teleporting or dropping), especially accurate contact interaction between the gripper and manipulated objects.

## WorldOracle's Evaluation Metrics

1. **Physical State Correctness:** Measures whether the predicted manipulation outcome matches real-world physical state—segmenting generated videos into interaction clips bounded by outcome keyframes and scoring them with VLM-generated physical criteria (e.g., *"the green cup is grasped by the gripper"*).
2. **Interaction Spatial Alignment:** Extracts **DINOv3** features inside annotated robot-arm, human-hand, and object masks and matches them against predicted frames across time, rewarding models whose action-relevant entities stay accurately localized relative to real trajectories.

## Surprising Finding: High Action Alignment $\neq$ Accurate Physics

Intuitively, if a model tracks arm motion accurately, physical interaction outcomes should improve too. Yet **WorldOracle finds that strong action alignment does not guarantee correct physical outcomes**:
- **GE-Sim 2.0** scores `73.49` on Interaction Spatial Alignment and `96.96` on multi-view action consistency, yet only **`60.26`** on Physical State Correctness.
- Splitting Interaction Spatial Alignment into **robot arm vs. manipulated object** makes the gap even starker: on AgiBot G2, **Cosmos 3** achieves **`89.4`** on robot-arm alignment but only **`45.4`** on the manipulated object!

Why does this happen? Current video-generation losses don't distinguish easy global motion from contact-critical physics. The robot arm occupies a large, predictable visual pattern that models can memorize directly from kinematics without grasping friction or gravity. By contrast, contact events happen in small local pixel regions over brief instants—a tiny millimeter offset between gripper and object decides whether the object lifts, slips, or stays still—yet barely registers in global video-reconstruction loss.

That is where world modeling truly earns its keep: **our ultimate goal is not a model that generates pretty future videos, but a model that understands how actions change the physical world and uses that understanding to make better decisions.**

<!-- ZH_ORIGINAL -->

动作条件世界模型（ACWM）作为 WM 的一个主要分支，通常基于视频生成模型，引入动作条件来预测环境的变化。下游可以再结合 WAM 来生成动作，模型生成未来观测的质量就相对影响了后续动作生成的质量。那么如何评测这些视频质量？

这是一个相对明显的空白。今天介绍的论文 **WorldOracle（`2610.18826`）** 补充了一部分，直接通过与配对的真实世界执行轨迹进行对比来评估 ACWM。

对于机器人操作，模型应该需要保证两点：
1. 能够生成准确的动作轨迹图像，最起码看起来是相对合理的运动视频，机械臂没有乱飞，和输入数据差不多的轨迹；
2. 真实的物理交互，不会有很逆天的现象（某个物体突然动了一下、物品突然掉落等），并且更加强调 robot 对被操作物体的变化，夹爪能够正确夹取到物体、物体能正确移动。

## WorldOracle 的评价指标

- **物理状态正确性**：衡量预测的操作结果是否与真实物理状态一致——把生成视频切分成不同交互片段，取结果关键帧，通过 VLM 对每个关键帧生成物理状态判定标准（例如“绿色杯子被夹爪抓住”）进行打分。
- **交互空间对齐**：提取已标注机械臂、人手和物体掩码区域内的 **DINOv3** 特征，与预测观测中的特征匹配；实体在整个时间序列中位置越接近真实世界，得分越高。

## 核心发现：动作对齐不等于物理理解

从直觉上讲，如果模型能让生成的动作轨迹和真实轨迹对齐，交互性能应该也会提升。但是 WorldOracle 发现：**较强的动作对齐能力并不能保证正确的物理结果**。
- **GE-Sim 2.0** 的交互空间对齐和多视角动作一致性得分分别达到 **73.49** 和 **96.96**，但它的物理状态正确性相对较低，只有 **60.26**。
- 更进一步，将交互空间对齐拆分为**机械臂**和**被操作物体**两部分后发现，模型对机械臂的空间对齐普遍远强于物体：例如 **Cosmos 3** 在 AgiBot G2 上的机械臂空间对齐得分达到 **89.4**，而物体只有 **45.4**！

为什么模型会表现出这种差异？一个可能的原因是目前的视频生成训练目标并没有充分区分这两类能力。机械臂运动在视频中占比大、模式相对稳定容易拟合，无需真正理解摩擦力、重力也能背轨迹拟合；相比之下，接触状态变化发生在局部区域、持续时间短（夹爪与物体之间很小的接触偏差就决定物体是被抬起、滑落还是静止），在整体视频生成损失中却未必获得足够关注。

这可能也是世界建模真正有价值的地方：我们最终追求的不是一个能够生成未来视频的模型，而是一个能够理解动作将如何改变世界，并利用这种理解做出更好决策的模型。（本篇后面部分进行了 GPT 润色）
