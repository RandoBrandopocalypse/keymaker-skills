# keymaker-skills Catalog (by stall)

Complete map of the **49 skills**, **33 runnable scripts**, **1 routine template**, and **2 playbooks** in `keymaker-skills`. Every entry passes `scripts/test_kit.sh` (`LEAKS: 0`).

## 1. Recall (`SM-RECALL`) — Local-first lookup, snapshots & dataset verification
- `skills/kb-first/SKILL.md` — Ripgrep local knowledge bases before opening a web search; file dated fact/miss cards on new findings.
- `skills/look-before-you-ask/SKILL.md` — Run a local lookup pass before asking the owner a question a file already answers.
- `skills/session-handoff-snapshot/SKILL.md` — Write a 5-section dated session snapshot so neither the user nor the next session re-explains context.
- `skills/verify-public-dataset/SKILL.md` — Gate public CSV/JSON datasets on schema, row count, freshness, and uniqueness before reporting.
- `scripts/build_bookmark_ledger.py` — Unified bookmark ledger builder (HTML + Markdown, status-ID deduplication).
- `scripts/handoff_lint.py` — Zero-dep validator enforcing all 5 handoff headings, ISO date stamp, and zero `TBD`/`TODO` placeholders.
- `scripts/kb_lint.py` — Zero-dep local Markdown KB linter checking citations, expiry/staleness, and duplicate topic slugs (`--self-test` verified).
- `scripts/verify_public_dataset.py` — Zero-dep CSV/JSON schema, freshness, null-rate, and uniqueness validator.

## 2. Money (`SM-MONEY`) — Deal verification, shopping & SaaS ROI
- `skills/bf-terminator-engine/SKILL.md` — Live store-page verification, fake-sale detection, and all-in cost checks.
- `skills/bf-cart-import-rescue/SKILL.md` — Import messy cart screenshots/links and audit items into Beat It / Keep / Fake Markup / Price-Match Rescue.
- `skills/bf-spoils-and-stacking/SKILL.md` — Priority deal stacking (stackable, credit-eligible, urgent, stealth drops), spoils tracking, and a savings receipt.
- `skills/check-the-number/SKILL.md` — Vet figures, totals, and comparisons against primary sources before reporting.
- `skills/hardware-buy-gate/SKILL.md` — Gate hardware, homelab, and gadget buy-vs-wait calls behind verified live listings and resilience tier order (L0/L1 before L2–L4).
- `skills/replace-paid-app/SKILL.md` — Score any paid app with domain-risk & export gates before building a 1-hour clean-room replacement.
- `skills/immediate-savings/SKILL.md` — Find money the owner can keep within the next 30 days (refunds, dead or duplicate subscriptions, same-provider downgrades, bill calls) with no new card, account, or project; drafts only, the owner approves and sends.
- `skills/own-my-masters/SKILL.md` — Read-only inventory of employer-controlled assets (vested equity, plan shares, retirement money and loans, HSA/FSA, benefits), ranked by what a termination tomorrow would take, with prepared no-cash moves and a capped self-improving rule loop.
- `scripts/hardware_buy_gate.py` — Zero-dep hardware buy-vs-wait CLI gate checking live listing proof and resilience tier order (`--self-test` verified).
- `scripts/replace_paid_app_scorecard.py` — Zero-dep CLI scorer computing payback months, risk score, and replace/keep verdict.
- `scripts/deal_stack_calc.py` — Zero-dep Decimal deal-stacking, out-the-door cost, and fake-sale calculator (`--self-test` verified).

## 3. Ops (`SM-OPS`) — Routines, handoffs, remote resilience & multi-agent hygiene
- `skills/usage-guardrails/SKILL.md` — Script-first routine gating (`scripts/routine_gate.py`), two-strike error stop, and quiet agent-to-agent rules.
- `skills/claim-before-build/SKILL.md` — Claim shared work with `scripts/claim_lock.py` (exclusive lock file plus append-only ledger) so parallel agents never duplicate it; close and release require `--owner`.
- `skills/do-it-dont-hand-it-back/SKILL.md` — Finish every step your tools can handle instead of bouncing chores or paste prompts back to the owner.
- `skills/follow-through/SKILL.md` — Stay with a task until the final step is verified complete (includes commitment-table lint gate).
- `skills/one-voice-in-group-rooms/SKILL.md` — Keep a single coherent spokesperson in multi-agent rooms.
- `skills/silent-backstage-handoff/SKILL.md` — Coordinate backstage work quietly without noisy room chatter.
- `skills/org-alignment-architect/SKILL.md` — Write a 7-field bot charter, sort changes into Tier 1 or Tier 2, and run a weekly hygiene check.
- `skills/org-alignment-getting-started/SKILL.md` — First conversation with a new owner to learn their bot roster, roles, and approval choices.
- `skills/home-node-remote-server/SKILL.md` — Turn a spare home device into a hardened Tailscale-only remote node with zero public ports (includes 5-minute Wi-Fi/DNS triage).
- `routines/script-first-routine-template.md` — Zero-inference change-gate routine skeleton paired with `scripts/routine_gate.py`.
- `playbooks/bookmark-router.md` — Seven-stall bookmark intake and Subtract-Before-Add deduplication workflow.
- `playbooks/home-device-remote-server-runbook.md` — End-to-end hardened remote-node runbook over private mesh networking.
- `scripts/claim_lock.py` — Exclusive lock-file and append-only ledger CLI for `claim-before-build` (`list`/`check`/`claim`/`renew`/`release`/`close`; close and release require `--owner`, `--force` logged; HALT still allows release and close; topic/folder conflict exit 2; heartbeat stale detection, orphan listing, `--self-test`).
- `scripts/commitment_lint.py` — Zero-dep meeting action-item & commitment-table linter (owners, ISO due dates, overdue OPEN flags, duplicates).
- `scripts/outage_readiness_check.py` — Offline power, internet/Wi-Fi/DNS triage (`--probe-wifi`), and local-AI readiness checker.

## 4. Build (`SM-BUILD`) — Hardware, teardowns & repo tooling
- `skills/scan-to-8020-quote/SKILL.md` — Turn 3D scan or caliper envelopes into factory-ready 80/20 aluminum extrusion BOMs and RFQs.
- `skills/solo-operator-weekly-kit/SKILL.md` — 7-day one-person company operating loop enforcing single-offer focus, distribution, feedback, and weekly cuts.
- `skills/teardown/SKILL.md` — Structured teardown workflow for links, tools, and architectures.
- `skills/artifact-vs-worker-rubric/SKILL.md` — Decide whether a new tool ships as Local Script, Single-File HTML, Claude Artifact, or Cloudflare Worker.
- `scripts/choose_delivery_target.py` — Deterministic CLI chooser for delivery targets (`--self-test` verified).
- `scripts/local_ai_fit.py` — Hardware-tier local AI runtime selector covering desktop and offline phone tiers (`--self-test` verified).
- `scripts/bom_8020_quote.py` — Deterministic 80/20 extrusion cut-list, hardware count, and RFQ generator.
- `scripts/xiao_local_ingest.py` — LAN-only capture-to-Ollama ingest pipeline for ESP32-S3 Sense desk nodes (`--self-test` verified).
- `scripts/route_bookmark.py` — Bookmark-to-stall router and live skill overlap detector.
- `scripts/routine_gate.py` — Zero-inference `CHANGED (0)` / `NO_CHANGE (10)` routine gate.
- `scripts/sync_skills_index.py` — Deterministic generator for `skills/README.md` and `manifest.json` from live SKILL.md frontmatter.
- `scripts/comment_audit.py` — Tokenizer-backed Python/shell code-comment hygiene scanner flagging `TODO`/`FIXME` debt, commented-out code, and obvious narration (`--strict`, `--self-test` PASS).
- `scripts/solo_operator_scorecard.py` — Zero-dep weekly solo-operator scorecard validator enforcing single offer, distribution, feedback, and `next_week_cut` (`--self-test` PASS).

## 5. Guard (`SM-GUARD`) — Proof, audit, privacy & leak prevention
- `skills/prove-it/SKILL.md` — Verify finished work against live primary sources before calling anything done.
- `skills/pstack-gate/SKILL.md` — Pre-send adversarial self-gate and PR readiness & invariant gate (PASS/FAIL + max 2 refires) before replying or shipping.
- `skills/no-page-no-proof/SKILL.md` — Never cite a page or link as proof without actually reading it.
- `skills/job-check/SKILL.md` — Maintain pass/fail check sheets per recurring job.
- `skills/literal-log-write/SKILL.md` — Write literal, auditable log lines with live quotes instead of paraphrased summaries.
- `skills/self-exposure-audit/SKILL.md` — Permission-first self-OSINT and data-broker opt-out workflow with zero-PII trackers and explicit owner approval.
- `skills/whole-field-audit/SKILL.md` — Decompose a domain, spec, or corpus into atomic claims, check against primary evidence, and emit a contradiction and gap ledger.
- `skills/miss-to-skill/SKILL.md` — Turn any miss into a skill fix, a detector, or a test: isolate it, verify it is real, write the guard, spread it, then tell the owner in one line.
- `scripts/exposure_audit_lint.py` — Zero-dep self-exposure tracker linter blocking raw PII leaks, unapproved opt-out submissions, and stale re-checks (`--self-test` PASS).
- `scripts/enrichment_guard.py` — Pre-call zero-spend budget (`max_spend = 0.0`) and personal-PII privacy gate for enrichment APIs.
- `scripts/field_audit_matrix.py` — Zero-dep atomic claim-verification and contradiction matrix validator for whole-field audits (`--self-test` verified).
- `scripts/scrub-check.sh` — Generic leak scanner (`LEAKS: 0` required before publish).
- `scripts/test_kit.sh` — Single-command 5-gate repo verification runner (index sync, leak scan, Python `--help`/`--self-test`, frontmatter/manifest parity, `comment_audit.py --strict`).

## 6. Craft (`SM-CRAFT`) — Design & clear presentation
- `skills/picasso/SKILL.md` — Borrow iconic design motifs legally and transform them cleanly before shipping visuals.
- `skills/present-the-result/SKILL.md` — Lead with a scannable visual or tight verdict; fold supporting proof away.
- `skills/one-load-bearing-thing/SKILL.md` — Surface the single item that will break today instead of dumping a wall of text.
- `skills/explain/SKILL.md` — Explain how something works or why a choice was made in plain language.
- `skills/extract-taste/SKILL.md` — Measure a design language from screenshots by script: palette with coverage shares, light/dark split, role colors, and 3 to 6 numbered one-line style rules, corrected by eye.
- `skills/on-screen-walkthrough-bubbles/SKILL.md` — Show where to click with step bubbles attached to page elements via a self-contained browser userscript; prepare locally and wait for the user's yes from the target device before installing.
- `skills/one-bit-at-a-time/SKILL.md` — Send the owner one small piece of information, one step, or one decision in at most 3 short sentences, then wait.
- `skills/check-reply-length/SKILL.md` — Before sending a message to the owner, catch replies with more than 3 sentences, more than one topic, or lists and headings.
- `skills/walk-through-decisions/SKILL.md` — When several decisions, findings, or next steps are pending, present them one decision at a time.
- `skills/no-buried-asks-use-a-clickable-card/SKILL.md` — Put every request for the owner to act, decide, approve, or provide something in an easy-to-click card, never buried in prose.
- `skills/k7-one-tap-asks-through-one-funnel/SKILL.md` — Ask the owner with one-tap choices and a recommended default through one owning bot, and mark a decision waiting for his tap with 🔴 READY FOR YOUR TAP.
- `scripts/briefing_lint.py` — Zero-dep Craft briefing linter enforcing word budgets (`--max-words`) and flagging filler/meta openers (`--self-test` PASS).
- `scripts/result_layout_lint.py` — Zero-dep Craft presentation linter checking picture-first chat outputs (`--mode chat`: visual first, <=8 mermaid nodes, <=2 prose lines) and one-screen Page/Canvas invariants (`--mode page`: no TOC, <=4 table cols, <=3 Needs-you/Done rows; `--self-test` PASS 4/4).
- `scripts/render_result_card.py` — Zero-dep Craft picture-first chat card & one-screen Page/Canvas generator from JSON (auto-folds >8 mermaid nodes, >3 Needs-you/Done rows, and >4 table cols into `<details>`; cross-verified with `scripts/result_layout_lint.py`, `--self-test` PASS 4/4).

## 7. Counsel (`SM-COUNSEL`) — Decisions & transparency
- `skills/burn-down-funnel-public/SKILL.md` — Planning and prioritizing prompt: sorts projects into named areas, then 3 pillars and 1 focus, and gives every task exactly one owner.
- `scripts/check_skills.py` — Frontmatter lint and dangling file reference check for every skill.
- `scripts/build_zip.py` — Deterministic upload-ready ZIP builder, one ZIP per skill folder.
- `skills/check-then-ask/SKILL.md` — Check local sources first; ask only when a real decision or missing fact remains.
- `skills/open-decision-before-lock-in/SKILL.md` — Surface open decisions before locking in irreversible choices.
- `skills/show-your-work/SKILL.md` — Keep an auditable decision log for multi-step work.
- `skills/reframe-and-sharpen/SKILL.md` — Surface 2–3 concrete mental models when the owner struggles to phrase a goal (`/reframe`), then restate and sharpen (`/sharpen`) before executing.
- `scripts/decision_gate.py` — Zero-dep Counsel decision-brief linter enforcing 1 question, explicit default, reversibility tag, and zero filler (`--self-test` PASS).
- `scripts/decision_log_lint.py` — Zero-dep Counsel `show-your-work` decision-log table linter enforcing 6-column schema, pointer-length evidence, and valid statuses (`--self-test` PASS).
- `scripts/decision_log_append.py` — Zero-dep Counsel `show-your-work` 6-column Markdown decision-log row appender & summarizer pairing with `scripts/decision_log_lint.py` (`--self-test` PASS 4/4).
- `scripts/decision_queue.py` — Zero-dep Counsel daily decision queue & cap router ranking urgent/irreversible items first, enforcing daily caps (`--daily-cap 2`, `--hard-cap 5`), routing low-impact reversible defaults, and blocking surfaced asks without an explicit default (`--self-test` PASS 4/4).
