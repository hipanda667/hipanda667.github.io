---
title: "Real-Robot VLA Deployment Experience"
title_zh: "VLA的真机部署经验"
subtitle: "Direct English translation of my original RedNote post"
subtitle_zh: "小红书原文存档（图文整理）"
date: "2026-08-18"
note_id: "6a84369d0000000005028699"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
category_label_zh: "基准与真机系统"
tags: ["Real-Robot", "Piper", "ROS", "Async Inference", "Deployment"]
reading_time: "5 min read"
likes: "333"
featured: true
source_title: "VLA的真机部署经验"
source_url: "https://www.xiaohongshu.com/explore/6a84369d0000000005028699"
excerpt: "Hands-on notes from deploying VLA policies on Piper robotic arms—covering the three-machine setup (training, inference, robot control), data collection, normalization checks, async inference, and debugging."
excerpt_zh: "基于 Piper 机械臂总结的 VLA 真机部署全流程：训练机/推理机/操作机三端划分、CAN 与相机检查、数据清洗与 norm_stats、异步推理/RTC 与安全调试。"
---

This is a personal summary of my real-robot deployment experience covering SFT data collection, model training, and real-robot serving. So far I have worked mainly with **Piper** arms; I will update this as I gain more hardware experience.

In most real-robot deployments, training and inference are separated. To keep things clear, I split the setup into three machines: **Training machine** (trains the model), **Inference machine** (serves weights as Server), and **Control machine** (runs ROS as Client).

## 1. Data Collection (Control Machine)

1. **Verify CAN communication first before touching ROS.** Loose wires or hardware issues happen often; confirm reliable connection with a script first, then build ROS (ROS 1 or ROS 2 both work similarly here).
2. **Verify camera connections.** A powered USB hub lets one laptop connect cameras and CAN adapters (though a desktop is preferable).
3. **Set up ROS communication** shared between collection and inference client.
4. **Recording script and format:** Define your task, format, and pipeline clearly. I used dual-arm Cobot Magic recording HDF5. Recording directly in your target training repo's format avoids extra conversions.

**Dataset scale:** ~90–120 trajectories for complex long-horizon tasks; ~30–60 for simpler ones. Keep data diverse—identical repeats add little value. On Piper, master mode has gravity compensation for drag teaching, while slave mode is near unpowered.

## 2. Training Machine

1. Inspect and clean corrupted episodes or long static pauses before training.
2. Ensure observation/action definitions match byte-for-byte between collection and training.
3. Verify computed `norm_stats` using the baseline repo's canonical script so training doesn't collapse.
4. Keep training and inference in the same repo whenever possible (or integrate into frameworks like `RLinf` / `OpenPI`).

## 3. Inference Machine (Server)

1. Expose the server on a fixed port with a clear server–client contract.
2. Choose **asynchronous vs. synchronous** inference intentionally (updating server and client together).
3. Tune action horizon and published chunk length—among `10`, `16`, and `25`, `16` worked best for me.
4. Add **RTC** or interpolation smoothing to make arm motion smooth.

## 4. Control Machine (Client)

1. Dry-run 5–10 steps before full rollout to catch sudden chunk jumps.
2. Add safety limits to prevent collisions or injury.
3. Publish absolute positions returned by the server directly.
4. Refer to NVIDIA's *How Fast Can I Run My VLA?* (`arXiv:2602.18397`): practical execution spans `10–100 Hz`, and `25–30 Hz` already works well. Add timing instrumentation on the client to pinpoint bottlenecks (usually model forward inference).

<!-- ZH_ORIGINAL -->

本篇为个人真机部署的经验总结，涵盖 SFT 的数据采集、模型训练、真机部署等环节，本人经验不是很充分，使用的仅有 Piper 机械臂，后续做多了会整理新的版本，如果有错误恳请指出。

大部分的真机部署应该是训练与推理分开，为了方便各个情况区分，以下我分成**训练机、推理机、操作机**，分别对应完成模型训练、权重部署的服务端、启动 ROS 的客户端。一个完整真机实验流程建立在 policy 上，主体是 server 和 client，流程大体是采集、训练、推理部署。

## 数据采集（操作机）

1. 在完整搭建 ROS 端之前，建议首先确保机械臂的 CAN 通信连接正常（有可能是接触不良/硬件问题，建议使用脚本确认）；机械臂能够正确连接之后再搭建 ROS 服务端（ROS 1 / ROS 2 都可以，区别不大）。
2. 确保相机的连接正常，可以买一个拓展插口方便同时插摄像头/CAN 等，当然不建议用笔记本。
3. 搭建 ROS 通信，采集和客户端是在一套 ROS 上的。
4. 写采集脚本或使用开源采集脚本：明确任务、数据格式和采集流程。我使用的是 Cobot Magic 双臂，采集 HDF5 格式数据；如果明确训练什么模型，也可以直接采集对应格式避免再转换一次。

**数据规模**：长时序复杂点的任务大概 90～120 条左右，其余大概 30～60 条左右，采集时尽量丰富一点，数据完全一样只是数量多就没有意义。**Piper 机械臂**：分为主臂（带重力补偿，可随意拖拽）和从臂（接近断电状态）模式，通过示教按钮进入示教与复现。

## 训练机

1. 开始训练之前检查数据，过滤掉采集错误、不完整或长时间静止帧的数据。
2. 确保训练端和采集端 observation / action definition 完全一致。
3. 检查计算好的 `norm_stats`，建议使用复现/baseline 原有仓库的计算脚本，避免训练崩掉。
4. 训练和推理尽量使用同一个仓库，方便管理避免冲突；自定义模型可接入原有 server 或 RLinf / PhyAI 等部署框架，微调 $\pi_{0.5}$ 等大 baseline 建议直接使用原版训练+推理。

## 推理机（Server）

1. 在实现训练的仓库里搭建服务端，通过固定端口发布，明确服务端与客户端契约。
2. 明确采用 **asynchronous 异步推理**还是 **synchronous 阻塞式**，异步推理需要客户端和服务端同步修改。
3. 确定 action horizon 和实际发布的 chunk 长度，目前尝试过 10、16、25，感觉 16 好一点。
4. 可以通过加入 **RTC / 插值平滑**让动作变得丝滑（主要在客户端，尽量在 server 端也对齐）。

## 操作机（Client）

1. 正式部署前建议进行 5 步、10 步的 debug，检查有无异常、chunk 是否突变。
2. 尽量写保护措施避免打人。
3. 我这里发布的就是 server 端直接返回来的绝对位置，没有加额外 transform。
4. 可以看一下英伟达的论文 `2602.18397` *How Fast Can I Run My VLA?*：总体 action 执行频率一般在 10 Hz 到 100 Hz 之间，目前实现在 25–30 Hz 效果就很 work；可在客户端加上时间 debug 定位异常耗时（大头通常是模型推理）。先确保整套流程跑通，再针对细节优化～（本篇无 AI 润色）
