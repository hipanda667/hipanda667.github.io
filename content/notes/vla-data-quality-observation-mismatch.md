---
title: "Can VLAs Zero-Shot RUA? Real-Robot Data Quality Lessons (arXiv:2611.22388)"
title_zh: "能不能让VLA立刻的zero shot过RUA啊啊啊"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-12-12"
note_id: "6b1d5e56000000000b00770f"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["Data Quality", "VLA", "Real-Robot", "Observation Mismatch", "Flow Matching"]
reading_time: "5 min read"
likes: "103"
featured: false
source_title: "能不能让VLA立刻的zero shot过RUA啊啊啊"
source_url: "https://www.xiaohongshu.com/explore/6b1d5e56000000000b00770f"
excerpt: "Reading Section 4 of arXiv:2611.22388 on real-robot data quality: expert-learner observation mismatch (53% vs 100%), trajectory redundancy in flow-matching imitation, and why representation matters."
excerpt_zh: "精读 2611.22388 第四章真机数据质量问题：专家-学习者观测失配（53% vs 100%）、停顿与纠偏冗余轨迹对 Flow Matching 动作块分歧的影响。"
---

Even though everyone is talking about RUA right now, I feel new subfields still run into old problems—as long as it's Embodied AI, the core bottlenecks remain shared. Back in March, posts argued VLA simply lacked large, diverse real-robot data (before terms like WAM/RUA even caught on); now it feels like the standard VLA paradigm itself may be fundamentally hard to scale.

Still, high-quality data has a huge impact on policy performance. Section 4 of `arXiv:2611.22388` discusses real-robot data quality with genuinely valuable insights worth referencing when doing real-robot collection.

## 1. Missing Visual Information During Teleoperation

One easily overlooked detail during teleoperation: **what the arm's wrist camera sees is completely different from what the human teleoperator sees.** Even for a simple pick-and-place task, a standing operator can see the target object immediately, while the robot's initial camera observation may contain *zero* visual information about the object.

In my own real-robot collection, the wrist camera always pointed forward while the target object sat higher up—so I moved the arm upward first, then pitched up to grasp. At inference time, the arm may never pitch up, because flow-matching predictions mix two modes: returning to home after grasping vs. departing from home. Without initial visual cues, the policy lacks causal grounding.

Their controlled experiment proves this starkly: demonstrations lacking initial visual cues yielded only `53%` arm-selection success (near random guessing), whereas incorporating an **active-search demonstration strategy** (moving to observe and confirm location before grasping) achieved **`100%`**. Especially under occlusion or blind spots, demonstrations must explicitly record the full *observe $\rightarrow$ decide $\rightarrow$ execute* sequence (leaning forward, turning, adjusting viewpoint) and retain the history frames needed for decision-making.

In imitation learning, this is known as **expert–learner observation mismatch** (de Haan et al., 2019; Swamy et al., 2022). This goes beyond ordinary data cleanliness (pauses, diversity)—it decides whether a task can succeed at all. If a task stubbornly refuses to work, check whether it was collected with hidden human-only observations.

## 2. Trajectory Redundancy and Pauses

This falls under data cleaning and post-processing. If teleoperation includes repeated retries or detours (like when you mess up halfway through a long task and feel too lazy to re-record—I definitely do that too!), the policy still learns those redundant trajectories. Even if jerk drops slightly, the policy continues fitting those detours.

Worse, pauses and corrective detours increase velocity and directional divergence between adjacent action chunks, because pauses map the same visual state to more uncertain actions. Fundamentally this comes back to flow-matching imitation learning: fitting a probability distribution over demonstrations cannot escape bad modes inside the training set.

Could we design a method that relaxes strict 1-to-1 data-quality requirements—learning underlying physical representations even from imperfect or failed trajectories? That is really what better **action representations** should aim for.

## Closing Thought

Social-media research notes aren't formal papers, so I'd rather skip fluff and defensive filler sentences that stretch forever without saying anything concrete, as well as evidence-free sci-fi A+B proposals. Often a candid comment from an experienced practitioner or a dense one-page post without commercial motives carries far more real insight.

<!-- ZH_ORIGINAL -->

## 觅蜂真机数据精读：来看看 VLA 的数据质量问题（2611.22388）

虽然大家都在讲 RUA 吧，但是我感觉新领域可能还是会有旧问题，只要都是 EAI 可能都是通用的吧。大概还是今年 3 月份，我还记得有一篇帖子讲述的是 VLA 缺少的是 data，大量的、多样的真机数据，那时候还没有 WAM/RUA 的名称。现在感觉可能只是 VLA 这类范式从根本上不适合 scale。

首先，高质量的数据对 policy 的影响很大，甚至说非常大。这篇论文在第四章讲述了关于数据质量的问题，我感觉还是很有 insight 和价值，在做真机的时候大家可以参考一下。

## 遥操作时候视觉信息缺失

在采集的时候，可能会忽略一个点：机械臂腕部相机其实是和遥操作人员的观察完全不同的。对于一个简单的 pick and place 任务，操作员站起来本身是可以看到被抓取的物体的，但是这个时候机械臂的初始观察是完全没有被抓物体信息的。

我做真机的例子就是，我采数据的时候，腕部相机始终对着前方，但实际物体在上方，我是先将机械臂移动到上方，再抬头去用夹爪抓取物体。这样做可能在推理的时候会导致机械臂不会抬头，因为这时候 FM 预测可能会同时包含我抓取完归位至 home，以及从 home 出发这两种状态。如果缺少这种初态观察，policy 会缺少因果关系。

他们做的对比实验就说明了这点：缺乏初始视觉线索采集策略（53% 选择使用什么机械臂成功率）接近随机猜测，而包含主动搜索策略达到了 **100%**——即先要操作让机械臂去观察，确认方位后再抓取。尤其是对于存在遮挡或盲区的任务，示教必须完整记录“观察–决策–执行”的序列，使前倾、转头、调整视角等信息获取动作进入训练数据，并保留决策所需历史图像。

在模仿学习中，这一问题被称为**专家–学习者观测失配（expert-learner observation mismatch）**（de Haan et al., 2019; Swamy et al., 2022）。这其实就不算是普通的数据质量问题了，是能不能决定任务成败的问题；如果 task 一直不 work，可以思考一下是不是数据没有采对。

## 数据的冗余问题

这其实正是数据清洗、后处理的工作了。如果遥操作中出现反复尝试、绕路等轨迹（或者是对于长难的 task 中间错了一点懒得重新采集，因为我是这样采集 hhhh），policy 仍然会保留学习这些轨迹——虽然 jerk 会降低让轨迹平滑一些，但仍然会继续拟合这些冗余轨迹。

并且发现，模型训练在受到停顿和纠偏轨迹影响后，相邻动作块在方向和速度上的分歧会变大。他们推测，在训练集中，停顿与扰动使同一状态对应了更具不确定性的动作，从而放大了相邻输出之间速度差异。这其实感觉本质上还是 FM 的问题：使用 FM 去训练一个概率模型，拟合的对象始终逃脱不了训练集中的数据，大家做的都是模仿学习。

能不能做一个工作能够降低所有模型对数据质量的要求？不再完全一比一地拟合数据，而是可以完全利用到错误的数据，从错误的数据中学习到底层的一些物理表征——这其实就是动作表征需要做的，需要找到一种合适的表征能够容纳这些需求。

## 最后

社交自媒体不像是论文，就不说垃圾话和场面话了，节约大家时间。关于 insight，有些时候还真不如看一些评论区的大佬随口发言，或者一页不到但是信息很满的帖子，这种没有什么商业目的、依靠经验和积累发言反而是最有价值的。也尽量避免那种拉得很长但不讲具体内容的防御性写作，以及没什么证据、只靠直觉写科幻 A+B 式的东西。
