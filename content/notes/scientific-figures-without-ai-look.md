---
title: "Are Your Paper Figures Still Straight Out of Codex? How to Avoid the 'AI Look'"
title_zh: "你的图还是用codex直出吗！"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-11-28"
note_id: "6b0addc90000000018028df8"
category: "reflections"
category_label: "Research Reflections"
category_label_zh: "科研随笔与工具"
tags: ["Paper Figures", "Visualization", "Color Theory", "Academic Writing"]
reading_time: "5 min read"
likes: "2118"
featured: true
source_title: "你的图还是用codex直出吗！"
source_url: "https://www.xiaohongshu.com/explore/6b0addc90000000018028df8"
excerpt: "Why Codex/LLM-generated academic diagrams immediately look 'AI-made', diagnosed through three visual principles: structural homogeneity, information-density imbalance, and flat macaron value hierarchy."
excerpt_zh: "系统总结为什么很多论文主图一眼“AI 味”（Codex 直出感）：结构均质化、信息密度失衡与高明度低饱和马卡龙配色缺乏灰度层级，以及如何拉出视觉重点。"
---

Many paper main figures and teasers today scream "AI-generated"—the kind you can tell at a glance came straight out of Codex. In this note, I systematically study color theory, visual aesthetics, and real research figures to pin down how to draw diagrams that at least don't look blatantly AI-made.

## 1. Module Representation and Information Density

When AI generates diagrams directly, it constantly wraps everything in low-saturation rounded container boxes of the exact same style everywhere—which hides where your core innovation actually lives. Everything carries equal visual weight, so readers cannot spot the main point at first glance and are forced to read linearly from left to right.

Distinguish **information volume** from **effective information**: dumping walls of tiny text and code details (which Codex and Claude love to do when fed source code) increases clutter without raising effective clarity. Compressing standard components into concise names while highlighting core mechanisms makes the diagram far easier to parse.

## 2. Area Allocation and Detail Contrast

Often your input/output pipeline might occupy 50% of the canvas while the core proposed module occupies 30%. That's completely fine—as long as you keep the 50% standard pipeline clean and compressed with familiar terminology, while concentrating rich architectural detail inside the 30% core module. Visual contrast immediately guides the reader's eye to the contribution.

## 3. Color Palette and Value Hierarchy

Remember the three fundamentals of color in paper figures:

| Dimension | Meaning | Role in Paper Figures |
|---|---|---|
| **Hue** | Color category (blue, purple, orange, green) | Distinguish different modules or token types |
| **Saturation** | Vividness / intensity | Control visual emphasis and weight |
| **Value (Lightness)** | Brightness / darkness | Build hierarchy and readability |

The single biggest tell of AI-generated figures is **high-value, low-saturation "macaron" pastels** (light blue, light green, light orange, light purple). Even though the hues differ, their lightness/value is virtually identical—giving every box identical visual weight.

**The Grayscale Test:** Convert your figure to black-and-white grayscale. If everything turns into a flat sea of identical gray with no contrast between background modules and core innovations, readers won't find the focal point.

Also leverage classic color-wheel relationships: *Analogous* (soft, unified), *Complementary* (high-contrast highlight), *Triadic* (rich and balanced), and *Split-complementary* (clear contrast yet easier to control).

## 4. Why a Good Figure Doesn't Look AI-Made

Look at a clean IQA paper figure where all four subpanels occupy similar rectangular areas yet look completely natural and scholarly:
- **Strong value and grayscale contrast:** Standard tokens use darker/lower-value fills, while the core proposed components (`PCA + K-means`) pop with higher-saturation yellow and crisp bold black borders.
- **Shape differentiation:** Sharp-cornered black-bordered boxes mark the proposed algorithmic components, rounded boxes mark standard neural modules, and four clean parallel narratives contrast baselines against the proposed method.

## Summary: Three Signs of an AI-Looking Figure

1. **Structural homogeneity:** Identical rounded container boxes plastered across the entire diagram.
2. **Information-density imbalance:** Dumping code details into tiny pale text—high clutter, low visual weight.
3. **Flat value hierarchy:** Looks colorful in RGB, collapses into uniform dead gray in grayscale.

<!-- ZH_ORIGINAL -->

## 怎么画出来不是 AI 的图

目前很多 paper 的主图以及 teaser 图都很有 AI 的味道，是那种一眼就能看出来的 Codex 绘制图。本期我尝试系统学习并总结了一下，从色彩的原理出发，到美学，以及到具体领域的图的绘制，看看怎么才能画出来起码不这么 AI 的图。

## 1. 模块表达与信息密度

AI 在直接出图中，会经常性地用到低饱和度的背景容器框，并且将这种容器框搞得到处都是，而这种容器框矩形通常风格一样，突出不了你的核心创新点的位置。这种表达会导致你的信息非常平均，平均就意味着读者在看到的第一瞬间无法区分出你的重点，只能从左到右按常规思路去读图。

我们要定义两个东西：**信息量**和**信息有效量**。如果使用大量文字去平铺描述一个组件，信息量上升了但读起来很累；压缩到一个具体的小点，有效表达量反而更高。目前的 Codex、Claude 等会喜欢添加特别多的文字（尤其是在喂进去具体代码时），使用小小的浅色字体不会增加信息质量，只会把密密麻麻的公式和箭头塞得满满当当，不给视觉重点（面积小、颜色平），读者会觉得很杂乱。

## 2. 面积占比与细节区分

通常的画法往往会将核心方法绘制得大一点。即使可能将 50% 的面积都在绘制输入输出的 pipeline，中间核心组合的部分只占 30%，只要在 50% 中细节较少、用大家都知道的名词压缩信息量，而在 30% 中丰富细节，整体布局的信息量就有了区分，一样能看出来重点。

## 3. 配色与明度层级

| 要素 | 含义 | 在论文绘图中的作用 |
|---|---|---|
| **色相 Hue** | 颜色的种类，如蓝、紫、橙、绿 | 区分不同模块或 Token 类型 |
| **饱和度 Saturation** | 颜色鲜艳程度 | 控制视觉强调程度 |
| **明度 Value** | 颜色明暗程度 | 建立层次、提高可读性 |

在色彩基础中，饱和度决定“高级感与视觉权重”，通常会将主体方法模块的饱和度提高一点来进行强调。AI 非常喜欢用**高明度、低饱和的马卡龙色**（浅蓝、浅绿、浅橙、浅紫），颜色虽然色相不同，但明度几乎一模一样，这是 AI 配色最大的特色。**可以将图转为黑白灰度**，来看看去掉色彩后还有没有区分，没有区分的话就抓不到重点。

色相环上常见的配色关系包括：邻近色（柔和统一）、互补色（对比强烈醒目）、三角色（丰富平衡）、分裂互补色（对比明显但较易控制）。

## 4. 为什么好图没有 AI 味？

即使各个模块面积相近，好的论文图视觉权重和灰度层次拉得非常开：各个 token 块采用明度较低的配色，而核心方法组件（如 PCA + K-means）采用饱和度较高的黄色突出，并用粗黑描边；样式上也做区分（核心方法用直角黑框、一般神经网络模块用圆角），清晰展现与 baseline 的区别。

## 小结：AI 绘图的三个典型特征

- **结构均质化**：全篇同款圆角容器框；
- **信息密度失衡**：把代码细节平铺成小字，高密度但低权重，导致杂乱；
- **明度缺乏层级**：看似五颜六色，转成灰度后一片死灰，没有区别。
