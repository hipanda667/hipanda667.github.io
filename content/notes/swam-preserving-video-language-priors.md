---
title: "The Role of Language in Pretraining: Notes on SWAM"
subtitle: "Direct translation of my original Chinese note: Language在预训练中的作用"
date: "2026-12-17"
category: "wam"
category_label: "World-Action Models"
tags: ["WAM", "SWAM", "Video Pretraining", "Language Grounding", "OOD Generalization"]
reading_time: "3 min read"
featured: true
source_title: "Language在预训练中的作用"
source_url: "https://www.xiaohongshu.com/explore/6b2400e5000000000401be42"
excerpt: "Sharing a very interesting paper (SWAM) examining how much pretrained video-language capability survives action training, from both data-side caption richness and model-side architecture decoupling."
---

Sharing a very interesting piece of work: recent discussions around World-Action Models (WAM) mostly focus on architecture—such as how to fuse video and action streams, or whether to generate future frames at inference time. Yet a more fundamental question has rarely been answered: **after introducing action training, how much of the language–video capability learned during video pretraining is still preserved?**

**SWAM**, released jointly by Shanghai Jiao Tong University, Shanghai Innovation Institute, and Noematrix, investigates this question from both the data and model sides—studying how to preserve this prior and extend it into generalizable robot control.

## 1. Data Side: Increasing the Richness and Diversity of Language Supervision

Based on roughly 47,000 hours of multi-source data, the team re-segmented sub-tasks using Qwen and Seed and annotated them with three levels of detail (*Brief / Medium / Detailed*) for action descriptions, plus scene and lighting descriptions.

The results show that more detailed descriptions yield higher success rates in randomized scenes:
- **Brief:** `47.20%`
- **Medium:** `49.60%`
- **Detailed:** `53.52%`
- **Detailed + Environment/Lighting description:** `55.04%`

Meanwhile, clean-scene success rates remained almost unchanged (`83.60%` to `83.92%`), showing that language quality primarily drives **out-of-distribution generalization**.

Motivated by this, the team audited open-source robot datasets and found extreme instruction homogeneity: **145,000 trajectories corresponded to only 592 unique instructions**. Merely applying synonym paraphrasing lifted randomized-scene success from `50.80%` to `54.96%`, and rewriting per-trajectory detailed descriptions raised it further to `56.16%`.

## 2. Model Side: The Action Branch Does Not Directly Read Language

The model uses **Wan2.2-TI2V-5B** as the video branch paired with a randomly initialized Action DiT in a dual-stream MoT structure. Language enters *only* the video branch via cross-attention, while the action branch reads video tokens through layer-wise shared masked attention to obtain language information indirectly.

The authors argue that adding a newly initialized, unpretrained text pathway directly to the action branch can interfere with reusing the video branch's pretrained semantics. Empirically, randomized-scene success rates were:
- **Single-stream architecture:** `52.56%`
- **Standard dual-stream architecture:** `52.48%`
- **Removing the text pathway from the action branch:** `57.36%`

While the VLA community already has quite a few *"what matters"* studies, the WAM field is still mostly in an architecture-exploration phase. Together, these two sets of results from the data and model sides point to the same conclusion: **WAM generalization depends mainly on preserving video-pretraining priors, rather than adding extra modules.**
