---
title: "Can WAMs Grow Stronger with Data Scale? Notes on GE-Act 2.0"
title_zh: "WAM能随着数据增长而变强吗？"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-09-10"
note_id: "6aa184e1000000002900c529"
category: "wam"
category_label: "World-Action Models"
category_label_zh: "世界动作模型 (WAM)"
tags: ["WAM", "GE-Act 2.0", "Emergence", "Scaling", "Representation Analysis"]
reading_time: "5 min read"
likes: "20"
featured: true
source_title: "WAM能随着数据增长而变强吗？"
source_url: "https://www.xiaohongshu.com/explore/6aa184e1000000002900c529"
excerpt: "Reading GE-Act 2.0 (arXiv:2609.05588): scaling WAM pretraining from 300h (17.1%) to 30k hours (44.1%) without fine-tuning, SVP + COAE architecture, and why success rate is a coarse thresholded readout."
excerpt_zh: "精读智元 GE-Act 2.0（arXiv:2609.05588）：不微调零样本评测从 300h（17.1%）到 3 万小时（44.1%）的规模涌现、SVP 与面向控制的 COAE 设计，以及为什么不能只看粗糙的成功率指标。"
---

Today's paper: **`arXiv:2609.05588` (GE-Act 2.0 by AgiBot)**.

Thinking about why World-Action Models (WAM) suddenly got so hot this year: one big reason is **data scarcity and supervision density**. Real-robot teleoperation trajectories for VLA are expensive, and pure trajectory imitation provides low-dimensional action supervision. By contrast, WAMs leverage video generation to learn physical dynamics from unlabeled videos and use an inverse dynamics model (IDM) to infer actions—turning every trajectory into high-dimensional future-state supervision.

Still, if WAM seemingly has the ingredients LLMs had, why haven't we seen a true "GPT-3 moment" yet? Can WAM really exhibit **emergence**?

Back in 2023, *Are Emergent Abilities of Large Language Models a Mirage?* (`arXiv:2304.15004`) argued that apparent emergence is largely an artifact of discontinuous evaluation metrics: internal representations improve smoothly all along, but binary task accuracy stays at `0` until capability crosses a threshold and jumps to `1`.

I think the exact same thing happens in robotics. **GE-Act 2.0** tests this explicitly—stating upfront that they use **zero-shot evaluation without fine-tuning** as the primary measure of pretraining capability *(and no LIBERO!)*:
- **Overall zero-shot SR scales smoothly with data:** `17.1%` at `300h` $\rightarrow$ `27.3%` at `5,000h` $\rightarrow$ **`44.1%`** at `30,000h`.
- **Single-task 0-to-1 jumps:** On tasks like *Straighten*, the `5k`-hour checkpoint still scores `0%`, then jumps directly to **`30%`** at `30k` hours as previously impossible skills become executable.

## Architectural Highlights

Most current WAMs adopt generic multi-step video generators (like Wan) built for visual reconstruction fidelity rather than robot control or standalone IDM training. GE-Act 2.0 introduces two tailored components:
1. **Single-step Video Planner (SVP):** Generates a future latent state in a single forward pass—producing multiple candidate future states to maintain broad action-space coverage aligned with IDM pretraining.
2. **Control-Oriented Autoencoder (COAE):** Rather than encoding pixel-perfect reconstruction details irrelevant to control, COAE learns a highly compressed latent space retaining the information needed for both action generation and visual prediction.

## Afterthought: Why I Care So Much About Representation Analysis

Evaluating methods solely by final success rate often hides real algorithmic progress—especially in academic labs that cannot train at 30k-hour scale. **Success rate is an extremely coarse, discrete, thresholded readout.** A better algorithm may already be shaping much stronger internal representations, yet without massive data scale those improvements haven't crossed the binary "task success" threshold yet. That is a major reason why I care increasingly about **representation analysis**.

<!-- ZH_ORIGINAL -->

今天的论文：`2609.05588`（智元机器人带来的模型 **GE-Act 2.0**）。

想了想为什么 WAM 今年能突然这么火起来，其中有一条原因：具身很缺数据，VLA 需要的真机轨迹采集起来特别宝贵，而且传统 VLA 主要训练信号来自低维动作监督；相比之下，WAM 引入未来视觉预测，使每条轨迹同时提供高维的状态变化监督，可能更强地塑造与物理变化相关的 representation。

## WAM 真能涌现吗？

2023 年有一篇 `2304.15004`《*Are Emergent Abilities of Large Language Models a Mirage?*》认为，涌现效应大部分是评价指标造成的——模型内部表征一直在提高，只是当指标采用离散对/错打分时，能力达到阈值后 0 才突然变成 1。

对于 robot 我感觉也是一样的。**GE-Act 2.0** 在 Intro 中专门强调：**本文将不进行 fine-tuning 的评测作为衡量预训练能力的主要指标（没有 LIBERO！）**。结果非常直观：
- 总体零样本成功率随数据规模稳步上升：**300h 为 17.1%，5000h 达到 27.3%，30,000h 达到 44.1%**；
- 单个任务表现出从 0 到 1 的跃迁：比如 *Straighten* 任务，5k 小时 ckpt 还是 0%，到了 3w 小时直接变成 **30%**。

## 模型架构亮点

当前大部分 WAM 直接复用通用多步视频生成模型（Wan 等），并非专门针对 robot 或单独训练 IDM。GE-Act 2.0 做了两点专门设计：
1. **一步生成规划器（SVP）**：只用一次前向传播就生成多个候选未来 latent 状态，保留广泛的动作空间覆盖并与 IDM 预训练对齐；
2. **面向控制的自编码器（COAE）**：放弃纯为像素重建质量服务的编码空间，学习高度压缩、同时保留动作生成与视觉预测信息的潜在空间。

## 后话

这可能也是我最近越来越在意 **representation analysis** 的原因。机器人领域习惯最终只看 success rate，但 **success rate 本身就是一个极其粗糙、离散、带阈值的 readout**。一个方法可能早就在改变模型内部的表示，只是模型规模和数据规模还没有把这种差异推过“任务成功”的阈值。
