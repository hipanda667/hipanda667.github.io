---
title: "K-Means + PCA Analysis Works Surprisingly Well on VLA"
title_zh: "K-means+pca的分析对vla好有效！"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档"
date: "2026-10-25"
note_id: "6adcf0400000000033034ca7"
category: "interpretability"
category_label: "Interpretability & Representations"
category_label_zh: "可解释性与表征"
tags: ["VLA", "Action Subspace", "K-Means", "PCA", "LIBERO-Goal"]
reading_time: "3 min read"
likes: "234"
featured: true
source_title: "K-means+pca的分析对vla好有效！"
source_url: "https://www.xiaohongshu.com/explore/6adcf0400000000033034ca7"
excerpt: "Applying K-Means + PCA visualization separately to VLA video layers and action layers across four LIBERO-Goal tasks reveals clear task separation in video layers but overlapping cross-task activations in the action head."
excerpt_zh: "模仿 K-means + PCA 可视化方法对 VLA 的 video 层与 action 层做对比分析，发现 video 层按任务清晰分离，而 action 头呈现跨任务重叠的激活空间。"
---

Recently I have been learning visualization and representation-analysis techniques. Following Prof. Sida Liu's K-Means + PCA analysis, I ran a visualization on a VLA model and found the results very interesting.

I split the VLA into three parts: the **video layers**, the **action layers**, and the **joint full model**. I selected four different tasks from **LIBERO-Goal**, collected their activations, ran K-Means to form four clusters ($K = 4$), and projected them into 2D via PCA to see what structure exists in the model's activation space.

Originally, I wanted to mimic Prof. Liu's analysis of how Qwen organizes Monday through Sunday—checking whether the discovered clusters cleanly match semantic task identities. For VLA, however, it turned out somewhat differently.

Looking at the video-layer plots (one colored by ground-truth task, one colored by K-Means cluster): the clusters themselves separate very cleanly. When colored by task, different tasks fall into different clusters and occasionally overlap slightly, yet overall the **video activations still clearly separate different tasks**, whether viewed by task label or by cluster assignment.

In the **action layers**, however, things look completely different. The clusters themselves are no longer cleanly separated, and **the activation spaces of different tasks overlap substantially**. Does this mean the action head may have a **cross-task shared activation space**? The video layers partition activations into distinct spaces according to the task, yet after the action head consumes these relatively distinct representations, it produces similar and overlapping activations.

Could this be one source of pretraining generalization? If so, we shouldn't only increase the diversity of the action space—we should also increase the diversity of input prompts and tasks.

*(Edit: I softened the original title, which was "Does the action head have a cross-task shared activation space?")*

<!-- ZH_ORIGINAL -->

最近在学一些可视化的表达方法，模仿刘思达老师的 k-means + PCA 针对 VLA 做了一个可视化，感觉很有意思。

我对一个 VLA 区分成了 video 层、action 层，以及联合起来的完整模型三者。然后我选取了 LIBERO-Goal 的四个不同的 task 作为对象，生成激活参数之后做 K-means 生成四个 cluster，具体的理论可以看看刘老师的博客，总之 PCA 投影到二维，然后我们看模型激活空间的结构有什么规律。

本来我是想要模仿刘思达老师的 Qwen 对星期一到星期天的分析的，看看能不能区分出的 cluster 的语义也是在一起的，但是我发现对于 VLA 好像不是这样。

图一是用 task 着色，图二是用 cluster 着色，可以从图二看见 cluster 区分得很明显，但是看图一，其实不同的 task 处在不一样的 cluster，有的甚至重合，可是对于不同的 task，video 的激活还是能区分很多出来，无论从 task 还是 cluster。

但到了 action 可就不一样了。能看到 cluster 本身区分得就不是很明显，并且，不同的任务的激活空间是重叠的！这是不是代表 action 头可能存在跨任务共享的激活空间？（点题 belike）video 层会根据不同的 task 区分出不同的激活空间，而 action 在使用这些相对不同的表征之后，却能够形成相似且重合的激活。

这是不是预训练能力提升的来源？那么就不应该仅仅提升动作空间的多样性，也应该提升输入的提示词、做的 task 的多样性？

模仿不来刘老师的语言～，写得多表述挺混乱（），后面我努力锻炼一些表达。

二编：修改了标题，感觉之前有点太狂了，之前的标题是：action 头可能存在跨任务共享的激活空间？
