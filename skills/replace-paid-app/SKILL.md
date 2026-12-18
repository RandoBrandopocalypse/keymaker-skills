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
