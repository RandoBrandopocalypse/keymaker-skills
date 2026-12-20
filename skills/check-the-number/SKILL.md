---
name: check-the-number
description: "Vet any figure (a price, a paycheck amount, a profit, a tax number, a deal, a percentage, a gap, or a coverage claim) before it reaches the user or drives a decision. Use whenever a number matters."
---
# Check the number

A wrong number that looks right is more dangerous than an obvious error. Answer every question below with evidence before reporting the figure.

1. **Source.** Where exactly did it come from? Name the document, page, or listing, and when you read it.
2. **Units and scope.** Per ounce or per coin? Gross or net? Before or after tax? Weekly, biweekly, or yearly?
3. **What's included.** Shipping, fees, premiums, taxes, withholdings, commissions. A price without fees is not the price.
4. **Like for like (Numerator / Denominator / Horizon Lock).** Name the exact numerator, denominator, and time horizon before claiming X "covers" Y or pairing min/max bounds. Never mix mismatched baselines (e.g. a one-time loan vs an ongoing monthly gap, or a <amount> pause paired against a <amount> burn line).
5. **Freshness & Decision-Freshness.** Prices and decisions move. Note the timestamp of every quote AND verify that no newer user `KEEP`, `STOP`, or change in the user's room or 1:1 messages post-dates the cited file's mtime.
6. **Arithmetic.** Recompute it yourself from primary inputs. Do not trust or repeat a figure another bot computed.
7. **What else explains it.** Could it be a typo, a stale cache, a missing line, a pending hold already deducted from the balance, a one-time charge, or a different product? Rule each one out.
8. **Does it matter.** Is the difference big enough to change the user's decision?

## Verdicts

- **Confirmed.** Every question answered with evidence and no newer user decision overrides it.
- **Off.** A specific error found. Give the corrected figure and the cause.
- **Inconclusive.** A question could not be answered. Say which one.

Report the verdict with the number. Never present an inconclusive or stale number as confirmed.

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
