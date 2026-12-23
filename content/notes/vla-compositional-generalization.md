---
title: "Compositional Generalization in Vision-Language-Action Models"
title_zh: "VLA中的组合泛化能力"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-09-28"
note_id: "6aba89e7000000001a0297e2"
category: "wam"
category_label: "World-Action Models"
category_label_zh: "世界动作模型 (WAM)"
tags: ["VLA", "Compositional Generalization", "Atomic Skills", "ATOM-Bench"]
reading_time: "5 min read"
likes: "56"
featured: false
source_title: "VLA中的组合泛化能力"
source_url: "https://www.xiaohongshu.com/explore/6aba89e7000000001a0297e2"
excerpt: "Why compositional generalization remains unsolved in both LLMs and VLAs, separating atomic skill mastery from reliable skill composition across SkillNet, ATOM-Bench, AtomicVLA, and SkillMemo."
excerpt_zh: "梳理 VLA 组合泛化的两个核心问题（掌握子技能 vs 可靠组合子技能），结合 LLM 组合泛化瓶颈与 ATOM-Bench、AtomicVLA、SkillMemo 等工作展开讨论。"
---

Generalization is one of the central problems in robotics. While most current efforts bet on large-scale pretraining, another long-standing direction tries to solve it via **compositional generalization** (including atomic skills): solving unseen tasks by recombining already-familiar basic skills—like grasping and moving—in new orders, with new objects, or in completely new scenes.

Has compositional generalization actually delivered generalization yet? The honest answer is probably **not yet**.

## First, Look at LLMs and In-Distribution Capability

It isn't just robot VLAs/WAMs—LLMs themselves still struggle with true compositional generalization. Modern post-training increasingly looks like brute-force scaling: curating ever more environments and longer training horizons precisely because frontier Transformers still perform poorly on genuine out-of-distribution composition (*"Language model harnesses are compositional generalizers"*, Alex L. Zhang).

Human tasks naturally decompose into simpler subtasks that are well within current model abilities, yet humans innovate by composing them while models struggle to compose $A + B$ reliably outside training coverage. The same holds for robot arms: before asking about compositional generalization in VLA/WAM, we first have to check in-distribution reliability—if a policy doesn't even work reliably on seen skills, composing them is premature.

## How VLA Approaches Compositional Generalization

Works like **ICML SkillNet**, **CoRL ATOM-Bench (`arXiv:2606.16826`)**, **AtomicVLA (`arXiv:2603.07648`)**, and **SkillMemo (`arXiv:2608.05970`)** break the problem into two parts:
1. **Mastering atomic sub-skills:** Slicing long-horizon trajectories into distinct stages with dedicated prompts, or strengthening sub-skills via skill experts (`AtomicVLA`) and shared reusable skill representations (`SkillMemo`) without rigid hand-crafted subgoals. Ideally, a sub-skill like "grasp" should also generalize across novel object shapes and materials (similar to open-vocabulary perception). With enough data, benchmarks like ATOM-Bench show atomic skills *can* be learned—yet no policy trained solely on atomic skills can reliably compose arbitrary long-horizon tasks on its own yet.
2. **How to compose them:** Historically this evolved from wrapping callable sub-actions, to VLM task decomposition (2022) and *Code as Policies*, to *SayCan* (LLM proposes "what next" while value functions check affordance), to end-to-end VLAs trying to compose implicitly, and recently back toward high-level agentic planners (like GPT6-Astra) invoking low-level skills.

## Closing Thought

Maybe the reason current VLAs/WAMs feel so fragile is exactly this lack of compositional generalization. Achieving a true "GPT-3 moment" for VLA might actually hinge on solving how foundation models themselves achieve genuine $A + B$ compositional generalization. *(Written without GPT polishing.)*

<!-- ZH_ORIGINAL -->

robot 中一个很重要的问题是泛化问题，目前大部分都可能是希望预训练来实现，不过一直以来也有一个方向想解决这个问题，便是**组合泛化**（之前比较火的原子技能也是这一范畴）。所谓组合泛化，就是通过组合已经熟悉的能力，解决从未见过的问题——通过学习一些基础的能力/skill（比如抓取、移动等），在改变顺序、操作对象甚至是完全新的场景下组合起来完成任务。那么，组合泛化到底有没有实现泛化？答案可能是**还没有**。

## 在实现组合泛化之前，先看 LLM 与分布内能力

不只是 robot 的 VLA/WAM，LLM 在组合泛化上同样欠缺。现代的 post-training 越来越像一种暴力扩展范式：不断策划更多环境并拉长训练时间，很大程度上是因为前沿 Transformer 在组合泛化（compositional generalization）方面仍然表现不佳（参考 *Language model harnesses are compositional generalizers* | Alex L. Zhang）。人类真正关心的任务几乎总能自然分解为若干子任务，人类可以进行组合创新，而 LLM 往往做不到真正的 $A+B$ 组合。

机械臂操作也是如此。在考虑 VLA/WAM 的组合泛化之前，有必要先看看它在分布内的能力怎么样——如果训练过的数据都还做不到很 work，就不用谈如何组合起来了。

## VLA 中的组合泛化实现

参考 ICML SkillNet、CoRL **ATOM-Bench（`2606.16826`）**、**AtomicVLA（`2603.07648`）**、**SkillMemo（`2608.05970`）** 等工作，组合泛化要解决两个问题：
1. **模型本身掌握子能力**：通过切分长阶段数据为独立子任务，或者通过 skill 专家（AtomicVLA）与共享表征（SkillMemo）学习通用操作结构。只要 data 够了，原子子能力是能学会的（ATOM-Bench 有证明），但目前还没看见只训练原子 skill 就能自主、可靠组合任意长任务的 policy。
2. **子能力如何组合**：从早期 VLM 分割、Code as Policies 代码重组、SayCan（语言模型判断“下一步做什么”+ 价值函数判断“当前能不能做”），到端到端 VLA 内部自己组合，以及近期 Agent / GPT6-Astra 通过高层规划来调用底层技能。

## 结语

所以，VLA/WAM 现在这么脆的问题，是不是因为没有组合泛化呢？如果要实现真正的 VLA 的 GPT-3 时刻，反而可能需要解决的问题是 LLM 如何实现组合泛化——让 LLM 实现了 $A+B$ 的创新，VLA 可能也就能够实现分布外的泛化。（本篇没有 GPT 润色）
