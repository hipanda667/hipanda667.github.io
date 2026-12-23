---
title: "Real-Robot VLA Deployment Experience"
subtitle: "Direct translation of my original Chinese note: VLA的真机部署经验"
date: "2026-08-18"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
tags: ["Real-Robot", "Piper", "ROS", "Async Inference", "Deployment", "VLA"]
reading_time: "5 min read"
featured: true
source_title: "VLA的真机部署经验"
source_url: "https://www.xiaohongshu.com/explore/6a84369d0000000005028699"
excerpt: "Hands-on notes from deploying VLA policies on Piper robotic arms—covering the three-machine setup (training, inference, robot control), data collection, normalization checks, async inference, and debugging."
---

This is a personal summary of my real-robot deployment experience covering SFT data collection, model training, and real-robot serving. So far I have worked mainly with **Piper** arms; I will update this as I gain more hardware experience.

In most real-robot deployments, training and inference are separated. To keep things clear, I split the setup into three machines:
- **Training machine:** trains the model.
- **Inference machine:** serves the trained weights (Server).
- **Control / operation machine:** runs ROS and controls the arm (Client).

A full real-robot workflow builds on a policy (existing, reproduced, or modified), then connects Server and Client across three stages: **Data Collection $\rightarrow$ Training $\rightarrow$ Inference & Deployment**.

## 1. Data Collection (Control Machine)

If you are setting up a brand-new arm from scratch:
1. **Verify CAN communication first before touching ROS.** Loose wires or hardware issues happen often; use a simple script to confirm the arm connects reliably before bringing up ROS (ROS 1 or ROS 2 both work similarly here).
2. **Verify camera connections.** A powered USB hub lets a single laptop connect cameras and CAN adapters simultaneously (though a desktop/workstation is preferable over a laptop).
3. **Set up ROS communication** so both collection and inference client share the same ROS interface.
4. **Write or adopt a recording script.** Define your task, data format, and collection procedure clearly upfront. I used a dual-arm **Cobot Magic** setup recording **HDF5**. If you already know which policy codebase you will train on, record directly in its native format to avoid extra format conversions.

**Dataset scale:** Roughly `90–120` trajectories for complex long-horizon tasks, and `30–60` for simpler tasks. Keep demonstrations diverse—collecting lots of nearly identical trajectories adds little value.

**Piper tip:** Piper supports master and slave modes. Master mode has gravity compensation so you can drag-teach smoothly; slave mode is near unpowered. Double-clicking the teach button enters/exits teach mode to replay your dragged trajectory.

## 2. Training Machine

1. **Inspect data before training:** Write a quick script to filter out corrupted/garbage episodes, incomplete rollouts, or long static pauses.
2. **Enforce exact observation/action parity** between collection and training.
3. **Verify computed `norm_stats`:** Prefer the baseline repository's original normalization script; if you implement it yourself, double-check the stats so training doesn't collapse.
4. **Keep training and inference in the same repo whenever possible** to avoid version/config conflicts. For custom models, reuse the server from your simulation/baseline repo or integrate into deployment frameworks like `RLinf` or `OpenPI`; for reproducing/fine-tuning large baselines like $\pi_{0.5}$, using the official train+infer stack directly is usually cleanest.

## 3. Inference Machine (Server)

1. Run the inference server from the training repository on a fixed port so the client can continuously query it, keeping the server–client contract crystal clear.
2. **Decide synchronous vs. asynchronous inference:** For asynchronous inference, you can adopt an existing open-source implementation (such as LeRobot) or write your own—remembering to update client and server together.
3. **Tune action horizon and published chunk length:** Among `10`, `16`, and `25` that I tested, `16` felt best.
4. **Smoothness:** Adding **RTC** or interpolation smoothing makes motion noticeably smoother (mostly implemented on the client side, aligned with the server).

## 4. Control Machine (Client)

1. **Dry-run 5–10 steps before full rollout** to inspect whether predicted chunks contain sudden jumps or anomalies.
2. **Add safety guards** (joint/velocity limits) to prevent the arm from hurting anyone.
3. In my setup, the client directly publishes the absolute positions returned by the server without extra coordinate transforms.
4. For control-frequency trade-offs, NVIDIA's paper *How Fast Can I Run My VLA?* (`arXiv:2602.18397`) is a great read: practical VLA execution typically spans `10–100 Hz`, and `25–30 Hz` already works very well in my experiments. Add per-stage timing logs on the client to spot abnormal latency spikes—though the biggest latency chunk is usually policy forward inference itself.

Get the full end-to-end loop working reliably first, then optimize the details.
