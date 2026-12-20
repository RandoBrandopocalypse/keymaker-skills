---
name: self-exposure-audit
description: "Permission-first self-OSINT and data-broker opt-out workflow. Inventories an owner's public digital footprint read-only, blocks raw PII in trackers, and gates every opt-out or deletion behind explicit owner approval. Verified by scripts/exposure_audit_lint.py."
---

# Self-Exposure Audit (Permission-First)

Use this skill when an owner wants to find and reduce their own public digital footprint (data brokers, old social profiles, public search results, or leaked repo metadata) without scraping, unauthorized logins, or storing raw personal data in plain text.

## Hard Rules
1. **Self-only:** Audit only the owner's own public presence. Never run OSINT lookups on third parties without explicit legal and owner authorization.
2. **Read-only first:** Start with public, zero-login checks. Never log into accounts, scrape behind paywalls, or submit opt-out forms without the owner's explicit approval.
3. **Zero raw PII in trackers:** Log each finding using redacted slugs (`broker:example-people-search`, `handle:old-forum-id`) rather than raw emails, phone numbers, street addresses, or government IDs.
4. **Never pay a broker to remove you:** Legitimate opt-outs are free; flag paid removal upsells as `SKIP_PAID_UPSELL`.

## 4-Step Workflow
1. **Inventory (Read-Only):** Check high-signal public surfaces — major people-search brokers, search-engine snippets, forgotten social handles, public breach-notification metadata, and public git commit metadata.
2. **Triage:** Tag each row as `EXPOSED`, `KEEP_PUBLIC`, `OPT_OUT_SUBMITTED`, or `VERIFIED_REMOVED` with an ISO `evidence_date` (`YYYY-MM-DD`).
3. **Permission-Gated Opt-Out:** Present the `EXPOSED` rows to the owner for one-tap approval before submitting any removal form or sending any opt-out email. Set `owner_approved` to `yes` only after approval.
4. **Verify & Lint:** Re-check submitted opt-outs after 14–30 days to confirm removal, and validate the tracker with:

```bash
python3 scripts/exposure_audit_lint.py path/to/exposure-tracker.md
```

## Anti-Jobs
- Do not install unverified third-party "privacy cleaner" binaries or share credentials with third-party removal services.
- Do not auto-submit opt-out forms, send emails, or delete accounts on the owner's behalf without explicit approval.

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
