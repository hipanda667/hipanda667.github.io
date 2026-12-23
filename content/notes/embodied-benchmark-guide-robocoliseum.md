---
title: "Embodied Benchmark Field Guide (1): RoboColiseum"
title_zh: "具身bench食用指南（1）"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-11-18"
note_id: "6afdc9df000000002a02792c"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["RoboColiseum", "Benchmarks", "Sim2Real", "Engineering"]
reading_time: "4 min read"
likes: "21"
featured: false
source_title: "具身bench食用指南（1）"
source_url: "https://www.xiaohongshu.com/explore/6afdc9df000000002a02792c"
excerpt: "Practical engineering notes on running RoboColiseum: hosted evaluation servers, official agent skills, WebSocket heartbeat timeout fixes (10s to 45s), dataset size (~200GB), and pros/cons."
excerpt_zh: "实战总结 RoboColiseum 评测流程与踩坑经验：官方托管仿真与全流程 Skill、WebSocket 心跳超时（10s 改 45s）、200G+ 数据集构成与优缺点。"
---

Even though routine coding, training, and evaluation engineering has been dramatically compressed by coding agents—letting even a freshman spin up benchmarks quickly—having run a benchmark once still makes subsequent iterations far smoother. This series collects my practical setup workflows and little tricks.

## Featured Benchmark: RoboColiseum

Its main selling point is **high visual and physical fidelity**—simulation and real-robot videos look remarkably close, with strong Sim2Real / Real2Sim consistency.

Compared with older benchmarks, the biggest difference is **officially hosted simulation**: the organizers provide a public endpoint, and you spin up your own policy server for remote evaluation (local evaluation is also supported if you aren't submitting to the leaderboard—which right now is full of Claude agents, haha).

Another thoughtful touch is the official end-to-end **agent skill** covering environment setup, checkpoint verification, secure login, job submission, and even dataset download, letting you focus mainly on model training and method innovation.

## Practical Pitfalls to Watch Out For

1. **Register on the website first:** Submit your team name and model name and wait for approval before running evaluation submissions.
2. **CLI login first:** Authenticate in the CLI with your email and password; afterward, agent workflows can handle the rest.
3. **WebSocket permissions:** The returned public address starts with `ws://`, which tools like Codex may block by default—make sure network permissions are opened.
4. **WebSocket heartbeat disconnects:** After submitting a job, unstable networks can cause repeated heartbeat timeouts; increasing the heartbeat wait window from `10s` to `45s` helps significantly.

## Benchmark Overview & Verdict

The base evaluation covers four categories—**Instruction Following**, **Robustness**, **Spatial Reasoning**, and **General Manipulation** (roughly 8–10 tasks each). The first two share a compact training split (~26 GB), whereas adding the latter two pushes total dataset size past **200+ GB**. A newer **Season II** track also adds *Fine Manipulation*, *Cross-Embodiment*, *Whole-Body Coordination*, and *Dexterous Manipulation*.

**Pros & Cons:** Compared with older benchmarks, RoboColiseum is much fairer because participants cannot locally tweak contact or success thresholds (unlike modifying judge bounds in LIBERO). On the downside, evaluation runs take longer, live rollout progress isn't directly visible (simulation videos only become downloadable after completion), and the 200+ GB dataset is heavy—better suited for medium-to-large research groups.

<!-- ZH_ORIGINAL -->

工程能力（即 coding、训练、推理等）目前虽然说已经被 Agent 全面取代掉了，成本压缩得很低，任何一个大一都可以在刷过一个 bench 后进行其他实验；但还是感觉刷过一次的人，后面再刷的效率肯定不一样。所以会陆续整理一些个人的经验总结和习惯流程，有小 trick 也会写出来。

## 本篇介绍：RoboColiseum

主要的卖点是高保真，仿真和真机看起来差不多，Sim2Real / Real2Sim 很一致。和之前古老 bench 相比，最大的区别是有**官方托管仿真环境**——官方给公网地址，我们来提供 policy server，把模型挂起来然后远程推理（不打榜也可以本地；这个榜目前全是 Claude 笑死）。

除此之外，一个很考虑评测体验的是，官方给了专门的全流程 skill，甚至包含了下载数据集，基本上需要管的只有自己模型训练和创新就好了，配置环境连接平台都可以交给 agent。

## 需要注意的点

1. 模型在评估之前，需要先在官网注册账号，提供 team 名称、模型名称等，等待审核过了之后才可以提交；
2. 在 CLI 里面需要先登录（提供邮箱和密码），之后就可以全部用 agent 执行了；
3. 返回的公网地址是 `ws` 开头的，Codex 看见会拒绝连接，这里需要打开全部权限；
4. 提交 job 之后可能会出现 WebSocket 多次因为心跳超时断开连不上的情况，可以把心跳等待时间从 **10s 调整到 45s**（网络不稳定导致）。

## Bench 介绍与评价

基础测试有四类：**Instruction Following、Robustness、Spatial Reasoning、General Manipulation**，每类大概 8～10 个 task。前两者共用一个数据集训练（约 26G，相对友好），后两者单独训练，加起来有 **200 多 G**。最近还更新了 **Season II** 赛道，包含四个子方向：Fine Manipulation（精细操作）、Cross-Embodiment（跨机器人形态迁移）、Whole-Body Coordination（全身协调控制）、Dexterous Manipulation（灵巧操作）。

和之前的 bench 相比相对公平了一些，没办法自己修改仿真或接触判断设置（比如在 LIBERO 里改判断界限）；但缺点是耗时较长、看不见实时机械臂推理进度、仿真视频必须成功结束后才可下载，同时 200 多 G 的数据集不太适合小规模专门去测，建议稍微大一些的组来测～
