---
title: "Interpretability Analysis Methods for VLA"
subtitle: "Direct translation of my original Chinese note: VLA的可解释性分析方法"
date: "2026-12-03"
category: "interpretability"
category_label: "Interpretability & Representations"
tags: ["VLA", "Interpretability", "PCA", "Linear Probe", "CKA", "t-SNE"]
reading_time: "6 min read"
featured: true
source_title: "VLA的可解释性分析方法"
source_url: "https://www.xiaohongshu.com/explore/6b106434000000002003eec5"
excerpt: "A walkthrough of common representation analysis methods used in VLA interpretability—PCA, Linear Probe, CKA, and t-SNE—covering how they work, when to use them, and what they can and cannot show."
---

## Intro

VLA interpretability is a relatively niche direction with only a handful of accepted papers so far. Most works adopt representation analysis and intervention methods previously used in LLMs to do interpretability analysis. This kind of work tends to make relatively strong claims and can provide guidance for subsequent VLA model design. (Though honestly, with the arrival of agentic approaches, maybe interpreting VLAs that haven't had a fundamental paradigm breakthrough won't matter as much—still, I really love interpretability and action representations!)

I plan to split this series into two parts: this first part summarizes common analysis methods—how they are used, in what situations, what phenomena they output, and what they can explain. The second part will cover concrete empirical proofs and key takeaways from existing papers (mostly accepted ones), including both observational and interventional findings.

This is a study summary based on methods I have studied and partially reproduced; corrections are welcome.

## 1. PCA

A classic method in machine learning that can be used not only for preliminary analysis, but also directly as part of method design (such as RALI in IQA, or W2A compressing future representations). Its main role is dimensionality reduction, usually combined with other methods, and it only requires model activations/parameters.

Examples:
- `arXiv:2609.23369` reduces representations from different vision encoders to a unified dimension and combines this with linear probes to analyze which encoder features contain more action information.
- `arXiv:2611.02600` compresses WAM future predictions into a low-dimensional subspace for the action model.

**Core idea:** Find a projection vector onto which the centered data $X_c$ has maximum variance. Writing the covariance matrix as $C$, this becomes a quadratic optimization problem:

$$\mathrm{Var}(z) = \frac{1}{N - 1} w^\top X_c^\top X_c w = w^\top C w$$

By Lagrange multipliers, the largest eigenvalue corresponds to the maximum variance, and decomposing by top eigenvalues reduces the data to the target dimension.

**Usage:**
1. **2D / 3D visualization:** For example, in my earlier K-Means + PCA experiment (`VideoPost, layer 14`, $K=4$ on *Open drawer*, *Push plate*, *Bowl on plate*, *Bottle on rack*; `PC1` 12.7%, `PC2` 12.2%), task semantics separate quite clearly.
2. **Feature compression and layer collapse:** Using cumulative explained variance to observe different degrees of representation collapse across layers.

However, PCA finds directions of **largest data variance**, which are not necessarily directions with clear **physical semantics**. For instance, changes in background, lighting, or initial robot pose may carry large variance, whereas gripper-closing information that actually determines grasp success may live in low-variance directions. Because of this, people currently prefer nonlinear dimensionality reduction like t-SNE for analysis.

## 2. Linear Probe

The most basic and straightforward method. Essentially, you train a simple linear model to test whether certain features contain specific information—i.e., whether that information can be extracted. Because of this, it requires supervised data and labels (if labels aren't readily available, you can construct auxiliary ones).

**Example:** In my own paper **RelayWAM** (`arXiv:2611.22994`), we used linear probing to show that as Video DiT depth increases, more future information is written into the representations (higher Future $R^2$ with future supervision vs. action-only). At the same time, using reverse probing, we showed that as depth increases, the action space becomes less sensitive to that future information.

Linear probing has many great variants and categories (enough for a separate post). Common outputs include $R^2$ curves and scatter projections—such as projecting Llama-2-70B layer-50 activations onto learned spatial/temporal linear probe directions (e.g., Spearman $r = 0.925$ / $0.863$ for historical dates and world maps).

## 3. CKA

Here the target shifts to comparing **two different representation spaces** (whereas PCA analyzes a single space). CKA is suitable for investigating whether representations across different models or layers are similar, and how representations are shaped—even when the two spaces have **different dimensions**.

**Example:** EMNLP 2026 `VLA-Trace` (`arXiv:2605.30117`) uses it to measure similarity between vision and text representation spaces.

Cosine similarity is commonly used to compare vectors, but in high-dimensional spaces cosine similarity can get compressed and sensitive; CKA is often clearer.

**Principle:** Given two centered spaces $X \in \mathbb{R}^{N \times D_1}$ and $Y \in \mathbb{R}^{N \times D_2}$, construct their $N \times N$ Gram matrices $K = X X^\top$ and $L = Y Y^\top$ (both become $N \times N$, which is why CKA works across different feature dimensions). Flattening the two centered relational matrices and taking their inner product yields the Hilbert-Schmidt Independence Criterion $\mathrm{Tr}(K_c L_c)$. Written in terms of covariance matrices:

$$\mathrm{CKA}(X, Y) = \frac{\| C_{XY} \|_F^2}{\| C_{XX} \|_F \, \| C_{YY} \|_F}$$

Notice that this shares a property with PCA: **Linear CKA** is also easily dominated by high-variance principal components. If you analyze scenes with strong background variance, two representations may look very similar while ignoring action features. Just like moving from linear PCA to t-SNE, you can switch from linear kernel $K = X X^\top$ to **RBF CKA** using $K_{ij} = \exp(-\|x_i - x_j\|^2 / 2\sigma^2)$.

**How to use:**
1. Comparing different modalities (e.g., video vs. action).
2. Comparing representations across layers, across tasks, or across training stages.

## 4. t-SNE

In VLA / WAM interpretability, t-SNE appears to be used more frequently than PCA.

**Principle:** Given a high-dimensional space $X \in \mathbb{R}^{N \times D}$, we want a low-dimensional embedding $Y \in \mathbb{R}^{N \times 2}$. Similar in spirit to CKA, instead of analyzing raw features directly, we construct a pairwise relationship matrix among samples. First, a Gaussian kernel converts high-dimensional distances into neighborhood probabilities:

$$p_{j|i} = \frac{\exp(-\|x_i - x_j\|^2 / 2\sigma_i^2)}{\sum_{k \neq i} \exp(-\|x_i - x_k\|^2 / 2\sigma_i^2)}, \qquad p_{ij} = \frac{p_{j|i} + p_{i|j}}{2N}$$

Here $\sigma_i$ is determined by **Perplexity** (effectively the number of neighbors each sample focuses on). Next, initialize $Y$ and build a low-dimensional relationship matrix $Q$ using a **Student-$t$ distribution**:

$$q_{ij} = \frac{(1 + \|y_i - y_j\|^2)^{-1}}{\sum_{k \neq l} (1 + \|y_k - y_l\|^2)^{-1}}$$

The Student-$t$ distribution is used instead of a Gaussian because its heavy tails push dissimilar samples farther apart in 2D, mitigating the **Crowding Problem**. Finally, gradient descent updates $Y$ to minimize the KL divergence:

$$C_{\text{t-SNE}} = \sum_i \sum_j p_{ij} \log \frac{p_{ij}}{q_{ij}}$$

Because KL divergence is asymmetric, t-SNE prioritizes keeping nearby high-dimensional neighbors close together.

**Usage and metrics:** In a CoRL paper I reproduced and really liked, comparing pretrained vs. fine-tuned checkpoints shows that the **Silhouette score** of the VLA action head's residual stream drops sharply after vanilla fine-tuning (e.g., `Pretrained: Silhouette = 0.27` $\rightarrow$ `Vanilla FT: Silhouette = 0.06`), becoming much harder to separate—and this metric correlates closely with OOD generalization.
