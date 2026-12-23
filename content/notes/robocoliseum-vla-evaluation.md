---
title: "What Kind of Evaluation Truly Validates VLA Capabilities?"
title_zh: "什么评估才能验证VLA的能力？"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档"
date: "2026-09-15"
note_id: "6aa96490000000002900fb64"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["RoboColiseum", "Sim2Real", "Benchmarks", "VLA"]
reading_time: "3 min read"
likes: "17"
featured: true
source_title: "什么评估才能验证VLA的能力？"
source_url: "https://www.xiaohongshu.com/explore/6aa96490000000002900fb64"
excerpt: "Why the embodied AI community relies on benchmarks despite the Sim2Real gap, and how RoboColiseum explicitly targets 89.5% Sim-to-Real ranking correlation across four diagnostic axes."
excerpt_zh: "从 Sim2Real 鸿沟谈到 RoboColiseum：把仿真与真机对齐（89.5% 相关性）本身作为基准设计核心，并拆解四维能力诊断。"
---

A topic came up in our discussion group: **why is everyone in embodied AI so enthusiastic about benchmarks? Wouldn't running on a real robot immediately tell you whether a model is good? So why not just test on real robots?**

The most realistic reason is resources: hardware cost is high, data collection is painstaking, and many researchers don't have robot arms or datasets (including me at that point). Simulation is the fastest and most convenient way to validate model capability. Yet there is a hard reality: simulation scores alone often hide what a model can truly do.

This reflects a broader VLA issue: capabilities demonstrated on benchmarks do not always transfer cleanly to real hardware—the well-known **Sim2Real gap**. So the problem may not be that "benchmarks are useless", but that many current benchmarks are not yet well aligned with the real world.

**RoboColiseum** makes Sim2Real alignment itself a primary benchmark design objective. In controlled simulation-vs-real experiments across the same tasks and models trained on diverse data sources, its simulation scores achieved **89.5% correlation** with real-robot performance, with less than **10%** score discrepancy per model between Sim Env and Real Env.

Only when **ranking order stays stable** between simulation and real hardware does a benchmark begin to earn value as a partial proxy for real-robot experiments. Consider how $\pi_{0.5}$ has been beaten by countless papers on standard benchmarks, yet still dominates in real-world evaluations.

Furthermore, RoboColiseum doesn't just report a single aggregate success rate. It decomposes capability into four axes—**Instruction Following**, **Spatial Reasoning**, **Robustness**, and **General Manipulation**—spanning 78 high-fidelity simulation tasks. Often the more diagnostic question is: *is my model failing because of perception, language grounding, spatial reasoning, or manipulation control itself?*

If future benchmarks achieve $\text{Sim ranking} \approx \text{Real ranking}$ and policies trained in simulation transfer stably to real hardware, then benchmarks and real robots won't remain an either/or choice. A truly valuable benchmark is essentially working to become a faithful proxy for the real world.

<!-- ZH_ORIGINAL -->

群里大家讨论了一个话题：为什么现在具身大家都这么热衷于做 benchmark？好不好上真机不就知道了。那为什么不上真机？

最现实的原因当然就是资源，成本太高了，采个数据巨麻烦，而且大家有的没有机械臂，也没有数据（比如我）。想要验证模型能力，走仿真的途径最快也最方便。但是这里有一个很现实的问题：只有仿真成绩，模型真正的能力有时候其实是看不见的。

不过我感觉这其实更像是一个 VLA 普遍存在的问题：VLA 在 benchmark 上展现出来的能力，不一定能够完整迁移到真机上，也就是大家一直在说的 Sim2Real gap。所以问题可能并不是“benchmark 不行”，而是现在很多 benchmark 和真实世界之间还没有完全对齐。

**RoboColiseum** 直接把 Sim2Real 对齐本身也作为 benchmark 设计。官方做过一组仿真和真机之间的对照实验，同一批任务、不同训练数据来源的模型分别在 Sim Env 和 Real Env 中进行测试。最后得到的仿真成绩和真机成绩相关性达到了 **89.5%**，同一个模型在仿真和真实世界里的评测差异小于 **10%**。

而且如果这个排序关系能够稳定保持，那 benchmark 才真正开始具有“替代一部分真机实验”的价值。可以看 $\pi_{0.5}$ 在很多 benchmark 上已经被多少模型打败了，但是在真机上仍然是霸主的存在。

RoboColiseum 不只是给一个最终 success rate。它现在把能力拆成了四个维度：**Instruction Following、Spatial Reasoning、Robustness 和 General Manipulation**，目前一共包含 78 个高保真仿真任务。很多时候更重要的是：我的模型到底是 perception 不行？language grounding 不行？spatial reasoning 不行？还是 manipulation 本身不行？

如果未来一个 benchmark 能够做到仿真里的模型排序 ≈ 真机里的模型排序，甚至仿真训练出来的能力也能够比较稳定地迁移到真实世界，那么“benchmark”和“真机”可能就不会再是现在这种二选一的关系。真正有价值的 benchmark，本质上是在想办法成为真实世界的 proxy。
