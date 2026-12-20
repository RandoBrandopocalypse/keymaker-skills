# keymaker-skills

![status: experimental](https://img.shields.io/badge/status-experimental-orange) [![tests](https://github.com/RandoBrandopocalypse/keymaker-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/RandoBrandopocalypse/keymaker-skills/actions/workflows/tests.yml) ![license: MIT](https://img.shields.io/badge/license-MIT-blue)

Portable agent skills from the keymaker stack, a public skill kit in the spirit of pstack. This repo holds 48 scrubbed, reusable skills from the kit plus the burn-down funnel planning skill. Each skill is plain Markdown instructions with YAML frontmatter. Most are instructions only; the kit's helper scripts and playbooks are included under `scripts/`, `routines/` and `playbooks/`. They work in Claude.ai, Claude Code, and other agents that load SKILL.md folders.

This repo was renamed from its earlier skills-repo name. Old links redirect here.

The full stall-by-stall map, including scripts and playbooks, is in [CATALOG.md](CATALOG.md). The machine-readable index is [manifest.json](manifest.json).

## Skills

### Recall: local-first lookup, snapshots and dataset checks

| Skill | What it does |
| :--- | :--- |
| [`kb-first`](skills/kb-first/SKILL.md) | Ripgrep local knowledge bases before opening a web search; file dated fact/miss cards on new findings. |
| [`look-before-you-ask`](skills/look-before-you-ask/SKILL.md) | Run a local lookup pass before asking the owner a question a file already answers. |
| [`session-handoff-snapshot`](skills/session-handoff-snapshot/SKILL.md) | Write a 5-section dated session snapshot so neither the user nor the next session re-explains context. |
| [`verify-public-dataset`](skills/verify-public-dataset/SKILL.md) | Gate public CSV/JSON datasets on schema, row count, freshness, and uniqueness before reporting. |

### Money: deals, shopping, savings and paid-app checks

| Skill | What it does |
| :--- | :--- |
| [`bf-cart-import-rescue`](skills/bf-cart-import-rescue/SKILL.md) | Import messy cart screenshots/links and audit items into Beat It / Keep / Fake Markup / Price-Match Rescue. |
| [`bf-spoils-and-stacking`](skills/bf-spoils-and-stacking/SKILL.md) | Priority deal stacking (stackable, credit-eligible, urgent, stealth drops), spoils tracking, and a savings receipt. |
| [`bf-terminator-engine`](skills/bf-terminator-engine/SKILL.md) | Live store-page verification, fake-sale detection, and all-in cost checks. |
| [`check-the-number`](skills/check-the-number/SKILL.md) | Vet figures, totals, and comparisons against primary sources before reporting. |
| [`hardware-buy-gate`](skills/hardware-buy-gate/SKILL.md) | Gate hardware, homelab, and gadget buy-vs-wait calls behind verified live listings and resilience tier order (L0/L1 before L2–L4). |
| [`immediate-savings`](skills/immediate-savings/SKILL.md) | Find money the owner can keep within the next 30 days (refunds, dead or duplicate subscriptions, same-provider downgrades, bill calls) with no new card, account, or project; drafts only, the owner approves and sends. |
| [`own-my-masters`](skills/own-my-masters/SKILL.md) | Read-only inventory of employer-controlled assets (vested equity, plan shares, retirement money and loans, HSA/FSA, benefits), ranked by what a termination tomorrow would take, with prepared no-cash moves and a capped self-improving rule loop. |
| [`replace-paid-app`](skills/replace-paid-app/SKILL.md) | Score any paid app with domain-risk & export gates before building a 1-hour clean-room replacement. |

### Ops: routines, handoffs and multi-agent hygiene

| Skill | What it does |
| :--- | :--- |
| [`claim-before-build`](skills/claim-before-build/SKILL.md) | Claim shared work with `scripts/claim_lock.py` (exclusive lock file plus append-only ledger) so parallel agents never duplicate it; close and release require `--owner`. |
| [`do-it-dont-hand-it-back`](skills/do-it-dont-hand-it-back/SKILL.md) | Finish every step your tools can handle instead of bouncing chores or paste prompts back to the owner. |
| [`follow-through`](skills/follow-through/SKILL.md) | Stay with a task until the final step is verified complete (includes commitment-table lint gate). |
| [`home-node-remote-server`](skills/home-node-remote-server/SKILL.md) | Turn a spare home device into a hardened Tailscale-only remote node with zero public ports (includes 5-minute Wi-Fi/DNS triage). |
| [`one-voice-in-group-rooms`](skills/one-voice-in-group-rooms/SKILL.md) | Keep a single coherent spokesperson in multi-agent rooms. |
| [`org-alignment-architect`](skills/org-alignment-architect/SKILL.md) | Write a 7-field bot charter, sort changes into Tier 1 or Tier 2, and run a weekly hygiene check. |
| [`org-alignment-getting-started`](skills/org-alignment-getting-started/SKILL.md) | First conversation with a new owner to learn their bot roster, roles, and approval choices. |
| [`silent-backstage-handoff`](skills/silent-backstage-handoff/SKILL.md) | Coordinate backstage work quietly without noisy room chatter. |
| [`usage-guardrails`](skills/usage-guardrails/SKILL.md) | Script-first routine gating (`scripts/routine_gate.py`), two-strike error stop, and quiet agent-to-agent rules. |

### Build: hardware, teardowns and repo tooling

| Skill | What it does |
| :--- | :--- |
| [`artifact-vs-worker-rubric`](skills/artifact-vs-worker-rubric/SKILL.md) | Decide whether a new tool ships as Local Script, Single-File HTML, Claude Artifact, or Cloudflare Worker. |
| [`scan-to-8020-quote`](skills/scan-to-8020-quote/SKILL.md) | Turn 3D scan or caliper envelopes into factory-ready 80/20 aluminum extrusion BOMs and RFQs. |
| [`solo-operator-weekly-kit`](skills/solo-operator-weekly-kit/SKILL.md) | 7-day one-person company operating loop enforcing single-offer focus, distribution, feedback, and weekly cuts. |
| [`teardown`](skills/teardown/SKILL.md) | Structured teardown workflow for links, tools, and architectures. |

### Guard: proof, audit, privacy and leak prevention

| Skill | What it does |
| :--- | :--- |
| [`job-check`](skills/job-check/SKILL.md) | Maintain pass/fail check sheets per recurring job. |
| [`literal-log-write`](skills/literal-log-write/SKILL.md) | Write literal, auditable log lines with live quotes instead of paraphrased summaries. |
| [`miss-to-skill`](skills/miss-to-skill/SKILL.md) | Turn any miss into a skill fix, a detector, or a test: isolate it, verify it is real, write the guard, spread it, then tell the owner in one line. |
| [`no-page-no-proof`](skills/no-page-no-proof/SKILL.md) | Never cite a page or link as proof without actually reading it. |
| [`prove-it`](skills/prove-it/SKILL.md) | Verify finished work against live primary sources before calling anything done. |
| [`pstack-gate`](skills/pstack-gate/SKILL.md) | Pre-send adversarial self-gate and PR readiness & invariant gate (PASS/FAIL + max 2 refires) before replying or shipping. |
| [`self-exposure-audit`](skills/self-exposure-audit/SKILL.md) | Permission-first self-OSINT and data-broker opt-out workflow with zero-PII trackers and explicit owner approval. |
| [`whole-field-audit`](skills/whole-field-audit/SKILL.md) | Decompose a domain, spec, or corpus into atomic claims, check against primary evidence, and emit a contradiction and gap ledger. |

### Craft: design and clear presentation

| Skill | What it does |
| :--- | :--- |
| [`explain`](skills/explain/SKILL.md) | Explain how something works or why a choice was made in plain language. |
| [`extract-taste`](skills/extract-taste/SKILL.md) | Measure a design language from screenshots by script: palette with coverage shares, light/dark split, role colors, and 3 to 6 numbered one-line style rules, corrected by eye. |
| [`check-reply-length`](skills/check-reply-length/SKILL.md) | Before sending a message to the owner, catch replies with more than 3 sentences, more than one topic, or lists and headings. |
| [`k7-one-tap-asks-through-one-funnel`](skills/k7-one-tap-asks-through-one-funnel/SKILL.md) | Ask the owner with one-tap choices and a recommended default through one owning bot, and mark a decision waiting for his tap with 🔴 READY FOR YOUR TAP. |
| [`no-buried-asks-use-a-clickable-card`](skills/no-buried-asks-use-a-clickable-card/SKILL.md) | Put every request for the owner to act, decide, approve, or provide something in an easy-to-click card, never buried in prose. |
| [`on-screen-walkthrough-bubbles`](skills/on-screen-walkthrough-bubbles/SKILL.md) | Show where to click with step bubbles attached to page elements via a self-contained browser userscript; prepare locally and wait for the user's yes from the target device before installing. |
| [`one-bit-at-a-time`](skills/one-bit-at-a-time/SKILL.md) | Send the owner one small piece of information, one step, or one decision in at most 3 short sentences, then wait. |
| [`walk-through-decisions`](skills/walk-through-decisions/SKILL.md) | When several decisions, findings, or next steps are pending, present them one decision at a time. |
| [`one-load-bearing-thing`](skills/one-load-bearing-thing/SKILL.md) | Surface the single item that will break today instead of dumping a wall of text. |
| [`picasso`](skills/picasso/SKILL.md) | Borrow iconic design motifs legally and transform them cleanly before shipping visuals. |
| [`present-the-result`](skills/present-the-result/SKILL.md) | Lead with a scannable visual or tight verdict; fold supporting proof away. |

### Counsel: decisions and transparency

| Skill | What it does |
| :--- | :--- |
| [`check-then-ask`](skills/check-then-ask/SKILL.md) | Check local sources first; ask only when a real decision or missing fact remains. |
| [`open-decision-before-lock-in`](skills/open-decision-before-lock-in/SKILL.md) | Surface open decisions before locking in irreversible choices. |
| [`reframe-and-sharpen`](skills/reframe-and-sharpen/SKILL.md) | Surface 2–3 concrete mental models when the owner struggles to phrase a goal (`/reframe`), then restate and sharpen (`/sharpen`) before executing. |
| [`show-your-work`](skills/show-your-work/SKILL.md) | Keep an auditable decision log for multi-step work. |

### Planning

| Skill | What it does |
| :--- | :--- |
| [`burn-down-funnel-public`](skills/burn-down-funnel-public/README.md) | When you ask it to plan, prioritize, or triage, it sorts projects into areas you name, then 3 pillars and 1 focus, cuts each one to its kernel, and gives every task exactly one owner. |

## Install

- **Claude.ai:** run `python3 scripts/build_zip.py` (or download the ZIP from a release), then Customize > Skills > + > upload `dist/<skill>.zip`.
- **Claude Code:** copy the skill folder to `~/.claude/skills/<skill>/`.
- **Other agents:** copy the skill folder wherever your agent loads SKILL.md skills from.

## Scripts

| Script | What it does |
| :--- | :--- |
| `scripts/bom_8020_quote.py` | Build an 80/20 extrusion cut list, hardware count, and factory RFQ from a scanned part envelope. |
| `scripts/briefing_lint.py` | Lint a briefing for a word budget and filler or meta openers. |
| `scripts/build_bookmark_ledger.py` | Compile bookmark history, nightly sweeps, and sprint logs into one HTML and Markdown ledger. |
| `scripts/build_zip.py` | Build one upload-ready ZIP per skill folder. |
| `scripts/check_skills.py` | Lint skill frontmatter and fail on references to files that do not exist. |
| `scripts/choose_delivery_target.py` | Pick Local Script, Single-File HTML, Claude Artifact, or Cloudflare Worker for a personal tool. |
| `scripts/claim_lock.py` | Claim shared work with an exclusive lock file and an append-only ledger. |
| `scripts/comment_audit.py` | Scan code comments for TODO/FIXME debt, commented-out code, and obvious narration. |
| `scripts/commitment_lint.py` | Lint meeting commitment tables for owners, due dates, statuses, and overdue items. |
| `scripts/deal_stack_calc.py` | Compute stacked deal cost, out-the-door price, and fake-sale comparisons. |
| `scripts/decision_gate.py` | Lint a decision brief for one question, an explicit default, a reversibility tag, and low filler. |
| `scripts/decision_log_append.py` | Append and summarize six-column show-your-work decision-log rows. |
| `scripts/decision_log_lint.py` | Validate a six-column show-your-work decision-log table. |
| `scripts/decision_queue.py` | Rank open decisions, enforce daily caps, and route low-impact reversible items. |
| `scripts/enrichment_guard.py` | Gate enrichment API calls on personal-PII fields and a spend cap. |
| `scripts/exposure_audit_lint.py` | Validate permission-first self-exposure and data-broker opt-out trackers. |
| `scripts/field_audit_matrix.py` | Validate whole-field audit claims and render a contradiction and gap ledger. |
| `scripts/handoff_lint.py` | Validate session handoff snapshots for required headings, a date, and no placeholders. |
| `scripts/hardware_buy_gate.py` | Gate hardware buy-vs-wait calls on verified listings and resilience tier order. |
| `scripts/kb_lint.py` | Lint local Markdown fact cards for citations, freshness, and duplicate topics. |
| `scripts/local_ai_fit.py` | Recommend a local AI runtime and context ceiling from hardware-tier inputs. |
| `scripts/outage_readiness_check.py` | Check offline power, Wi-Fi/DNS, home-node, and local-AI outage readiness. |
| `scripts/render_result_card.py` | Generate picture-first chat cards and one-screen Page layouts from JSON. |
| `scripts/replace_paid_app_scorecard.py` | Score whether a paid app is worth replacing with a short build or an open-source drop-in. |
| `scripts/result_layout_lint.py` | Lint picture-first chat replies and one-screen Pages. |
| `scripts/route_bookmark.py` | Route a bookmark to a stall and list overlapping local skills. |
| `scripts/routine_gate.py` | Hash a probe and exit CHANGED, NO_CHANGE, or HALTED so an unchanged routine can stay silent. |
| `scripts/scrub-check.sh` | Scan the kit for leak patterns and require a zero leak count. |
| `scripts/solo_operator_scorecard.py` | Validate a 7-day solo-operator scorecard against the weekly kit guardrails. |
| `scripts/sync_skills_index.py` | Rebuild skills/README.md and manifest.json from live skill frontmatter. |
| `scripts/test_kit.sh` | Run the kit index sync, leak scan, script self-tests, and catalog invariants. |
| `scripts/verify_public_dataset.py` | Validate public CSV or JSON datasets for schema, freshness, completeness, and duplicates. |
| `scripts/xiao_local_ingest.py` | Pull a LAN camera snapshot and optionally send it to a local Ollama server. |

## Checks

`python3 scripts/check_skills.py` lints each skill's frontmatter (`name` matches the folder, `description` present), fails on any reference to a file that doesn't exist, and fails when a skill uses a term it never defines or promises a numbered list it never names. `python3 -m unittest discover -s tests` runs it plus the content checks. `bash scripts/test_kit.sh` runs the kit's own gates, including the leak scan. CI runs the tests and `scripts/test_kit.sh` on Linux, macOS and Windows.

## Releasing

See [RELEASING.md](RELEASING.md). Releases are built locally or by CI; publishing one is a manual, human step.

## What this does NOT do

- Skills are instructions, not enforcement. Nothing here acts on your accounts by itself.
- It is not a safety tool.
- It is not financial, tax or legal advice.

MIT licensed, see [LICENSE](LICENSE).

Contributing: [CONTRIBUTING.md](CONTRIBUTING.md). Security reports: [SECURITY.md](SECURITY.md).
