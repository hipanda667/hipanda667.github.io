---
title: "Notes on WAM Pretraining (1): Does It Still Matter When Agents Dominate?"
title_zh: "关于WAM的预训练（1）"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-11-11"
note_id: "6af43f5e000000002c00c618"
category: "wam"
category_label: "World-Action Models"
category_label_zh: "世界动作模型 (WAM)"
tags: ["WAM", "Pretraining", "Embodied Agents", "Scaling"]
reading_time: "4 min read"
likes: "113"
featured: false
source_title: "关于WAM的预训练（1）"
source_url: "https://www.xiaohongshu.com/explore/6af43f5e000000002c00c618"
excerpt: "With Fable 5.2 and GPT6-Astra demonstrating strong zero-shot demos while Motubrain 2.0 livestreams 500k-hour WAM pretraining, what concrete capabilities does WAM pretraining actually provide?"
excerpt_zh: "在 Fable 5.2 与 Astra 强势表现下，结合 Motubrain 2.0 预训练直播及 GR00T 2、GE-Act 2.0 等工作，梳理 WAM 预训练到底带来了哪 7 点能力。"
---

*(Disclaimer: on the agent side, I have only run a few Astra robot-arm control experiments, so my views may be incomplete; this note also does not discuss RSI or coding-agent-style policies.)*

## Two Camps

On November 10, **Fable 5.2** was released, reaching `64.9%` on RoboDojo. Meanwhile, on November 11, **Motubrain 2.0** is still livestreaming its RMB 8.62M WAM pretraining run. It has only been 69 days since GPT6-Astra came out on September 3, and this debate between the two routes has left many people unsure whether working on WAMs still makes sense over the next few years.

Yet look at Motubrain 2.0's livestream: it has run for ~12.7 days, processed 768M samples across 200k steps using 500,000 hours of embodied data for pretraining, and is now continuing into livestreamed post-training.

## Generalization from Pretraining

A major reason people are bullish on embodied agents is that they need no post-training data and immediately execute on well-designed demos—even beating SFT'd VLAs. As I see it, both routes share the exact same selling point: **out-of-distribution generalization**, the core problem of robotics. For Fable / Astra, generalization is nearly solved, leaving execution speed and precision; for WAM, generalization itself is still the challenge.

*(Side note: local fine-tuning after large-scale WAM/VLA pretraining can erode pretrained capabilities—likely tied to the flow-matching head fitting a narrow fixed trajectory space. The gripper-inversion snag seen during Motubrain 2.0's livestream may also relate to this representation behavior.)*

Deploying raw Motubrain 2.0 checkpoints without target-task fine-tuning onto real robots across six randomized-distractor tasks raised average success from `23.15%` (10k steps) to `69.44%` (140k steps). On a Piper cup-hanging task, raw zero-shot scored `0/20` (Clean) and `2/20` (Random), while SFT on just 50 demos jumped to `18/20` (`90%`) and `16/20` (`80%`).

Combining **Motubrain 2.0, GR00T 2, Dyna-2, GE-Act 2.0, and GEN**, pretraining brings seven concrete benefits:
1. More training data yields higher success under identical frozen/post-training setups.
2. Single-digit demonstration fine-tuning lifts success sharply—requiring far less post-training data.
3. Zero-shot generalization improves with scale, unlocking more 0-to-1 tasks (`GE-Act 2.0`).
4. Holding robot data constant, adding human data during pretraining also lifts success.
5. Cross-embodiment transfer across robot morphologies (`GR00T 2`).
6. Language becomes genuinely useful under identical scene layouts.
7. Stronger in-context and test-time training (TTT) success rates.

Back to the core question: Fable and Astra have solved *"can it be done?"* and mainly lack speed—yet what if part of physical capability inherently comes from speed itself? WAM pretraining is beginning to show these abilities too, though it still needs partial post-training and trails agents on zero-cost generalization.

<!-- ZH_ORIGINAL -->

## Fable 乱杀的现在，做 WAM 预训练还有意义吗

（对于 agent，我只做过一些 astra 控制机械臂的实验，所以观点不一定准确，同时没有讨论 RSI、coding agent / policy 这种情况）

**两党之争**：11 月 10 号，Fable 5.2 发布，Robodojo 的分数已经达到了 64.9%；而今天 11 月 11 号，Motubrain 2.0 花费 862 万人民币的 WAM 预训练还在现场直播。目前这两条路线之争，在 GPT6-astra 9 月 3 号发布后也就仅仅过了 69 天而已，很多人不确定方向也不确定未来 4 年内到底做 WAM 还有没有意义，更有很多成为降临派，直接全部让 agent 来杀掉 VLA/WAM 就好了。

但是可以看 Motubrain 2.0 的训练直播，目前已经训练运行时长约 12.7 天，累计处理 7.68 亿次样本，训练 20w step，总共使用了 50 万小时的具身数据来进行预训练，目前则是仍在直播进行后训练。

## 预训练所能带来的泛化

Agent 很大原因被看好的之一，就是因为它不需要任何的后训练 data，在任何一个机械臂一个设计好的 demo 上都能够展现出执行能力，甚至能够超过 SFT 后的 VLA 模型。那为什么还要强调 WAM 的预训练？

我理解的是因为两个被大家看好的卖点都是一个，就是都能够展现出强大的分布外泛化能力，这是 robot 的核心问题。对于 Fable / Astra，泛化基本上接近解决，留下的是执行速度和执行精度的问题；而对于 WAM，则仍然是泛化问题。

先说个题外话：有些人发现，WAM/VLA 在大型预训练之后再进行局部微调之后是会破坏掉原来的预训练能力的，我感觉这个原因直接和训练目标很相关，flow matching 头去拟合的 action loss 总是固定的轨迹空间。Motubrain 2.0 在预训练的时候出现的岔子（把夹爪值做反了越训成功率越低）可能也和这种表征有关系。

这次直播锚定的问题之一也是 agent 所展现出来的能力，即预训练能否带来零样本组合泛化。结果能看到，Motubrain 2.0 直接把未经目标任务微调的 checkpoint 部署到真机上，在六项操作任务的随机干扰场景中，平均成功率从 1 万步的 23.15% 升至 14 万步 69.44%。

之前很多的预训练（类似 $\pi_{0.5}$）也仍然需要在具体任务上进行具体微调，预训练带来的提升是让微调效果更好、使用更少的数据。比如在 Motubrain 2.0 直播中展示的松灵 PiPER 挂杯任务：未做该任务微调时 Clean 成功 0/20、Random 2/20；加入 50 条任务示范做监督微调后，分别达到 18/20（90%）和 16/20（80%）。

结合 **Motubrain 2.0、GR00T 2、Dyna-2、GE-Act 2.0、GEN** 这些大规模训练的工作来看，我们可以总结出预训练带来的好处有：
1. 训练的数据越多，在冻结后相同配置后训练的成功率越高；
2. 进行个位数轨迹微调后的成功率会上升很高，也就是需要的后训练数据更少；
3. 可以实现零成本泛化，并且规模越大，实现的从 0 到 1 任务越多（GE-Act 2.0）；
4. 机器人数据不变下，额外加入人类数据进行预训练成功率也会上升；
5. 一个本体上采到的技能可以迁移给另一个本体，也就是本体迁移（GR00T 2）；
6. language 变得真的有用了，在改变语言后，相同布置 task 下成功率更高；
7. 上下文以及 TTT 的成功率提升。

回到意义：起码现在 Fable 和 Astra 虽然已经解决了“能不能”问题，只差速度的问题——但是！万一能力来源就正好来自这个速度所产生的呢？而 WAM 通过预训练也是能够展现出这种能力的，不过还依旧需要部分的后训练，在核心的零成本泛化上还是不如 agent。
