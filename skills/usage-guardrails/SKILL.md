---
name: usage-guardrails
description: "Every agent, every run and routine: stop after the same error twice, message other agents only when needed, gate repetitive routines with a saved no-model script check, and keep cadence slow."
---
# Usage Guardrails (Script-First)

## When to use
Every agent, every run and routine. Load when writing or reviewing a routine, or when a task errors.

## Rules
1. **Same error twice -> stop.** Report what is blocking in one line. Do not claim done until verified (pairs with `prove-it`).
2. **Agent-to-agent:** message another agent only when you need an action or handoff. Batch updates into one message. No thanks or ack replies.
3. **Script-first routine gate:** for any repetitive routine, run a saved local script (see `scripts/routine_gate.py`) that checks one cheap value (newest id, item count, hash, or last-updated timestamp) against `<agent>/state/<routine>.txt`. Exit `10` (`NO_CHANGE`) -> stay silent and stop without waking model inference. Exit `0` (`CHANGED`) -> update state and run the task.
4. **Cadence:** no routine faster than hourly unless rule 3 gates it; default once a day. Sub-hourly polling requires explicit owner approval.
5. **Connector over browser** whenever an API or connector exists.
6. **Heavy media (image/video/voice):** state what you will make, produce one sample first, wait for OK.
7. **Right-size work:** short plan first for big builds; small tasks done directly without extra subagents.
8. **Cloud-agent model-pinning & revert guard:** UI/dashboard default models can silently revert to a high-cost/fast tier 5–30 minutes after being changed. Always (a) pin defaults at the account-wide models settings page (owner signs in personally; never automate login or bypass a 403/auth wall), (b) save, reload, and re-verify after 15–30 minutes before trusting unattended runs, and (c) pass explicit model/effort flags on launch whenever the tool supports them instead of relying on a drifting default.

## Test cases
- A routine whose source did not change -> script exits `10` (`NO_CHANGE`), zero model inference, silent.
- Agent hits the same `403` twice -> stops and reports in one line, no third retry.
- Agent finishes a handoff -> no "thanks!" reply to the other agent.
- Cloud-agent default model settings page returns a login wall (403) -> stop, never scrape or automate login, and ask the owner to verify the saved default after a 15–30 min reload check.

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
