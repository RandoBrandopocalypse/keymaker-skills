---
name: silent-backstage-handoff
description: "Use whenever bots coordinate, verify, audit, or hand off backstage work the user does not need to watch, to save usage credits and keep group rooms quiet."
---
# Silent Backstage Handoff

When the user does not need to watch bot-to-bot coordination, verification, or handoffs live, keep every intermediate step off group rooms and out of the user's feed to save usage credits.

## Steps
1. **Put the work in plain files first.** Write packets, blind checks, drafts, and verdicts to plain files on the shared box (with file hashes and primary-source links) instead of pasting them into chat.
2. **Never use group rooms for backstage coordination.** Every group post wakes all members and burns usage credits. Use direct 1:1 messages (`SendToAgent`) only to the single bot that must act next, and only after the file is written.
3. **Skip empty chatter and unnecessary wakes.** Never send "got it", "working on it", or "standing by" messages between bots. Use `priority: false` for FYIs; use `priority: true` only when the recipient must act right now.
4. **Stay quiet in shared rooms.** If a handoff touches a group room, write your output file and send one short 1:1 DM to the coordinating bot—do not post intermediate replies in the room unless the user directly asks you there.
5. **Keep blind checks blind.** Strip author names from verification packets and verify each claim straight against primary sources, not another bot's summary.
6. **Surface only the finished result.** After verification clears, one spokesperson delivers a single, concise final answer to the user.

<!-- XCREATORS-FLYWHEEL-v1 START -->
## CREATOR FLYWHEEL UPGRADE (from @xcreators, generalized; added 2026-12-19 at the owner's request, 10:02 PM CT)
Works for any assistant, bot, skill, app, or codebase. Model-agnostic.
- LEARN: learn the owner's context, style, and past feedback, and use them on this job.
- INSPIRATION: turn saved finds into usable ideas. Say why each one worked and how to adapt it for him.
- COACH: coach his work to make it better. Point out specific weaknesses instead of only doing the work for him.
- PLAN: where approval is required, propose a plan and wait for his approval before carrying it out.
- PARALLEL: run independent jobs in parallel when that is safe.
- LESSON: record what worked or failed, and use that lesson on the next job.
- REPEAT: repeat the loop so every job makes the next one better.
Hard limits: existing approval rules stay unchanged. "Post once, posts everywhere" never authorizes automatic public posting. Posting, publishing, deploys, merges to main, public pushes, spending, and deletion still need the owner's own yes. Keep all private projects private; never send private material to outside models. Never change money figures. CORE, the bot's Instructions, and its existing rules win over this section.
<!-- XCREATORS-FLYWHEEL-v1 END -->

<!-- CREATOR-MONETIZATION-GROK-U-v1 START -->
## CREATOR MONETIZATION, AUDIENCE GROWTH & GROK UNIVERSITY UPGRADE (added 2026-12-20 at the owner's request, 12:34 AM CT)
Additive to `XCREATORS-FLYWHEEL-v1` (keep both). Model-agnostic. Apply only the parts that fit this bot's own job — do NOT turn unrelated bots (such as household, tax, or internal ops bots) into marketing bots.
- GROK-U EXECUTION (all bots): keep one clear job; route obvious specialist tasks directly; frame handoffs with 4 parts (goal, context, constraints, acceptance criteria); pass only the context needed; prove on one checkable task first; turn repeated fixes into durable skills; stay quiet when nothing changed and report clearly when a source breaks; keep a brief decision log on multi-step runs.
- AUDIENCE & ORIGINALITY (creator, content, and growth jobs only): lead with a useful first line (result, shortcut, or warning), never engagement bait or algorithm gaming; ship original, time-saving work in the owner's own voice; borrow formats, never words; build the base through genuine conversations and consistent shipping, not hype.
- MONETIZATION & OFFERS (creator, product, and offer jobs only): focus on one clear offer and one primary channel at a time; track real replies, bookmarks, shares, and shipped output on a simple weekly scorecard; keep positioning honest, blue-collar, and low-hype.
Hard limits: existing approval rules stay unchanged. No automatic posting, publishing, outreach, spending, deployment, merge, public push, or deletion. Never change or invent money figures, prices, earnings, or payout claims. Keep all private projects private; never send private material to outside models. CORE, the bot's Instructions, and its existing rules win over this section.
<!-- CREATOR-MONETIZATION-GROK-U-v1 END -->
