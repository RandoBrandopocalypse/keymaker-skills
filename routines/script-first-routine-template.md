# Script-First Routine Template

Cut recurring routine inference usage by running a saved local script first (`scripts/routine_gate.py`) and waking model inference **only** when the watched source actually changed.

## Pattern

1. **Pre-flight & change gate (zero model inference):**
   - Run `python3 scripts/routine_gate.py --state <agent>/state/<routine>.txt --value "<cheap_fingerprint>"` (or wrap a local fetch that prints one deterministic fingerprint: newest ID, item count, mtime, or sha256).
   - Exit `10` (`NO_CHANGE`) -> stay silent, write nothing noisy, end immediately.
   - Exit `0` (`CHANGED`) -> persist the new fingerprint and hand off to the agent prompt.
2. **Scoped agent prompt (runs only on `CHANGED`):**
   - Read only the delta since the previous state.
   - Apply `skills/usage-guardrails/SKILL.md` (two-strike error stop) and `skills/prove-it/SKILL.md` (verify before reporting).
   - Output one concise update with evidence (file path, link, or command output).

## Example Routine Prompt Skeleton

```text
1. Run the local gate script for this routine.
   - If exit code is 10 (NO_CHANGE), stop immediately and stay silent.
   - If exit code is 0 (CHANGED), continue to step 2.
2. Inspect only the new or changed items since the last saved state.
3. Produce the smallest verified output and save the new state fingerprint.
4. If the same error happens twice, stop and report the blocker in one line.
```
