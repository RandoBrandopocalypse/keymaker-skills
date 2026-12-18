# Bookmark-to-Skill Router

Turn raw saved links, posts, and technical notes into reusable agent skills without stacking duplicate files.

## 1. Seven Skill Stalls

Route every incoming bookmark into exactly one stall:

| Stall | Code | What belongs here |
| --- | --- | --- |
| Recall | `SM-RECALL` | Search, local knowledge bases, memory indexing, transcript retrieval |
| Money | `SM-MONEY` | Budgeting, deal verification, price tracking, receipts |
| Ops | `SM-OPS` | Routines, scheduling, usage guardrails, agent coordination |
| Build | `SM-BUILD` | Code workflows, hardware specs, CLIs, deployment pipelines |
| Guard | `SM-GUARD` | Verification gates, security rules, leak checks, audit harnesses |
| Craft | `SM-CRAFT` | Design systems, writing style, presentation, UX polish |
| Counsel | `SM-COUNSEL` | Decision frameworks, adversarial review, trade-off analysis |

## 2. Mandatory Subtract-Before-Add Gate

Before drafting a new skill from a bookmark:
1. Run `python3 scripts/route_bookmark.py "<bookmark summary>"` against `skills/`.
2. Check `overlap_skills` and `action`:
   - `UPGRADE_OR_REPLACE` -> upgrade the strongest existing skill in place or record a replacement candidate; never create a duplicate.
   - `NEW_DRAFT` -> verified gap; draft the smallest working SKILL.md with clear test cases.
3. Name the gate level:
   - `AUTO` — read, research, draft, local script test, leak scrub.
   - `TAP` — live skill deletion, routine activation, external sends/posts, purchases, or public pushes (requires explicit owner approval).
4. Run `./scripts/scrub-check.sh .` and require `LEAKS: 0` (exit `0`) before staging for public export.
