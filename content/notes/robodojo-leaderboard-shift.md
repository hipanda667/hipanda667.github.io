---
title: "Wait—RoboDojo Has a New #1 Already?"
title_zh: "不是😨，robodojo又换第一了..."
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档"
date: "2026-10-30"
note_id: "6ae4a882000000000602335f"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["RoboDojo", "Benchmarks", "Agent", "VLA", "WAM"]
reading_time: "3 min read"
likes: "53"
featured: false
source_title: "不是😨，robodojo又换第一了..."
source_url: "https://www.xiaohongshu.com/explore/6ae4a882000000000602335f"
excerpt: "Reflections on Q0-Preview jumping to 78.20 on RoboDojo Open tasks versus pure VLA/WAM policies at 24.09, and the growing split between agentic/RSI rollouts and end-to-end policies."
excerpt_zh: "从 Q0-Preview 冲上 RoboDojo Open 类 78.20 分（纯 VLA/WAM 仅 24.09）看具身智能两条路线的分化：Agent/RSI 与纯策略模型。"
---

Wasn't AgiBot's GO-3 only #1 for three days?! Today the #1 score jumped by another 12 points. The atmosphere is starting to feel just like LLMs—where GPT and Gemini trade the #1 spot every two weeks—except now it's happening in robotics too.

Two months ago, everyone on the leaderboard was still in single digits; today scores have already shot up to 70+. It basically feels like another benchmark is getting saturated.

RoboDojo itself is a genuinely difficult benchmark with great original intent—largely covering the capabilities needed for real-world deployment. In particular, the **Open** task category provides no training data and tests brand-new tasks, which is the core general goal of Embodied AI; if truly solved, saying robots can work in homes wouldn't be an exaggeration.

The (current) #1 is **Q0-Preview**—very mysterious, without even listing which organization built it. Its Open score hits `78.20`, nearly `+17` points above AgiBot GO-3 from three days ago. Meanwhile, pure VLA/WAM policies currently top out at only `24.09`.

At this point, robotics has clearly split into two camps:
1. **Agent / RSI approaches**, evolving and accumulating experience through repeated rollouts.
2. **End-to-end WAM / VLA policies**, whose standalone capabilities are still bounded by their datasets and face cross-embodiment and cross-scene gaps.

Ignoring inference latency, cost, and iterative rollout overhead, the first camp has completely taken off in simulation. Still, climbing scores are a good thing: if we can build a massive general brain that handles novel tasks directly *without* test-time rollouts, solves inference speed, and pairs cleanly with robot APIs, general embodied intelligence really could work—and given current LLM inference economics, deploying such a model might even cost less than running dedicated 4B/7B models.

Search and rollout are fine in principle, as long as they don't become benchmark-hacking tricks. The real test is whether the model transfers cleanly to tasks it has never rolled out on before.

<!-- ZH_ORIGINAL -->

智元的 go3 到榜一我记得才三天吧？？？今天榜一又涨了 12 点。这个氛围越来越像 LLM 了，GPT 和 Gemini 半个月轮流当第一，在 robot 这里也开始了。

两个月前看榜单大家还都是个位数，今天的分数已经冲到 70 了。。。。感觉基本上又宣告了一个 bench 刷完了（）。

Robodojo 本身是一个很难的 bench，设计的初衷很好，基本上能概括到具身要实现落地的能力要求。特别是 open 类的 task，不提供训练数据，全新任务，算是 EAI 的核心 general goal，如果实现的话说进家里干活不过分。

（目前的）第一是 Q0-Preview，很神秘也没写是哪家。open 类 Score 能做到 78.20，比三天前的智元 go3 涨了快 17 个点。而目前的纯 VLA/WAM policy 分数最多只有 24.09。

就目前来看，Robot 已经很明显的分为两类了：一个是 agent/RSI，通过不断 rollout 进化积累经验；一类还是之前的 WAM/VLA。后者单点能力还是局限在数据集内，有跨本体跨场景等各种问题；而前者若不考虑推理时间和成本，以及不断 rollout 这种行为，在仿真上已经完全起飞了。

不过分数越来越高也是好事情，如果能够实现一个通用的超级大的大脑，不 rollout 能直接上手新任务，并且解决了推理速度的问题，结合 robot API 等，是真的能够实现具身智能的。而且看当前 LLM 实现的成本，如果用这种模型部署到机器人上，成本可能会比 4B、7B 那种模型还要低。

搜索和 rollout 是支持的，但不能来作为刷分的 trick。就看模型能不能迁移到没有刷过的 task 上了。
