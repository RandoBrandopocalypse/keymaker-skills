---
name: no-page-no-proof
description: "Use before calling anything verified, checked, confirmed, or 'looked at' from a website, app, or tool: an error, timeout, blank page, or partial load means the info was never seen, so it is UNKNOWN, not verified."
---
# No page, no proof

The mistake this prevents: a page errors out (site error, timeout, blank screen, login wall, partial load) and the bot still reports the thing as checked or verified. If you never saw the info, you verified nothing.

## Rule
- VERIFIED only when you actually read the value on the real page or tool result, with the source and the time you saw it.
- An error, timeout, blank page, "unavailable" message, missing section, or a subagent report that says it could not load is UNKNOWN. Say it plainly: "I could not see X because the page errored at <time>."
- Never fill the gap with what another page implies. Something seen on the dashboard does not verify the history page. Tag any guess from nearby data as INFERRED and name what it was based on.

## Steps when a page fails
1. Record exactly what failed: the page, the error text, and the time.
2. Retry once after a short wait, or try another route to the same info (a different menu path, a statement PDF, an email receipt, the bank side of the transaction).
3. If it still fails, report UNKNOWN for that item, list what you did see and when, and say what it would take to get it (a later retry, the owner looking himself, a phone call).
4. Never write "verified", "confirmed", "checked", or "looked with my own eyes" about info you didn't see.
5. If you already claimed it, correct it in your next message, log it as a correction, and count it as a miss.

## Self-check before sending
- For every VERIFIED tag, can I point to the exact screen or result where I read it?
- Did any page I relied on error, time out, or only partly load?
- Am I treating something missing as if it were confirmed?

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
