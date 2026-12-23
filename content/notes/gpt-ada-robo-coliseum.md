---
title: "Didn't Expect GPT-Ada to Benchmark on Robo-Coliseum"
title_zh: "没想到GPT-Ada刷的这个bench"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-12-22"
note_id: "6b2a709c000000000f02ba2c"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["GPT-Ada", "Robo-Coliseum", "Open-RUA", "Benchmarks"]
reading_time: "3 min read"
likes: "14"
featured: true
source_title: "没想到GPT-Ada刷的这个bench"
source_url: "https://www.xiaohongshu.com/explore/6b2a709c000000000f02ba2c"
excerpt: "Looking calmly at GPT-Ada's Robo-Coliseum evaluation: how the Open-RUA harness changes scores by 14 points (83.1 vs 69.1), and why OpenAI targeted generality and OOD."
excerpt_zh: "冷静拆解 GPT-Ada 在 Robo-Coliseum 上的评测细节：内部框架 83.1 vs Open-RUA 69.1 的 14 分差异，以及为什么选这个高保真 Sim2Real 基准。"
---

Over the past few weeks the whole community blew up—from JEPA representations, Skydive, Ada, to academic fraud callouts. Near year-end everything erupted at once, and RedNote and X are flooded with anxiety about the future and AI commentary (including some really good posts).

Calming down and looking closely at GPT-Ada's Robo-Coliseum simulation results and real-robot demos: the actual performance doesn't even look *that* good yet—execution is quite slow, and some videos are sped up more than 10×. Most people are reacting to the model release itself rather than its actual results.

I guess the emotional explosion comes down to two reasons:
1. Top foundation-model labs stepped directly into robotics and wiped out the zero-shot claims everyone had been hyping, suggesting this paradigm may be the future.
2. Whether the current results are strong doesn't even matter—people feel they can't compete anymore and are anxious about picking a new research direction.

Still, I was curious how GPT-Ada actually performs and whether inspecting the experimental details reveals a way forward. Let's look at **Robo-Coliseum**.

Most interestingly, GPT-Ada ran Robo-Coliseum using **Open-RUA**—a framework released earlier (announced over a month ago, before the RUA label got so hot). Given training and evaluation timelines, Ada may have been trained months ago, evaluated this month, and released right after Skydive heated up the space.

Notably, the **harness makes a huge difference**: in OpenAI's own internal evaluation framework, GPT-Ada scored `83.1`, whereas switching to Open-RUA dropped it to `69.1` (a **14-point gap**). Under the unified Open-RUA harness, GPT-Ada (`69.1`) leads GPT-6.3 Astra (`54.1`) by 15 points. Meanwhile, compared models such as Gemini 4 Neon, Claude Fable 5.2, and Claude Opus 5.5 used `Agent2Act`.

Looking at it simply, three paths remain: (1) build benchmarks, (2) build harnesses, or (3) take a good nap.

As for the simulation benchmark itself: Robo-Coliseum emphasizes real-world fidelity and Sim2Real alignment—a pretty modern and fitting choice. OpenAI is targeting **generality and OOD**, which happen to be the two hardest problems that most earlier VLA/WAM papers either avoided or struggled on.

<!-- ZH_ORIGINAL -->

这几星期整个圈子全部炸掉。从 JEPA 表征、skydive、本质、Ada、学术打假，到了年末感觉大家都集中爆发了，情绪也一起爆发了。小红书和 X 上全是对未来焦虑、对 AI 分析等，其中不乏一些好文。

冷静下来后，仔细观察 GPT-Ada 刷仿真 Robo-Coliseum，以及做的真机实验：好像效果还没那么好，速度比较慢，有的视频甚至是加速十几倍。大家关注的大部分是这个模型发布而不是效果本身。

猜测大家情绪爆炸原因可能有两点：
1. 头部基模下场，并且把之前大家鼓吹的 zero-shot 全部杀光了，这意味着未来模型大概就是这种范式；
2. 效果好不好不重要，“我是做不成了”，为新方向选择感到焦虑。

瘫坐得累了，但很好奇 GPT-Ada 效果到底怎么样？看看具体实验细节能不能找出来活路，我们大胆猜测一下。

## Robo-Coliseum：猜测时间以及分析 Harness

最有意思是，GPT-Ada 用的是 **Open-RUA** 来跑 Robo-Coliseum，这个工作发得比较早一些，大概一个多月前有了宣发，当时 RUA 名称还没这么火。也就是说，按照训练和评估速度，Ada 可能是在几个月前训的，但是评估是在这个月，评估跑完等 skydive 发布热度一上来给大家来了个大的。

值得注意的是这个框架影响比较大：在他们自己跑的评测里面，用内部框架得分 **83.1**，但是换了 Open-RUA 则降至 **69.1**（相差 14 分）；在统一使用 Open-RUA 时，GPT-Ada（69.1）领先 GPT-6.3 Astra（54.1）15 分。对比的模型诸如 Gemini 4 Neon、Claude Fable 5.2 和 Claude Opus 5.5 用的是 Agent2Act。

这样简单地看，未来有三条出路：1. 做 bench；2. 做 Harness；3. 大睡。

## 关于仿真 Bench

Robo-Coliseum 主打的是真实世界和高保真 Sim2Real，选这个 bench 感觉比较合适、比较现代。OpenAI 锚定的是通用性和 OOD 问题，这两个恰恰是最难的，之前大部分 VLA/WAM 论文直接做这个问题很少，不谈或者说效果不怎么好。未来就是大睡！宣布进入大睡。
