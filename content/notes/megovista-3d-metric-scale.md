---
title: "Does 3D Information Really Carry Physical Meaning? Notes on MEgoVista"
title_zh: "3D信息真的带有物理意义吗？"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-10-13"
note_id: "6acd1add000000001303e517"
category: "interpretability"
category_label: "Interpretability & Representations"
category_label_zh: "可解释性与表征"
tags: ["3D", "Metric Scale", "MEgoVista", "Hand Reconstruction", "Physical Grounding"]
reading_time: "5 min read"
likes: "26"
featured: false
source_title: "3D信息真的带有物理意义吗？"
source_url: "https://www.xiaohongshu.com/explore/6acd1add000000001303e517"
excerpt: "Reading MEgoVista (arXiv:2609.16684): why monocular 3D hand reconstruction confuses 'looking right' with true metric scale, and why robots live in centimeters, Newtons, and seconds."
excerpt_zh: "从 MEgoVista（arXiv:2609.16684）探讨具身数据的物理尺度对齐：单目估计的先验尺度 vs 标定多目立体测量的真实 metric scale。"
---

In embodied AI—whether quadrupeds, robot arms, dexterous hands, or humanoids—whenever a model enters the real physical world to execute actions, one shared question is unavoidable: **does the model actually understand physical meaning?** More concretely, how is spatial motion recovered from vision anchored to true **metric scale**?

Even when a VLA outputs absolute joint angles, fitting those numbers doesn't automatically mean the model has formed an explicit, transferable representation of physical scale. If a humanoid is told to walk forward $N$ steps, it often has no real concept of a discrete step. If an object moves from $z = 0.7$ to $z = 0.9$, that $0.2$ only equals 20 cm if the coordinate frame itself is anchored to reality—not guessed by a network.

Consider training a dexterous hand from first-person human videos by extracting 3D/4D hand poses. Existing monocular hand reconstruction models (MANO, HaWoR, Dyn-HaMR) are already strong at mapping single-camera hands into "world-space" trajectories—yet **is that world-space actually the real world's metric space?** From a single 2D image, there is no unique depth answer: a larger hand farther away projects nearly identically to a smaller hand closer up. In 3D hand reconstruction, *"looking right"* and *"being metric-accurate"* are two different things—a few centimeters of wrist depth drift barely matters in CV, but directly becomes robot end-effector error upon retargeting.

## How MEgoVista (`arXiv:2609.16684`) Tackles Metric Scale

How do you turn that `"0.2"` in video into a real measurable physical distance? MEgoVista takes a refreshingly direct approach: if monocular depth is prone to guessing wrong, **mount multiple calibrated cameras and compute distance directly from a known physical baseline**.

MEgoVista uses a head-mounted **MEgo View** rig built around three fisheye cameras, where the center camera forms calibrated stereo pairs with the left and right cameras. Depth no longer comes purely from a neural prior (*"this hand looks roughly 40 cm away"*), but from real geometric measurement (*"given stereo disparity and known camera baseline, the hand must be here"*): the former is **prior**, the latter is **measurement**.

Second, single-frame MANO regressors often look fine per frame yet jitter across video, drift in wrist depth, or emit anatomically impossible poses. MEgoVista therefore optimizes the **entire sequence jointly** under five constraints: 2D reprojection, stereo metric depth, pose prior, temporal smoothness, and anatomical limits—so the resulting trajectory matches pixels, stereo depth, smooth motion, and real human finger kinematics simultaneously.

## Closing Thought on "Physics" in Embodied Data

Once model expressivity becomes sufficient and policies step beyond narrow in-distribution behavior cloning, grounding physical quantities—scale, coordinate frames, contact, force—becomes unavoidable. If we truly want to turn human video into robot training data, we have to face this head-on: **a robot does not live in normalized coordinates or reprojection error; it lives in a physical world measured in centimeters, Newtons, and seconds.**

<!-- ZH_ORIGINAL -->

在具身里面，无论是机器狗、机械臂、灵巧手还是人形，只要模型最后真要进入真实物理世界执行动作，就绕不开一个共同的问题：**模型真的能理解物理意义吗？** 也可以说，从视觉中恢复出来的空间运动，怎么被锚定到真实 **metric scale**？

对于 VLA，模型输出是绝对关节角，那模型就知道这个时候电机转动的角度在真实场景中转动了多少吗？模型能够拟合这些数值，却未必形成显式、可迁移的物理尺度表征。对象从 $z=0.7$ 移动到 $z=0.9$，看起来移动了 0.2，但前提是这个坐标系本身得和现实世界对齐；如果 scale 只是模型估出来的，这个 0.2 并不天然意味着现实里 20 cm。

我们训练一个灵巧手，使用 Human Video 提取 3D/4D 位姿。现有的 Hand Reconstruction（MANO、HaWoR、Dyn-HaMR）已经做得很强，能够把单目视频里的手提取到 world-space 的 trajectory，但这个 world-space 到底是不是现实世界里的 world-space？一只更大的手放得远一点，和一只更小的手放得近一点，投影到图片上几乎完全一样。所以 3D hand reconstruction 里面“看起来对”和“真对”其实是两件事：对于 CV 任务几厘米可能没什么，但如果下一步要 retarget 到 robot end-effector，这几厘米就会直接变成机器人动作误差。

## MEgoVista（`2609.16684`）的做法

视频里手移动的这“0.2”，怎么变成现实世界里真正可以测量的距离？它有个很暴力的做法 hhhh：单目深度不是容易猜歪吗，那我干脆多放几个相机，拿真实 baseline 直接把距离算出来。

MEgoVista 用的是头戴式 **MEgo View** 设备，核心是三个 fisheye camera，中间相机分别和左右两个相机构成 stereo pair，相机之间的 baseline 是提前标定好的。单目网络给你的更像是“我觉得这个手大概离我 40cm”，而 stereo 给的是“根据两个相机看到的位置差以及已知间距，这只手应该在这里”——**前者的 scale 是 prior，后者的 scale 来自 measurement**。

此外，单帧 MANO regressor 很容易每帧单独看都合理、连成视频后手一直在抖、wrist 在 depth 方向飘。所以 MEgoVista 把整段 sequence 一起拿出来优化，同时加入 **2D reprojection、stereo metric depth、pose prior、temporal smoothness 和 anatomical constraints**——投影回视频得对、深度得和 stereo 测量对上、前后运动不能乱跳，同时手指也得是人真能弯出来的。

## 关于具身数据的“物理”

模型只要开始离开固定数据分布，尺度、坐标系、接触、力这些物理量怎么 grounding 就会越来越明显。如果未来真的想把人类视频变成机器人数据，我们迟早都得面对这个问题：**机器人最终不是活在归一化坐标里，也不是活在 reprojection error 里，它活在一个以厘米、牛顿、秒为单位的物理世界里。**
