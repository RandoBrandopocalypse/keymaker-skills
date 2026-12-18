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
