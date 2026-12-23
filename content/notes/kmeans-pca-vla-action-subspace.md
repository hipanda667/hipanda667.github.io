---
title: "K-Means + PCA Analysis Works Surprisingly Well on VLA"
subtitle: "Direct translation of my original Chinese note: K-means+pca的分析对vla好有效！"
date: "2026-10-25"
category: "interpretability"
category_label: "Interpretability & Representations"
tags: ["VLA", "Action Subspace", "K-Means", "PCA", "LIBERO-Goal"]
reading_time: "3 min read"
featured: true
source_title: "K-means+pca的分析对vla好有效！"
source_url: "https://www.xiaohongshu.com/explore/6adcf0400000000033034ca7"
excerpt: "Applying K-Means + PCA visualization separately to VLA video layers and action layers across four LIBERO-Goal tasks reveals clear task separation in video layers but overlapping cross-task activations in the action head."
---

Recently I have been learning visualization and representation-analysis techniques. Following Prof. Sida Liu's K-Means + PCA analysis, I ran a visualization on a VLA model and found the results very interesting.

I split the VLA into three parts: the **video layers**, the **action layers**, and the **joint full model**. I selected four different tasks from **LIBERO-Goal** (*Open drawer*, *Push plate*, *Bowl on plate*, *Bottle on rack*), collected their activations, ran K-Means to form four clusters ($K = 4$), and projected them into 2D via PCA to see what structure exists in the model's activation space.

Originally, I wanted to mimic Prof. Liu's analysis of how Qwen organizes Monday through Sunday—checking whether the discovered clusters cleanly match semantic task identities. For VLA, however, it turned out somewhat differently.

Looking at the video-layer plots (one colored by ground-truth task, one colored by K-Means cluster): the clusters themselves separate very cleanly. When colored by task, some tasks fall into different clusters and occasionally overlap slightly, yet overall the **video activations still clearly separate different tasks**, whether viewed by task label or by cluster assignment.

In the **action layers**, however, things look completely different. The clusters themselves are no longer cleanly separated, and **the activation spaces of different tasks overlap substantially**.

Does this mean the action head may have a **cross-task shared activation space**? The video layers partition activations into distinct spaces according to the task, yet after the action head consumes these relatively distinct representations, it produces similar and overlapping activations.

Could this be one source of pretraining generalization? If so, we shouldn't only increase the diversity of the action space—we should also increase the diversity of input prompts and tasks.

*(Note: I originally titled this post "Does the action head have a cross-task shared activation space?" before softening the title to reflect the exploratory nature of this visualization.)*
