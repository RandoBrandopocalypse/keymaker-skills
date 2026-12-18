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
