# Contributing to bstack-kit

Every addition to `bstack-kit` must keep the stack portable, zero-leak, and easy to verify.

## Rules
1. **Subtract before adding.** Check `CATALOG.md` and `skills/README.md` first. If an existing skill or script already covers 70%+ of the job, upgrade it in place instead of adding a duplicate.
2. **Zero private data.** Never include personal names, family details, workplace references, private paths, account numbers, API keys, or hardcoded dollar figures.
3. **Zero external dependencies for scripts.** Keep Python scripts on the standard library and shell scripts POSIX/Bash portable.
4. **CLI parity.** Every Python script in `scripts/` must support `--help` (exit 0) and `--self-test` (exit 0).
5. **Pass the single-command gate before committing:**
   ```bash
   ./scripts/test_kit.sh
   ```
   A change is ready only when `scripts/sync_skills_index.py` succeeds, `scripts/scrub-check.sh` reports `LEAKS: 0`, and all syntax/CLI checks pass.
