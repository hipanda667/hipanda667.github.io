---
title: "Interpretability Analysis Methods for VLA"
title_zh: "VLA的可解释性分析方法"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-12-03"
note_id: "6b106434000000002003eec5"
category: "interpretability"
category_label: "Interpretability & Representations"
category_label_zh: "可解释性与表征"
tags: ["VLA", "Interpretability", "PCA", "Linear Probe", "CKA", "t-SNE"]
reading_time: "6 min read"
likes: "90"
featured: true
source_title: "VLA的可解释性分析方法"
source_url: "https://www.xiaohongshu.com/explore/6b106434000000002003eec5"
excerpt: "A walkthrough of common representation analysis methods used in VLA interpretability—PCA, Linear Probe, CKA, and t-SNE—covering how they work, when to use them, and what they can and cannot show."
excerpt_zh: "总结 VLA 可解释性中常用的表征分析方法：PCA、Linear Probe（含 RelayWAM 深度探测）、CKA（线性与 RBF）以及 t-SNE 与轮廓系数。"
---

## Intro

VLA interpretability is a relatively niche direction with only a handful of accepted papers so far. Most works adopt representation analysis and intervention methods previously used in LLMs to do interpretability analysis. This kind of work tends to make relatively strong claims and can provide guidance for subsequent VLA model design. (Though honestly, with the arrival of agentic approaches, maybe interpreting VLAs that haven't had a fundamental paradigm breakthrough won't matter as much—still, I really love interpretability and action representations!)

I plan to split this series into two parts: this first part summarizes common analysis methods—how they are used, in what situations, what phenomena they output, and what they can explain. The second part will cover concrete empirical proofs and key takeaways from existing papers (mostly accepted ones), including both observational and interventional findings.

This is a study summary based on methods I have studied and partially reproduced; corrections are welcome.

## 1. PCA

A classic method in machine learning that can be used not only for preliminary analysis, but also directly as part of method design (such as RALI in IQA, or W2A compressing future representations). Its main role is dimensionality reduction, usually combined with other methods, and it only requires model activations/parameters.

Examples: `arXiv:2609.23369` reduces representations from different vision encoders to a unified dimension and combines this with linear probes to analyze which encoder features contain more action information; `arXiv:2611.02600` compresses WAM future predictions into a low-dimensional subspace for the action model.

**Core idea:** Find a projection vector onto which the centered data $X_c$ has maximum variance:

$$\mathrm{Var}(z) = \frac{1}{N - 1} w^\top X_c^\top X_c w = w^\top C w$$

By Lagrange multipliers, the largest eigenvalue gives the maximum variance, and decomposing by eigenvalues reduces the data to the target dimension.

**Usage:** (1) 2D/3D visualization (e.g., my earlier K-Means + PCA experiment on `VideoPost, layer 14`, $K=4$, where task semantics separate quite clearly); (2) feature compression and observing layer-wise representation collapse via cumulative explained variance.

However, PCA finds directions of largest data variance, which are not necessarily directions with clear physical semantics. Changes in background, lighting, or initial robot pose may have huge variance, while gripper-closing cues that actually decide grasp success may sit in low-variance directions. Thus people currently prefer nonlinear dimensionality reduction like t-SNE for analysis.

## 2. Linear Probe

The most basic and straightforward method. Essentially, you train a simple linear model to test whether certain features contain specific information—i.e., whether that information can be extracted. Therefore it requires supervised data and labels (or constructed labels).

**Example:** In my own paper **RelayWAM** (`arXiv:2611.22994`), probing showed that as Video DiT depth increases, more future information is written into WAM representations; simultaneously, reverse probing showed that as depth increases, the action space becomes less sensitive to that future information.

Linear probing yields metrics like $R^2$ curves or scatter projections (such as projecting Llama-2-70B layer-50 activations onto learned spatial/temporal world-model probe directions).

## 3. CKA

The target shifts to comparing **two different representation spaces** (whereas PCA inspects a single space). It works even when two models or layers have **different feature dimensions**.

**Example:** EMNLP 2026 `VLA-Trace` (`arXiv:2605.30117`) compares similarity between vision and text spaces.

Given centered spaces $X$ and $Y$, construct $N \times N$ Gram matrices $K = X X^\top$ and $L = Y Y^\top$, then compute their normalized Hilbert-Schmidt Independence inner product:

$$\mathrm{CKA}(X, Y) = \frac{\| C_{XY} \|_F^2}{\| C_{XX} \|_F \, \| C_{YY} \|_F}$$

Like PCA, Linear CKA is easily influenced by high-variance principal components (so background variance can make two representations appear similar while ignoring action features). Switching to **RBF CKA** with $K_{ij} = \exp(-\|x_i - x_j\|^2 / 2\sigma^2)$ mirrors moving from linear PCA to t-SNE.

**Usage:** (1) comparing different modalities (video vs. action); (2) comparing across layers, tasks, or training stages.

## 4. t-SNE

In VLA/WAM interpretability, t-SNE is used more frequently than PCA. Given $X \in \mathbb{R}^{N \times D}$, it constructs a symmetrized Gaussian neighborhood probability matrix $P$ (controlled by Perplexity) and matches it to a heavy-tailed Student-$t$ probability matrix $Q$ in 2D via KL divergence $C_{\text{t-SNE}} = \sum_{i,j} p_{ij} \log(p_{ij}/q_{ij})$, mitigating the crowding problem.

**Usage and metrics:** In a CoRL paper I reproduced, comparing pretrained vs. vanilla fine-tuned checkpoints shows the Silhouette score of the VLA action head's residual stream drops sharply (`Pretrained: 0.27` $\rightarrow$ `Vanilla FT: 0.06`), which correlates with OOD generalization.

<!-- ZH_ORIGINAL -->

## Intro

VLA 可解释性是一个相对不火的方向，中稿的 paper 屈指可数，大部分是使用一些 LLM 领域运用过的表征分析方法和干扰手段进行可解释性分析，这种方法 claim 相对强一点，能够对后续的 VLA 模型设计提供一些指导。（不过感觉在 Agent 大人来了之后，VLA 这种在底层范式上没有突破的再进行解释也没什么用吧 hhhh）我真的爱死可解释性和动作表征了。

这个系列我打算写成两个，一个是总结当前常见的分析手法，怎么用的，在什么情况使用，对应产出的现象是什么，可以解释什么等；另一个就是当前大家在分析上的一些证明（尽可能说明已经中的），以及重磅观点，包括做了干扰和没有做干扰的都会加进去。我是个新手，复现的大概可能一半不到，不对的地方还恳请指出，仅作为学习总结。

## PCA

机器学习中常用的方法，不仅可以用于前期的分析，还可以直接作为方法设计的一部分（IQA 中的 RALI，以及用来压缩 future 的 W2A）。大部分作用是降维度，通常结合其他的方法一起使用，只需要模型参数即可。

例：`2609.23369` 把一些视觉编码器的表征进行统一降维度用来统一输入维度，结合线性探针分析哪些编码器表征蕴含的 action 信息多一些；`2611.02600` 把 WAM 的 future 预测进行压缩成低维子空间给 action model。

**核心思想**：找到一个我们想要降维维度的向量，将原始的数据投影到这个向量并且让方差最大。$X_c$ 为中心化后的矩阵，转化为二次型优化问题 $\mathrm{Var}(z) = \frac{1}{N-1} w^\top X_c^\top X_c w = w^\top C w$，拉格朗日求最值可以得出最大的特征值就是最大方差，按照对应特征值分解就可以降到对应的维度。

**使用方法**：
1. 二维/三维可视化：K-means + PCA 之前做的实验（`VideoPost, layer 14`, $K=4$），可以看见 task 语义基本上会分得很开。
2. 利用最大累积方差来看模型 layer 表征的不同坍缩程度等。

但是，PCA 找到的是数据变化最大的方向，不一定是具有明确物理语义的方向。例如，背景、光照、机器人初始位置的变化可能具有很大的方差，而真正决定抓取成功的夹爪闭合信息可能只存在于低方差方向。所以目前如果用来进行分析的话，大家更加喜欢用非线性降维 t-SNE。

## Linear Probe

最基础最简单的方法。本质训练的是一个模型，用来看某些特征是否含有某些信息，即提取信息。因此做这个分析需要用来监督的数据、标签（如果分析不了可以试试自己造标签？）。

例：我自己的文章 hhhh 悄悄写一下，`2611.22994` RelayWAM 通过探针证明 WAM 会随着深度增加，写入的未来信息就越多；同时我尝试通过反向的探针，证明随着深度增加，action 空间对未来信息越不敏感。除了这个方法之外还有一些其他的方法和干扰，欢迎 cite～

Linear Probe 的优秀做法以及分类有非常多，能够产出的 metrics 包括 $R^2$ 指标、曲线图或者点状图（比如把 Llama-2-70b 的参数提取投影到世界地图和时间线上）。

## CKA

分析对象转为了两个不同的表征空间（之前的 PCA 是单个空间），适用于探究不同的模型/层的表征是否相似、看看模型表征的塑造等，即使模型维度不同也可以用来探究表征是否相似。

例：EMNLP 2026 `VLA-Trace`（`2605.30117`）对视觉和文本两个空间做相似性分析。比较相似常用余弦相似度，但在高维空间中余弦相似度会压得很低、很敏感，使用 CKA 可以显著一些。

**原理**：给定两个中心化后的空间 $X, Y$，构造 $N \times N$ 的 Gram 矩阵 $K = X X^\top$、$L = Y Y^\top$（大小都变成了 $N \times N$，这也是为什么 CKA 适用于维度不同的空间），计算希尔伯特-施密特独立性准则，也可写成协方差形式：

$$\mathrm{CKA}(X, Y) = \frac{\|C_{XY}\|_F^2}{\|C_{XX}\|_F \|C_{YY}\|_F}$$

或许从这个也可以看出，CKA 和 PCA 有同样的特性：Linear CKA 更容易受到高方差主成分的影响，因此如果用来分析背景可能得到的结果很相似，而忽略了动作表征等。我们可以转化为和 t-SNE 一样的思想，即 **RBF CKA**，使用高斯核 $K_{ij} = \exp(-\|x_i - x_j\|^2 / 2\sigma^2)$。

**如何使用**：1. 对于不同模态的表征，比如 video 和 action；2. 跨模型层数的不同表征 / 跨 task、阶段的表征。

## t-SNE

在 VLA / WAM 的可解释性里面，感觉 t-SNE 的使用频率是比 PCA 要高的。

**原理**：给定高维表征空间 $X \in \mathbb{R}^{N \times D}$，希望得到低维空间 $Y \in \mathbb{R}^{N \times 2}$。和 CKA 思想类似，构造样本间关系矩阵：高维空间用高斯核与 Perplexity 得到对称邻域概率矩阵 $P$；低维空间使用具有重尾特性的 Student-$t$ 分布构造 $Q$，让不相似的样本在低维空间分得更远，缓解拥挤问题（Crowding Problem）；再用 KL 散度梯度下降更新 $Y$。由于 KL 散度的不对称性，t-SNE 更关注高维空间中原本接近的样本是否依然接近。

**使用方法和指标**：这里复现了一篇 CoRL 的文章，很喜欢这个——通过分析预训练 ckpt 和微调后的 ckpt，VLA 动作头的残差流输出的轮廓系数会变低（`Pretrained Silhouette = 0.27` 降至 `Vanilla FT Silhouette = 0.06`），逐渐分不开了，而这个指标又可以和 OOD 挂钩。
