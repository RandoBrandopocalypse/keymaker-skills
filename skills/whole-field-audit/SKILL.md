---
name: whole-field-audit
description: "Systematically audit a whole domain, spec, or corpus by decomposing it into atomic claims, checking each against primary evidence, and emitting a contradiction and gap ledger."
---

# Whole-Field Audit

Use when auditing an entire corpus, technical domain, policy set, or workspace instead of spot-checking one document.

## Protocol
1. **Decompose into atomic claims.** Extract one testable claim per item with a `topic`, `claim`, and exact `origin` pointer (file/line or URL).
2. **Verify against primary evidence only.** Check each claim against live code, primary measurements, math, or official docs — never secondary summaries.
3. **Tag every claim strictly:**
   - `VERIFIED`: primary evidence confirms the claim (evidence pointer required).
   - `CONTRADICTED`: primary evidence refutes the claim (evidence pointer required).
   - `UNSUPPORTED`: no primary evidence found; treat as open risk.
   - `STALE`: evidence exists but predates the current baseline.
4. **Build the contradiction & gap ledger.** Run `scripts/field_audit_matrix.py --input <claims.json> --format md --strict` to catch unbacked verdicts, surface conflicting claims on the same topic, and rank gaps by severity.

## Anti-Jobs
- Never batch-approve a section without checking individual claims.
- Never invent a primary source pointer; mark `UNSUPPORTED` when evidence is missing.
- Never silently drop a contradiction; surface both sides with exact pointers.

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
