---
title: "The Current Landscape of Embodied AI Benchmarks"
title_zh: "具身的bench现状"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-08-31"
note_id: "6a957a2b000000000b025221"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["Benchmarks", "LIBERO", "RoboDojo", "RoboTwin 2.0", "DM0.5"]
reading_time: "5 min read"
likes: "91"
featured: false
source_title: "具身的bench现状"
source_url: "https://www.xiaohongshu.com/explore/6a957a2b000000000b025221"
excerpt: "Field summary of four major embodied benchmarks I recently ran—LIBERO, RoboDojo (with DM0.5 notes), RoboTwin 2.0, and LIBERO-Pro/Plus—covering compute cost, evaluation pitfalls, and practical tips."
excerpt_zh: "结合亲身刷榜经历总结当前四大具身基准的特点、训练推理成本与踩坑点：LIBERO、RoboDojo（含 DM0.5 榜一解析）、RoboTwin 2.0 与 LIBERO-Pro/Plus。"
---

Embodied benchmarks can feel chaotic right now—few cleanly isolate real model capability, and without a sharp research question it's hard to validate a proposed module. Having run several benchmarks recently, here is my personal summary of their traits, compute costs, and quirks.

## 1. LIBERO

The classic veteran. Everyone jokes it's saturated (while still running it), with scores near 99–100%. Its big advantage is **speed and low cost**: training plus evaluation can finish in a single day, and pairing with LIBERO-Plus / LIBERO-Pro cheaply expands stress tests—making it ideal for fast debugging and sanity checks.
- **Tips:** On 8 GPUs, ~10 epochs already reach ~99% SOTA (4B–7B models take ~6–22 hours); smaller chunk size and batch size around `128` work well.

## 2. RoboDojo

From the RoboTwin authors—much harder, with most policies still around ~20%, combining simulation and real-world dimensions across **Memory**, **Long-Horizon**, and **Precision**. Compared with saturated LIBERO, RoboDojo provides far sharper discrimination.

At the time of writing (Aug 31, 2026), Dexmal's **DM0.5** ranked #1 with `24.90` score / `19.34%` average SR (notably `47.74` / `47.44%` on Memory vs. #2's `13.37` / `12.11%`, while $\pi_{0.5}$ scored less than half). Architecture-wise, DM0.5 combines a 4B VLM + 680M Action Expert pretrained on ~150k hours of robot, egocentric, and 3D-reconstructed data with history context modeling, Embodiment CoT, and Trajectory Alignment. On the systems side, Vision TensorRT + FlexAttention + FP8 + Triton + CUDA Graph cut RTX 4090D latency from `534.04 ms` to `57.49 ms` (~9.29× speedup) while keeping LIBERO 2,000-episode SR intact (`98.45%` $\rightarrow$ `98.40%`).

## 3. RoboTwin 2.0

Impressive dual-arm ALOHA benchmark supporting Real2Sim2Real workflows with genuinely challenging tasks. The downside is **massive compute cost**: 50 tasks × 2 settings (clean/random) × 100 episodes = **10,000 evaluation episodes**, with training taking 2–3 days and hard tasks (up to 1,700 steps) taking half a day for a single task. I'd rate it 6/10 right now (would be 8/10 if not for some models mixing clean + random training data to inflate the hard random leaderboard).

## 4. LIBERO-Pro & LIBERO-Plus

Huge advantage: **zero extra training required**—just run inference directly in roughly half a day. Pro requires slightly more evaluation rollouts than Plus (and had a couple minor bugs on task perturbations when I ran it), but overall very worthwhile since everyone runs LIBERO anyway.

<!-- ZH_ORIGINAL -->

是不是感觉具身的 bench 有点混乱呢？我感觉很少有能够直接验证模型能力的 bench，而且如果没有一个很清晰的问题，只是加上自己的创新模块，通过这些 bench 也很难验证自己的动机。这几天刷了不少 bench，这里总结一下各个 bench 的特点、需要的资源、推理训练的注意点以及部分个人吐槽。

## 1. LIBERO

算是老前辈了，大家都在吐槽被刷烂了（虽然还在刷 hhhh），分数大部分接近满分，单看这个很难看模型能力。但优点是实验量少、训练快（一天能做完训练+评估），结合 LIBERO-Plus 和 LIBERO-Pro 可以低成本扩展实验量，很适合检验创新点、跑通与 debug。
- **Tips**：8 卡训练大概 10 个 epoch 效果就很好了（4B–7B 模型约 6～22 小时），建议 chunk 小一点、batch size 128 左右。

## 2. RoboDojo

RoboTwin 作者的另一个工作，难度比较大，大部分分数还在 20% 左右，分成了 **Memory、Long-Horizon、Precision** 等维度，区分度比接近饱和的 LIBERO 明显更强。

截至 2026 年 8 月 31 日，原力灵机的 **DM0.5** 取得榜一（综合得分 24.90 / 平均成功率 19.34%，其中 Memory 维度 47.74 分 / 47.44% 成功率，而第二名仅为 13.37 分 / 12.11%，$\pi_{0.5}$ 不到其一半）。从预训练看，DM0.5 采用 4B VLM + 680M Action Expert、约 15 万小时多源数据，并加入历史上下文建模、Embodiment CoT 与 Trajectory Alignment；推理侧通过 Vision TensorRT、FlexAttention、FP8、Triton Kernel 与 CUDA Graph 在 RTX 4090D 上将延迟从 **534.04 ms 降至 57.49 ms**（约 9.29× 加速），在 2,000 个 LIBERO episodes 上成功率仅从 98.45% 变为 98.40%。

## 3. RoboTwin 2.0

很惊艳，双臂 ALOHA 任务，理论上可实现 Real2Sim2Real，部分 task 很有难度。缺点是实验量巨大：完整 50 个 task 分为 clean 和 random，训练约 2–3 天，评估 $50 \times 2 \times 100 = 10,000$ 个 episode，难的 task 步数上限 1700，单个 task 甚至能跑半天。给到 6 分（本来能给 8 分，因为现在很多模型用 clean + rand 共同训练来测 rand，把原本很难的 rand 榜刷得虚高）。

## 4. LIBERO-Pro / LIBERO-Plus

最大优点是成本低，不需要额外训练直接推理，大概半天就能完成。Pro 相对 Plus 推理量更大一些（跑 task 扰动时遇到过一点小 bug），总体上还是很值得做的 bench。（少部分使用了 AI 润色来准确表达）
