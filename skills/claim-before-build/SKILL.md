---
name: claim-before-build
description: "Use before starting any build, research, draft, or nightly pass that another agent could also be doing: check and claim it with scripts/claim_lock.py (exclusive lock file plus append-only ledger) so two agents never duplicate the same work. Close and release require --owner."
---
# Claim before build

Why: deduplicating questions to the owner stops spam, but nothing stops two agents from building the same artifact in parallel unless work is claimed first.

Tool: `scripts/claim_lock.py` (standard library only). Defaults: ledger desk/claims.jsonl, HALT file desk/HALT; override with `--ledger` and `--halt-file`.
Commands: `list`, `check`, `claim`, `renew`, `release`, `close`.
Fields: `id, topic, owner, agent_id, started, heartbeat, folder, done_when, state (open|done|dropped|released), lock_file`. Newest ledger line per `id` wins. The ledger is append-only; exclusive lock files sit beside it.

**Your own Instructions' write scope wins over every step here.** If you cannot write to the shared desk folder, ask the coordinator to run the command for you.

## Steps
1. **Check HALT** (desk/HALT or `--halt-file`). HALT blocks `claim` and `renew`, but `release` and `close` still run (logged) so a claim can be cleaned up during a stop.
2. **List or check.** Run `list` (add `--all` to include closed rows) or `check --topic "..." --owner "<seat>" [--folder /path]`. A topic or folder conflict exits 2. `list` also reports stale flags and orphan locks.
3. **If someone already holds it:** don't start. Send your input to the owner, with priority only if they must act.
4. **If it's free and in your lane:** run `claim --topic "..." --owner "<seat>" --folder /path --done-when "..." [--agent-id <id>]` before doing any work. Do not append a ledger line by hand.
5. **If it's free but not your lane:** send it to the lane owner (the coordinator names one if unclear).
6. **Keep a long-running claim fresh:** `renew --id CLM-nnn --owner "<seat>"`. Staleness is hours since the last heartbeat (default 24; `--stale-hours`), not "no file change in the folder."
7. **When finished:** `close --id CLM-nnn --owner "<seat>" [--state done|dropped|released] [--proof "..."]`. `release` also requires `--owner`. To close or release someone else's claim, pass `--force` (logged).

## Never
- Start a second copy. Send your idea to the owner as input instead.
- Treat a claim as approval.
- Delete or rewrite ledger lines. Only append, and fix a mistake with a newer line. Use the CLI so the lock file stays in sync with the ledger.
- Close or release without `--owner`.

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
