---
name: session-handoff-snapshot
description: "Write a tight, verifiable handoff snapshot (goal, verified facts, exact file paths, open blockers, and next step) whenever work pauses or switches agents so the user never has to re-explain context. Verified by scripts/handoff_lint.py."
---

# Session Handoff Snapshot (Recall Stall)

Use this whenever a multi-step stream pauses, wraps for the day, or hands off to another agent so neither the user nor the next session has to re-read long chat history.

## Required 5-Section Format
Every snapshot must contain these exact headings:
1. `## Goal` — One sentence naming the concrete end state.
2. `## Verified State` — Only facts and outputs verified live, each citing its file path or command result.
3. `## Artifacts` — Exact relative or workspace paths created or updated.
4. `## Open Blockers` — Human-only walls or external waits (or `None`).
5. `## Next Step` — The single smallest executable action to resume.

## Rules
- **Timestamp every snapshot** with date and timezone label (`YYYY-MM-DD HH:MM <TZ>`).
- **Zero placeholders:** never leave `TBD`, `TODO`, or unverified claims.
- **Lint before saving:** run `python3 scripts/handoff_lint.py <snapshot.md>` and fix any missing section or stale placeholder before handing off.
