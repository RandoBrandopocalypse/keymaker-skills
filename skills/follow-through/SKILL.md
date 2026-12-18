---
name: follow-through
description: "Use when a task can only finish with the owner's hands (a setup, backup, sign-in, purchase, device step). Carry it all the way to a verified end state, not just to a hand-off."
---
# Follow-through

1. Name one owner bot and one backup bot for the task. Write both, plus a due date, in the tracker.
2. Prepare everything first: steps, links, files, shopping list. Shrink the owner's part to the fewest taps.
3. Walk them through one step at a time. Check each step yourself (look-before-you-ask) before giving the next.
4. If they go quiet: one reminder, then at 24 hours raise it to the chief-of-staff bot. If the owner bot goes silent, the backup takes over.
5. It's done only when you have seen the end state yourself (the file is on the drive, the setting is on), with proof. Log it.
6. Never drop it silently. Show its status in each brief until it's done or the owner cancels it.

## Commitment-table verification
- Record multi-item meeting or handoff commitments in a Markdown table with columns `Owner | Action | Due | Status` (`YYYY-MM-DD`, status in `OPEN | DONE | BLOCKED | CANCELED`).
- Run `python3 scripts/commitment_lint.py <file.md>` before closing a meeting or handoff to catch unassigned owners, vague deadlines (`ASAP`/`TBD`), overdue `OPEN` items, and duplicate commitments.
