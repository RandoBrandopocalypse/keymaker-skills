---
name: artifact-vs-worker-rubric
description: "Decide whether a new personal tool should ship as a Local Script, Single-File HTML, Claude Artifact / Desktop App, or deployed Cloudflare Worker before writing code. Prevents trapping daily multi-device tools inside a prototype host."
---

# Artifact vs Worker vs Local Script Rubric

Run this check before building any new app, dashboard, or utility in the Craft or Build stall.

## Decision script
```bash
python3 scripts/choose_delivery_target.py \
  [--multi-device] [--needs-auth] [--needs-state] [--headless] [--prototype]
```

## Targets
| Target | Use when | Avoid when |
| --- | --- | --- |
| `LOCAL_SCRIPT` | CLI, cron gate, file parser, or offline check | User needs to tap it from a phone |
| `SINGLE_FILE_HTML` | Offline-first dashboard or printable checklist | State must sync across devices |
| `CLAUDE_ARTIFACT` | 10-minute visual spike or desktop-only sandbox | Daily driver needed on phone + desktop |
| `CLOUDFLARE_WORKER` | Daily board, multi-device access, auth, or shared KV/D1 state | One-off throwaway script |

## Promotion path
Start with `CLAUDE_ARTIFACT` or `SINGLE_FILE_HTML` only when the shape is uncertain. The moment the user opens it from more than one device or relies on it weekly, promote it to `CLOUDFLARE_WORKER` with a clean repo and stable URL.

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
