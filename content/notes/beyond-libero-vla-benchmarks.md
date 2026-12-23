---
title: "After LIBERO Is Saturated, What Should VLA Benchmark Next?"
subtitle: "Direct translation of my original Chinese note: LIBERO 被刷爆之后，VLA 还应该刷什么？"
date: "2026-06-29"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
tags: ["LIBERO", "LIBERO-PRO", "Benchmarks", "Evaluation", "VLA"]
reading_time: "4 min read"
featured: true
source_title: "LIBERO 被刷爆之后，VLA 还应该刷什么？"
source_url: "https://www.xiaohongshu.com/explore/6a423b5f000000000f032338"
excerpt: "With papers routinely reporting 98–100% on LIBERO, is the issue the benchmark or the models, why does everyone still use it, and what should VLA evaluation focus on next?"
---

In current VLA papers, the opening main benchmark is almost always **LIBERO**, usually followed right away by LIBERO-Plus as the primary experiment, and then RoboTwin or another suite as the second experiment.

Looking at paper after paper posting glossy numbers like `98%`, `99.2%`, and `100%`, I can't help wondering: **now that LIBERO is saturated, why is everyone still benchmarking on it, and where should we go next?**

## Is It the Benchmark's Fault or the Model's Fault?

This debate has never really stopped. Looking at 2025–2026 progress, VLA models are clearly getting more mature, with many strong works expanding data modalities and reasoning mechanisms.

In a sharing session by a Zhihu author (*Mengluohua*), I heard an interesting observation: some VLA models trained at large scale on huge datasets don't show obvious gains on these benchmarks—sometimes even dipping (citing recent NVIDIA and Qwen efforts). In fact, the earlier $\pi$ series already illustrates this: after massive pretraining, their LIBERO numbers weren't always the flashiest, yet their real-world performance received consistent praise.

So **the benchmark itself probably accounts for the bigger share of the problem**. In the standard LIBERO setup, training and test distributions are very close, so models easily learn stable action patterns—which does not prove they truly understand language instructions, object semantics, or spatial relationships. In 2025, **LIBERO-PRO** (`arXiv:2510.03827`) ran a revealing test: replacing inference instructions with corrupted instructions or meaningless tokens left action outputs nearly unchanged—turning VLA completely into **"VA"**. Meanwhile, moving object positions or swapping task order caused performance to plummet. To a large extent, this shows models are reproducing high-probability trajectories under fixed layouts and instruction templates rather than understanding and executing tasks.

Of course, model-side and community factors play a role too. Paper inflation is obvious—easily 20+ VLA arXiv papers a week (not counting unaccepted submissions), with both universities and companies accelerating. Tweaking modalities or recombining existing modules rarely lowers scores because the underlying codebase baselines are already so strong.

## Why Is Everyone Still Using LIBERO?

Concretely, it comes down to three practical reasons:
1. **Strong recognized baselines:** Widely accepted baselines like $\pi_{0.5}$ (`arXiv:2504.16054`) and OpenVLA-OFT (`arXiv:2502.19645`) sit around `96–97%`, and codebases like StarVLA (`arXiv:2604.05014`) already hit `97–98%`. As long as a new method doesn't break the original recipe, LIBERO scores won't look bad. In other words, LIBERO is still a convenient **sanity check**, even though it can no longer prove fundamental capability gains on its own.
2. **Fast and cheap to train:** The dataset is relatively small; well-resourced embodied labs can finish a full experimental sweep in a single day, making iteration speed huge.
3. **Community consensus:** Everyone uses it and accepts it—if papers get accepted with it, why drop it?

## Where Should VLA Evaluation Go Next?

First, benchmarks need to catch up. Evaluating a model shouldn't just look at aggregate success rate—or even just add simple perturbations—it should focus on **what the model truly learned**: did it compress physical-world semantics, or did it just memorize trajectory replay?

Rather than just bolting on another "XX thinking" or "XX CoT", we should care whether the model learns genuine compression and long-horizon capability (ideally moving toward *"train once, evaluate across all benchmarks"*). And instead of focusing only on a `+1%` bump, we should **explain where that `+1%` comes from**: better language grounding, stronger spatial generalization, better historical memory, stronger failure recovery—or simply a recipe better tuned to the current benchmark?

### Works Mentioned
- LIBERO (`arXiv:2306.03310`)
- OpenVLA-OFT (`arXiv:2502.19645`)
- $\pi_{0.5}$ (`arXiv:2504.16054`)
- LIBERO-PRO (`arXiv:2510.03827`)
- StarVLA (`arXiv:2604.05014`)
