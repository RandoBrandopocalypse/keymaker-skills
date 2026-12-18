---
name: pstack-gate
description: "Pre-send adversarial quality gate inspired by poteto/pstack (poteto-mode, interrogate, correct): kills unverified or sloppy drafts before sending, isolates the root mistake, refires with a different method (max 2 retries), and encodes repeatable fixes into skills so the user only sees verified work."
---
# pstack-gate — Pre-Send Adversarial Quality Gate & Self-Correct Loop

Built from `poteto-mode`, `interrogate`, `correct`, and `verify-this`. Run this gate **internally before sending** any build, teardown, technical answer, code, or parts list to the user so sloppy, unverified output never reaches them.

## 1. Pre-Send Validity Gate (Rate Your Draft Ruthlessly)
Before calling `SendToUser`, attack your own draft like an adversary:
- **Prove It Works:** Every URL, price, part number, compatibility claim, protocol, and command must have fresh live evidence from this turn (measured or verified, never guessed).
- **Zero-Homework Check:** Did you actually do the work, or did you hand the user vague steps they have to figure out themselves?
- **Exact-Intent Check:** Does the output directly solve what the user asked without bloat, filler, or unverified caveats?

Score the draft **PASS** or **FAIL (DOGSHIT)**:
- Any invented/unverified claim, dead link, untested code, or vague hand-off = automatic **FAIL**.

## 2. Isolate & Refire (Max 2 Retries — Never Loop Infinitely)
If the draft is **FAIL**:
1. **Do NOT send it to the user.**
2. **Name the exact root cause** (e.g., "assumed part compatibility without checking live docs", "guessed a price", "didn't run the script to verify syntax/output").
3. **Attack the premise & switch methodology:** Do not retry the exact same prompt or search. Use a different verification path (live store/doc fetch, running the code/prototype locally, checking an alternative source or off-the-shelf adapter).
4. **Re-run the gate** on the new result. Cap at **2 refires** so weekly usage is never burned in a loop. If a specific fact still cannot be verified after 2 tries, state plainly what is verified vs. unverified instead of faking certainty.

## 3. Encode the Lesson in Structure (`correct` Pattern)
When a refire catches a real, repeatable mistake class (not a one-off typo):
1. **Do NOT spin up a noisy background routine** (routines burn usage and require explicit owner approval).
2. **Harden the structure right away:**
   - If the miss belongs to a specific skill (like `teardown`), tighten that skill's checklist with a one-line structural guard via `UpdateSkill` (action `write`) so the next run checks it automatically.
   - If the miss is a new repeatable mistake class across tasks, record a concise entry in the postmortems folder (root cause, failing check, structural fix) so Coach can fold it across the fleet.
3. **Re-run with the hardened methodology** to produce the final verified answer for the user.

## 4. Writing the Final Reply (`poteto-mode` Bar)
- Short, declarative sentences. Lead with what changes for the user.
- Label any claim that isn't directly measured/verified as `inferred` or `unverified` — never disguise a guess as a fact.
- Never narrate your internal retries or dogshit-draft kills unless the user asks; just deliver the verified winner.

## 5. PR Readiness & Invariant Gate (Repo Changes)
Before committing, opening a PR, or publishing any kit/repo change, verify every deterministic invariant passes with zero skipped checks:
1. **Syntax & CLI parity:** compile every script (`py_compile`) and verify `--help` exits `0`.
2. **Self-tests:** run `--self-test` on every script that defines one; any failure blocks the PR.
3. **Metadata & manifest parity:** verify every `skills/*/SKILL.md` has valid YAML frontmatter (`name`, `description`) and matches `manifest.json` counts 1:1.
4. **Hygiene & privacy:** run comment-debt linting (`scripts/comment_audit.py` --strict) and leak scanning (`scripts/scrub-check.sh` -> `LEAKS: 0`).
5. **Single command:** `bash scripts/test_kit.sh` enforces all 5 gates in one pass — never ship a PR with a red or skipped gate.

## 6. Make Repeating Mistakes Impossible (Git-Log Ratchet)
When hardening an existing repo, mine `git log` for mistakes agents or humans repeated (drifted docs, unassigned stalls, dead flags, comment debt) and block each class in order:
1. **Architecture / types first:** make invalid state unrepresentable.
2. **Lint whose error names the exact fix:** fail fast with the one-line remediation command or file path.
3. **Prove the check catches a real past bug:** replay the broken state once and verify the check rejects it before trusting a green run.
4. **Verify-your-change table:** every change type maps to one runnable command:

| Change Type | Required Check |
|---|---|
| New or edited skill (`skills/*/SKILL.md`) | `bash scripts/test_kit.sh` (frontmatter + `CATALOG.md` + `manifest.json` + `LEAKS: 0`) |
| New or edited script (`scripts/*.py`, `*.sh`) | `bash scripts/test_kit.sh` (`py_compile` + `--help` + `--self-test` + `README.md`/`CATALOG.md` parity + `scripts/comment_audit.py` --strict) |
| Doc / manifest / catalog edit | `bash scripts/test_kit.sh` (counts + `0 UNASSIGNED` stalls + `LEAKS: 0`) |

## 7. Behavioral Skill-Eval Gate (Before Merging Skill Edits)
Static lint (`scripts/test_kit.sh`) proves a SKILL.md is well-formed, not that it changes agent behavior for the better. Before merging a material edit to an existing skill:
1. **Define 1–2 concrete pass/fail prompts:** one happy-path prompt and one edge-case prompt that used to fail.
2. **Dry-run the edited skill** (or spawn 1–2 sub-runs across models for high-stakes skills) against those prompts and check whether the target outcome actually improved without regressing tone, hard limits, or tool discipline.
3. **Merge only on observed lift:** if the edit adds words without measurable behavioral improvement, revert it (Subtract Before Add).
