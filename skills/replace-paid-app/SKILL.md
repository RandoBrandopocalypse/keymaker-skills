---
name: replace-paid-app
description: "Score a recurring paid app or per-seat SaaS subscription before rebuilding it in 1 hour or switching to a free open-source drop-in; verify for 7 days before canceling."
---

# Replace a Paid App in 1 Hour

Use this skill whenever an owner asks whether to cancel a recurring software subscription by building a small custom replacement or switching to a vetted free/open-source drop-in.

## 1. Score Before Building
Run `scripts/replace_paid_app_scorecard.py` on the subscription:
- `--name`: subscription or SaaS name
- `--monthly-cost`: recurring monthly price per seat (or annual / 12)
- `--seats`: number of paid seats (default `1`)
- `--build-hours`: estimated setup or build time in hours (default `1.0`)
- `--hourly-value`: owner time value per hour (default `25.0`)
- `--risk`: `low` (notes, trackers, basic PDF signing), `medium` (reminders, team workflows, self-hosted OSS), `high` (payments, tax, security, regulated legal/audit compliance)
- `--features`: count of core features actually used weekly
- `--oss-alternative`: vetted free/open-source drop-in if one already exists (skip DIY coding when a mature OSS tool fits)

## 2. Verdict Rules
- **`USE_OSS_DROP_IN`**: A mature free/open-source tool covers the job with low/medium risk. Deploy or adopt the OSS tool instead of writing custom code from scratch.
- **`REPLACE_NOW`**: Build only the 20% of features actually used weekly (`<= 2` hours, low/medium risk). Prefer a single-file local HTML/SQLite app, a small CLI script, or a single-user static site + serverless Worker.
- **`BUILD_PROTOTYPE_FIRST`**: Check for a free or lower paid tier first; do not start a multi-day rebuild without explicit approval.
- **`KEEP_PAID`**: Never DIY or casually self-host high-risk payment, tax, security, or regulated legal/compliance tools; keep the paid plan, downgrade, or cancel only if unused.

## 3. Worked Case: Per-Seat PDF Signing (DocuSign -> Free/OSS Drop-In)
A 15-seat team paying 45 USD/seat/month (8,100 USD/yr) just to sign routine PDFs:
```bash
python3 scripts/replace_paid_app_scorecard.py \
  --name "DocuSign Team PDF Signing" \
  --monthly-cost 45 --seats 15 --build-hours 2 --risk medium --features 3 \
  --oss-alternative "Documenso / OpenSign"
```
- **Routine/internal PDFs (`--risk medium`):** returns `USE_OSS_DROP_IN` (8,100 USD/yr saved; payback `0.1` mo). For occasional single-person signing, built-in OS PDF markup (macOS Preview / Windows Edge / Stirling-PDF) costs 0 USD with zero hosting.
- **Regulated legal/audit-trail contracts (`--risk high`):** returns `KEEP_PAID` — do not drop third-party tamper-evident audit certificates when legal compliance requires them.

## 4. Safe Cutover (No Data Loss, No Surprise Cancels)
1. Export all existing data and signed records from the paid app first.
2. Ship the minimal replacement or OSS drop-in and verify it against real daily files.
3. Run in parallel for 7 days and verify backups/exports.
4. Present the verified result and annual savings to the owner; cancel or downgrade the paid subscription only after explicit owner approval.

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
