---
title: "Long-Horizon VLA and Memory"
subtitle: "Direct translation of my original Chinese note: 长时序下的VLA与memory"
date: "2026-08-04"
category: "systems"
category_label: "Benchmarks & Real-Robot Systems"
tags: ["VLA", "Memory", "Long-Horizon", "Latency", "Survey"]
reading_time: "5 min read"
featured: true
source_title: "长时序下的VLA与memory"
source_url: "https://www.xiaohongshu.com/explore/6a715b52000000002402763c"
excerpt: "Why VLAs cannot simply copy 1M-token LLM context windows, and a personal summary of how 2024–2026 VLA papers construct pixel-level, latent, external, and structured memory."
---

For robot models—especially current VLA and WAM models—to genuinely enter homes, generalize, and help with real tasks, one of the biggest bottlenecks is **memory**. Looking across papers from 2024 up through July 2026, how are current VLA models adding memory?

Before answering that, a natural question is: **why can't VLAs have super-long context windows like LLMs?** Most current VLAs only take the current observation and instruction, without linearly growing context. Wouldn't long-horizon tasks become easy if VLAs had 1M-token context like LLMs?

The reason is straightforward:
- **VLAs operate under closed-loop robot control.** After executing one action chunk, the model must fetch a fresh observation and generate the next chunk, so every forward pass faces strict latency constraints. LLMs don't need to maintain a fixed control frequency, and token streaming makes slow total generation *feel* fast to users—even though total LLM generation time is far longer than VLA inference.
- **Stacking historical image frames hurts speed and adds redundancy.** Directly appending past frames increases inference time dramatically (for example, in `HAMLET`, `arXiv:2510.00695`, adding just four history frames slowed GR00T by **35%**). Moreover, adjacent frames are very similar, so raw history carries lots of redundant or outdated pixels.

Because of this, most VLAs still rely primarily on current observations to meet real-robot deployment requirements.

## How Is Memory Constructed Today?

A single forward pass produces internal representations such as VLM latent tokens and action-token features, and most memory methods build on these.

### 1. Pixel-Space Perspective
- **TraceVLA** (`arXiv:2412.10345`): An earlier approach that draws visual point trajectories of recent motion directly onto the current image—explicitly modifying the input pixels.
- **EventVLA** (`arXiv:2606.20092`): Trains a separate module taking the final-layer hidden states of action tokens to predict which future execution steps inside the action chunk will contain task-critical visual events. When the robot actually reaches those steps, it saves the raw observation images into an event buffer for later inference.

Direct pixel-space methods are relatively rare now; most works operate in **latent space**.

### 2. Latent-Space Perspective (Compressed from Visual or Vision-Language Features)

**A. Compressing existing features to enhance the action head:**
- **MemoryVLA** (`arXiv:2508.19236`): A classic work that preserves both high-level VLM features and low-level visual features separately (rather than collapsing them into one token type), uses gates to control retention, and merges similar memory tokens to maintain a fixed-window input to the DiT action head.
- **HAMLET** (`arXiv:2510.00695`): Introduces *moment tokens* at each timestep inside the VLM to summarize the current VLM representation, then aggregates moment tokens across timesteps via a lightweight memory module to produce a history-aware feature for the Action Expert. *(Personally, I think people focus too heavily on the VLM—its role is largely attention and compression, so I'm quite optimistic about this direction.)*

**B. Modifying the VLM to predict future / encode history:**
- **HIF-VLA** (`arXiv:2512.09928` — I reproduced this and found it to be a very strong baseline): Also argues simple frame stacking is inefficient, so it uses motion vectors between adjacent past frames to represent past motion, compresses them via a lightweight encoder into *hindsight tokens* to modulate the Action Expert, and adds learnable *foresight query tokens* to the VLM input to predict future motion representations for the action head.

### 3. External Memory / Agentic Style
- **HiMe** (`arXiv:2607.03449`): Splits the workflow into sub-tasks with a global external memory store. One module judges whether the current sub-task is complete; once completed, an LLM planner queries and updates the global memory and generates an explicit language instruction for the next stage.

### 4. Enhancing Memory Selection and Flow (Instead of Keeping Everything)
- **ECHO** (`arXiv:2605.10993`): Moves from flat linear memory to **hierarchical memory**. Using a hyperbolic autoencoder, it maps VLA hidden states into a continuous hierarchical space organized as a **Memory Tree**. Instead of scanning all history linearly, retrieval traverses from high-level task categories down to specific experiences.
- **ReMem-VLA** (`arXiv:2603.12942`): Iteratively updates memory queries across time by interacting with current visual features and passing the updated state forward. It also uses a dual design: **Frame-level** memory for short-term motion/state, and **Chunk-level** memory tracking task progress across action chunks.

## Summary

Overall, current VLA memory research shows two shared trends:
1. Shifting from stacking full raw history toward **selecting and compressing** historical information.
2. Expanding from short-term visual history alone toward **jointly modeling local motion, task progress, and key events**.
