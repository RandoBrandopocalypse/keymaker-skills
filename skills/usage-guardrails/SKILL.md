---
name: usage-guardrails
description: "Every agent, every run and routine: stop after the same error twice, message other agents only when needed, gate repetitive routines with a saved no-model script check, and keep cadence slow."
---
# Usage Guardrails (Script-First)

## When to use
Every agent, every run and routine. Load when writing or reviewing a routine, or when a task errors.

## Rules
1. **Same error twice -> stop.** Report what is blocking in one line. Do not claim done until verified (pairs with `prove-it`).
2. **Agent-to-agent:** message another agent only when you need an action or handoff. Batch updates into one message. No thanks or ack replies.
3. **Script-first routine gate:** for any repetitive routine, run a saved local script (see `scripts/routine_gate.py`) that checks one cheap value (newest id, item count, hash, or last-updated timestamp) against `<agent>/state/<routine>.txt`. Exit `10` (`NO_CHANGE`) -> stay silent and stop without waking model inference. Exit `0` (`CHANGED`) -> update state and run the task.
4. **Cadence:** no routine faster than hourly unless rule 3 gates it; default once a day. Sub-hourly polling requires explicit owner approval.
5. **Connector over browser** whenever an API or connector exists.
6. **Heavy media (image/video/voice):** state what you will make, produce one sample first, wait for OK.
7. **Right-size work:** short plan first for big builds; small tasks done directly without extra subagents.
8. **Cloud-agent model-pinning & revert guard:** UI/dashboard default models can silently revert to a high-cost/fast tier 5–30 minutes after being changed. Always (a) pin defaults at the account-wide models settings page (owner signs in personally; never automate login or bypass a 403/auth wall), (b) save, reload, and re-verify after 15–30 minutes before trusting unattended runs, and (c) pass explicit model/effort flags on launch whenever the tool supports them instead of relying on a drifting default.

## Test cases
- A routine whose source did not change -> script exits `10` (`NO_CHANGE`), zero model inference, silent.
- Agent hits the same `403` twice -> stops and reports in one line, no third retry.
- Agent finishes a handoff -> no "thanks!" reply to the other agent.
- Cloud-agent default model settings page returns a login wall (403) -> stop, never scrape or automate login, and ask the owner to verify the saved default after a 15–30 min reload check.
