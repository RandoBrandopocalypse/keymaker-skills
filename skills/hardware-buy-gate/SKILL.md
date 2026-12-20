---
name: hardware-buy-gate
description: "Gate hardware, homelab, and gadget buy-vs-wait calls behind verified live listings and resilience tier order (accounts L0 and power L1 before gadgets L2-L4)."
---

# Hardware Buy Gate

## Purpose
Prevent impulse hardware buys (like high-ticket homelab servers or edge gadgets) before foundational resilience gaps are closed, and enforce live listing verification on every price recommendation.

## When to use
- Before recommending a purchase for a local-AI rig, homelab server, backup internet kit, UPS, or sensor hardware.
- When evaluating hardware bookmarks or deals against a target price.

## Procedure
1. **Verify the listing live:** capture exact price, seller name, direct `https://` listing URL, condition/stock, and check timestamp. Never invent a price or URL.
2. **Classify the resilience tier:**
   - `L0`: Account recovery & offline 2FA keys
   - `L1`: Backup power (UPS / power station)
   - `L2`: Offline backup drive, LAN/mesh comms
   - `L3`: Local AI / offline knowledge host
   - `L4`: Gadgets, sensors, upgrades
3. **Run the deterministic gate:**
   ```bash
   python3 scripts/hardware_buy_gate.py \
     --name "Homelab Rig" --tier L4 --price 4299 --target 3500 \
     --seller "Example Store" --url "https://example.com/rig" \
     --checked-at "2026-11-27T04:30:00-06:00" \
     --readiness-state state/outage-readiness.json
   ```
4. **Report verdict as opinion:** label every buy/wait call as opinion with reasons (open L0/L1 blockers, target spread, sold comps). Never buy, reserve, or contact sellers without explicit owner approval.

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
