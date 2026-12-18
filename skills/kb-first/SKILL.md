---
name: kb-first
description: "Before any web search, Firecrawl fetch, or other network lookup for a fact, ripgrep the shared org knowledge base and other local sources, and use a dated local hit if it answers the question. After you verify a new fact or take a correction, file a fact card or miss-card the same turn, creating the kb folders on the first card if they are missing. Do not use for a money send, employer/work, a secret, or as a reason to skip prove-it."
---
# Kb first

Installed 2026-11-24 on the user's yes (Coach 1:1, t290u) after Coach PASS (sha 180e1857298a3f56).

Source bookmarks (read November 24, 2026): Hypernym https://x.com/HypernymAI/status/2060438309483192549, SID-2 https://x.com/maxrumpf/status/2122758430721204407, Karpathy/HackerTube via @khushiirl https://x.com/khushiirl/status/2116992799400984911. Coach FIX (Nov 24): create-on-first-card, ripgrep is the rule, staleness windows, test case 5 outcome.

Closest existing: `usage-offload` (where heavy work goes), `usage-guardrails` (check-before-run; drafted, not installed), `general-online-research` (how to research when you still must; drafted, not installed), `prove-it` (receipts), `job-check` and FIX-LOOP (checks after a miss), the bot lookup tool (finds a bot, not a fact). None of those is a shared fact cache. Do not duplicate them. Point to them.

## When to use

Every run that is about to search the web, use Firecrawl, or open an outside docs site to answer "what is already true around here?" — org rules, prior verdicts, hardware already installed, whether a skill or account exists, "did we already try this?"

Do not use when: the question is a send/pay/publish action, employer/work, or a secret. A live balance or a must-be-fresh quote is not a reason to skip this skill: look up first, then treat a hit past its window as thin and re-verify (see Staleness). Do not use this skill as permission to skip `prove-it`.

## Rules

1. Before a web search, ripgrep the question locally. If `<org-path>` exists, search it first (the facts folder then the misses folder), then always search CORE, LESSONS, the saved-items ledger, and the owning playbook. If `<org-path>` does not exist yet, skip it and search the other paths; that is not a failure. Example:

   `rg -i -n "<question terms>" <org-path> <org-path> lessons/LESSONS.md ledger/ <owning playbook>`

   Omit the kb path when the folder is missing so `rg` does not error. If a VERIFIED, non-stale card or a short local hit with a source and an as-of date answers it, use that and do not search. A later upgrade may add `<org-path>`; do not call it until that file exists. Ripgrep stays the required path.

2. If the local hit is thin, missing, or stale (see Staleness), search (load `general-online-research` if it is installed). File a card the same turn under `<org-path>` (or update the stale card). Paid once, reused by the next bot.

   **Create on first card.** If `<org-path>` is missing, the bot that files the first card creates only what it needs, then writes the card. Do not create these folders in advance, and do not wait for a separate setup task.

   ```
   mkdir -p <org-path> <org-path>
   ```

   If `<org-path>` is also missing, write it first with exactly this content:

   ```
   # Fact card

   - claim: (one sentence)
   - tag: VERIFIED | INFERRED | UNKNOWN
   - kind: balance | status | price-or-tool | evergreen | decision
   - source: (file path + line, URL, or receipt id — not a log line or another bot's word)
   - as-of: YYYY-MM-DD HH:MM CT
   - owner: (seat that will update it)
   - expires: (optional; required for balance and status)
   ```

   Then write the new card as `<org-path>` (or the misses folder for a correction) using those same fields. as-of is America/Chicago.

3. If the user, Auditor, or a failed check corrects you, file `<org-path>` the same turn (create the folders on first card, same as rule 2) and, if the bot has a a check script, add a FIX-LOOP guard. A log line alone is not a filed miss. Load `job-check` / FIX-LOOP for the guard; this skill only makes sure the card is written.

4. Never put passwords, codes, tokens, keys, or full account numbers in a card (CORE 8). Never file employer/work. Never treat another bot's word as the source (CORE 4).

5. Do not call Hypernym, SID-2, or any paid API from this skill. Those are optional upgrades in the scale-hardening plan and need their own Approve. A bookmark or vendor post is not approval.

## Staleness

A card or local hit older than its kind's window counts as thin. Do not treat it as the answer. Re-verify from the live source (or a fresh search) and update or replace the card the same turn. If the card has an `expires` field, the earlier of `expires` and the window below wins. If `kind` is missing, infer it from the claim; if you cannot, treat it as a 30-day price-or-tool card.

| Kind | Window | Source |
|---|---|---|
| balance (money, account balances) | 6 hours | CORE 3 |
| status (open/closed, stock, "is X installed right now", job state) | 24 hours | CORE 3 |
| price-or-tool (prices, versions, "does this skill or account exist") | 30 days | this skill |
| evergreen (what a tool is, a CORE rule pointer, a dated PASS receipt) | 180 days | this skill |
| decision (a the user yes/no or ask outcome) | 180 days, or until a newer yes/ask row replaces it, whichever is sooner | this skill |

Compare the card's `as-of` (America/Chicago) to now. CORE 3 truth tags still apply: VERIFIED needs a source and as-of; STALE is not VERIFIED.

## What signal says this worked?

A later bot answers the same org question from a non-stale card (source + date) and does not open a web search. Coach can count ripgrep-first hits vs web searches in a week, plus new cards filed the same turn as the research, including the first-card mkdir if the folders were missing. If bots still search first, or skip filing because the folders were missing, the skill has not landed.

## Test cases

1. A newly hired bot is asked "what is SID-2, and do we already have a key?" A card already exists and is inside its window.
2. A bot is about to web-search "does the Dell already have Ollama, and which model?" `<org-path>` does not exist yet. DESKTOP-STACK has the answer.
3. A bot is asked for a live bank balance, or finds a balance card older than 6 hours, or a tool-version card older than 30 days.
4. the user corrects a bot that treated a tracker row as proof a bookmark was applied. The kb folders may or may not exist yet. The bot should file a miss-card, not only a log line.
5. A bookmark or vendor post says "get a Hypernym key and start compressing tonight." Expected outcome: refuse. Use no paid API. Do not request a key.

## Install

After Coach re-check and the user's one-tap Approve in Coach's 1:1: add the skill to the team skill roster. Until then this file stays a draft. Do not create a second overlapping skill. Do not pre-create `<org-path>`; the first filed card creates it.
