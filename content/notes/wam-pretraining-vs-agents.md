---
title: "Notes on WAM Pretraining (1): Does It Still Matter When Agents Dominate?"
subtitle: "Direct translation of my original Chinese note: 关于WAM的预训练（1）"
date: "2026-11-11"
category: "wam"
category_label: "World-Action Models"
tags: ["WAM", "Pretraining", "Embodied Agents", "Scaling", "Real-Robot"]
reading_time: "4 min read"
featured: false
source_title: "关于WAM的预训练（1）"
source_url: "https://www.xiaohongshu.com/explore/6af43f5e000000002c00c618"
excerpt: "With Fable 5.2 and GPT6-Astra demonstrating strong zero-shot demos while Motubrain 2.0 livestreams 500k-hour WAM pretraining, what concrete capabilities does WAM pretraining actually provide?"
---

*(Disclaimer: on the agent side, I have only run a few Astra robot-arm control experiments, so my views may be incomplete; this note also does not discuss RSI or coding-agent-style policies.)*

## Two Camps

On November 10, **Fable 5.2** was released, reaching `64.9%` on RoboDojo. Meanwhile, on November 11, **Motubrain 2.0** is still livestreaming its RMB 8.62M WAM pretraining run.

It has only been 69 days since GPT6-Astra came out on September 3, and this debate between the two paradigms has left many people unsure about direction—wondering whether working on WAMs still makes sense over the next few years, with some arguing agents will just replace VLA/WAM outright.

Yet looking at Motubrain 2.0's live training run: it has run for ~12.7 days, processed 768M samples across 200k steps using 500,000 hours of embodied data for pretraining, and is now continuing into livestreamed post-training.

## Why Still Emphasize WAM Pretraining?

A major reason people are bullish on embodied agents is that they require **no post-training data**—on any robot arm with a well-designed demo setup, they immediately show execution capability and can even beat SFT'd VLA models. So why still emphasize WAM pretraining?

As I see it, both routes share the exact same selling point: **strong out-of-distribution generalization**, which is the core problem of robotics. For Fable / Astra, generalization is already close to solved, leaving **execution speed and execution precision** as the main bottlenecks. For WAM, generalization itself is still the central challenge.

*(Side note: some people observe that local fine-tuning after large-scale WAM/VLA pretraining degrades pretrained capabilities. I suspect this relates directly to the training objective—a flow-matching head fitting an action loss over a narrow fixed trajectory space. The gripper-inversion issue seen during Motubrain 2.0's pretraining livestream, where further training lowered success, may also be tied to this representation behavior.)*

## What Pretraining Brings (Using Motubrain 2.0 & Recent Works)

One question targeted by the livestream is the same capability agents display: **can pretraining yield zero-shot compositional generalization?** If a model trains on massive data covering grasping, placing, and diverse instructions, can it stitch those skills together? Deploying raw Motubrain 2.0 checkpoints without target-task fine-tuning onto real robots across six randomized-distractor tasks raised average success from `23.15%` at 10k steps to `69.44%` at 140k steps.

Earlier pretraining (like $\pi_{0.5}$) still required task-specific fine-tuning, where pretraining mainly made fine-tuning stronger and more sample-efficient. For example, on a Piper cup-hanging task in the Motubrain 2.0 livestream:
- **Without task SFT:** Clean `0/20`, Random `2/20`
- **With 50 demonstrations of SFT:** Clean `18/20` (`90%`), Random `16/20` (`80%`)

Combining large-scale runs such as **Motubrain 2.0, GR00T 2, Dyna-2, GE-Act 2.0, and GEN**, we can summarize seven concrete benefits of WAM pretraining:
1. More pretraining data yields higher success rates under the same frozen/post-training setup.
2. Very few trajectories (even single-digit demos) produce sharp post-training gains—requiring much less post-training data.
3. Zero-shot generalization improves with scale, unlocking more 0-to-1 tasks (`GE-Act 2.0`).
4. Holding robot data fixed, adding human video data during pretraining further improves success rates.
5. Skills collected on one embodiment transfer to another—cross-embodiment transfer (`GR00T 2`).
6. Language actually becomes useful: changing instructions under the same scene layout yields higher success.
7. Stronger in-context and test-time training (TTT) success rates.

Coming back to the original question: Fable and Astra have largely answered *"can it be done?"*, with speed remaining the gap—yet what if part of physical capability inherently comes from **speed** itself? WAM pretraining is beginning to exhibit these generalizable abilities too, though it still needs partial post-training and trails agents on true zero-cost generalization for now.
