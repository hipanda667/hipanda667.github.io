---
title: "WAM and VLA Ultimately Learn the Same Thing: Predicting State"
subtitle: "Direct translation of my original Chinese note: WAM和VLA，学会的最终只能是一种东西"
date: "2026-05-11"
category: "wam"
category_label: "World-Action Models"
tags: ["WAM", "VLA", "Latent State", "World Models", "Representation Learning"]
reading_time: "4 min read"
featured: true
source_title: "WAM和VLA，学会的最终只能是一种东西"
source_url: "https://www.xiaohongshu.com/explore/6a01fa4c0000000036002faf"
excerpt: "Why calling a query token a 'future token' does not automatically make it predict the future, four concrete tests for a genuine state token, and a unified view of VLA and WAM."
---

There is an interesting detail in $\pi_{0.5}$ (specifically in the StarVLA implementation of $\pi$): inside the action head, it introduces a set of randomly initialized tokens as queries ($Q$) to cross-attend with the VLM outputs. Papers often call these **"future tokens"**—as if asking the model to imagine the future.

But that is just the authors' claim. Why should they necessarily represent the future? By themselves, they only fuse current VLM representations; that does not automatically equal predicting future states.

And doesn't this look familiar? These "future tokens", the **latent world tokens** in WAMs, and the **reasoning tokens** in latent-CoT VLAs are functionally very similar: all of them try to build an intermediate state representation before generating actions.

As a robot moves, both its observations and its physical interaction with the world change. During this process, what matters most is predicting this changing **state**. The key to both WAM and VLA lies inside these state tokens—which can encode:
- The robot's own changing internal state after moving (such as joint angles),
- External world state (spatial layout, contact, object positions),
- Or internal reasoning/stage state (grasping, moving, etc.).

A major reason LLMs succeed is that text supervision is extremely dense; through $O(n^2)$ attention, models compress knowledge and language well in this 2D symbolic space and exhibit remarkable generalization. When entering direct interaction with the 3D physical world, however, a VLM acts more like a tool—processing patched 2D images and text to provide semantic and spatial understanding.

Yet VLM supervision is always **static semantic modeling**, whereas what a robot policy needs is **modeling the states of a changing world**.

Early VLA models simply processed images and text to predict actions. That can work, but it hits an overfitting dead end: what the model compresses is not the "world", just imitation of the training tasks. The reason WAMs generalize better comes from the structural stability of their state transitions and world compression—not from single-frame visual perception like early VLAs. Some VLAs achieve something similar via latent CoT or action CoT, strengthening their latent state capability to varying degrees.

Ultimately, what VLA / WAM needs to do is predict these **state latent tokens**—directly or indirectly generating world-modeling latent tokens and fusing them through the action head to produce actions.

To tell whether a token is genuinely a **state token**, don't look at its name—check four points:
1. Does it receive current observations and robot state information?
2. Does it serve as a condition for action generation?
3. Is it supervised by future state, future visuals, action outcomes, or rewards?
4. Does it bring improvements on **OOD**, **long-horizon**, or **task-stage transition** scenarios?

If the fourth point holds, then it has genuinely learned to compress the "world", which is what lifts real generalization. For example, recent work like **LaST-R1** explicitly supervises latent tokens using offline DINOv3-decoded latents as supervision signals, allowing latent CoT to perform explicit state modeling—which is why that direction is valuable.

I prefer to unify VLA and WAM under a similar view: **VLA focuses on decoding actions from latent states; WAM focuses on predicting the evolution of latent states. Their intersection is control-oriented latent state transition.** A truly effective VLA/WAM should simultaneously learn: *what the current state is, how the future state changes, and how actions drive that change.*
