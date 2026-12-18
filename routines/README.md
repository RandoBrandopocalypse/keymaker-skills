# routines/

Reusable routine templates for scheduled and event-driven agent work. Every template follows the script-first rule (`scripts/routine_gate.py`) and passes `scripts/scrub-check.sh` (`LEAKS: 0`).

## Templates

- `script-first-routine-template.md` — Zero-inference change gate paired with `scripts/routine_gate.py` so repetitive routines stay silent when nothing changed.
