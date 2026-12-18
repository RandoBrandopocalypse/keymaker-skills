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
