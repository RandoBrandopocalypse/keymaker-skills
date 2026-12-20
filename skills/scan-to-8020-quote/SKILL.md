---
name: scan-to-8020-quote
description: "Turn a 3D scan (e.g., Bambu Lab S1 or phone LiDAR) or measured part envelope into a verified 80/20 T-slot aluminum extrusion cut list, hardware BOM, and ready-to-send factory RFQ (flat-pack or pre-assembled)."
---

# Scan-to-80/20 Quote Workflow

## When to use
When the user wants a custom aluminum extrusion frame, desk rig, enclosure, or mounting rack built around a real scanned or measured object without hand-calculating cut lengths and hardware counts.

## Steps
1. **Capture dimensions:** Extract bounding box `W × D × H` (mm or inches) from the 3D scan export (`.stl`/`.obj`/`.3mf`) or user measurements, plus cable/airflow clearance per side (default `10mm` or `0.5 in`).
2. **Pick profile series:**
   - Light desk rigs / displays / sensors: `1010` (1 in) or `2020` (20mm).
   - Heavy workstations / servers / workbench frames: `1515` (1.5 in) or `4040` (40mm).
3. **Generate exact cut list & RFQ:** Run `scripts/bom_8020_quote.py`:
   ```bash
   python3 scripts/bom_8020_quote.py --name "<project>" --w <W> --d <D> --h <H> --units in --clearance 0.5 --series 1010 --preassembled
   ```
4. **Verify before quoting:** Confirm outer footprint fits the target desk/space, check cable routing clearance, and confirm whether the supplier quotes pre-assembled vs. flat-pack.
5. **Draft only:** Hand the finished RFQ markdown to the user to send; never place an order or contact a vendor without explicit approval.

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
