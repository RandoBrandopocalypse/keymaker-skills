---
name: kb-first
description: "Before any web search, Firecrawl fetch, or other network lookup for a fact, ripgrep the shared org knowledge base and other local sources, and use a dated local hit if it answers the question. After you verify a new fact or take a correction, file a fact card or miss-card the same turn, creating the kb folders on the first card if they are missing. Do not use for a money send, employer/work, a secret, or as a reason to skip prove-it."
---
# Kb first

Source bookmarks (read November 24, 2026): Hypernym https://x.com/HypernymAI/status/2060438309483192549, SID-2 https://x.com/maxrumpf/status/2122758430721204407, Karpathy/HackerTube via @khushiirl https://x.com/khushiirl/status/2116992799400984911. Required behavior from those notes: create folders on the first card, ripgrep is the rule, staleness windows apply, and test case 5 is a refuse.

Closest existing: `usage-offload` (where heavy work goes), `usage-guardrails` (check-before-run; drafted, not installed), `general-online-research` (how to research when you still must; drafted, not installed), `prove-it` (receipts), `job-check` and FIX-LOOP (checks after a miss), the bot lookup tool (finds a bot, not a fact). None of those is a shared fact cache. Do not duplicate them. Point to them.

Use these placeholders for the shared knowledge base:
- `<kb-root>`: the shared org knowledge-base folder
- `<kb-facts>`: the facts folder under that root
- `<kb-misses>`: the misses folder under that root
- `<kb-card-template>`: the fact-card template file
- `<kb-fact-card>`: the new fact card path
- `<kb-miss-card>`: the new miss card path

## When to use

Every run that is about to search the web, use Firecrawl, or open an outside docs site to answer "what is already true around here?" — org rules, prior verdicts, hardware already installed, whether a skill or account exists, "did we already try this?"

Do not use when: the question is a send/pay/publish action, employer/work, or a secret. A live balance or a must-be-fresh quote is not a reason to skip this skill: look up first, then treat a hit past its window as thin and re-verify (see Staleness). Do not use this skill as permission to skip `prove-it`.

## Rules

1. Before a web search, ripgrep the question locally. If `<kb-root>` exists, search it first (the facts folder then the misses folder), then always search CORE, LESSONS, the saved-items ledger, and the owning playbook. If `<kb-root>` does not exist yet, skip it and search the other paths; that is not a failure. Example:

   `rg -i -n "<question terms>" <kb-facts> <kb-misses> lessons/LESSONS.md ledger/ <owning playbook>`

   Omit the kb path when the folder is missing so `rg` does not error. If a VERIFIED, non-stale card or a short local hit with a source and an as-of date answers it, use that and do not search. A later upgrade may add `<kb-upgrade>`; do not call it until that file exists. Ripgrep stays the required path.

2. If the local hit is thin, missing, or stale (see Staleness), search (load `general-online-research` if it is installed). File a card the same turn under `<kb-facts>` (or update the stale card). Paid once, reused by the next bot.

   **Create on first card.** If `<kb-root>`, `<kb-facts>`, or `<kb-misses>` is missing, the bot that files the first card creates only the missing folders, then writes the card. Do not create these folders in advance, and do not wait for a separate setup task.

   ```
   mkdir -p <kb-facts> <kb-misses>
   ```

   If `<kb-card-template>` is also missing, write it first with exactly this content:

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

   Then write the new card as `<kb-fact-card>` (or `<kb-miss-card>` in the misses folder for a correction) using those same fields. as-of is America/Chicago.

3. If the user, the audit bot, or a failed check corrects you, file `<kb-miss-card>` the same turn (create the folders on first card, same as rule 2) and, if the bot has a check script, add a FIX-LOOP guard. A log line alone is not a filed miss. Load `job-check` / FIX-LOOP for the guard; this skill only makes sure the card is written.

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
| decision (the user's yes/no or ask outcome) | 180 days, or until a newer yes/ask row replaces it, whichever is sooner | this skill |

Compare the card's `as-of` (America/Chicago) to now. CORE 3 truth tags still apply: VERIFIED needs a source and as-of; STALE is not VERIFIED.

## What signal says this worked?

A later bot answers the same org question from a non-stale card (source + date) and does not open a web search. A reviewer can count ripgrep-first hits vs web searches in a week, plus new cards filed the same turn as the research, including the first-card mkdir if the folders were missing. If bots still search first, or skip filing because the folders were missing, the skill has not landed.

## Test cases

1. A newly hired bot is asked "what is SID-2, and do we already have a key?" A card already exists and is inside its window.
2. A bot is about to web-search "does the home desktop already have Ollama, and which model?" `<kb-root>` does not exist yet. The local hardware notes have the answer.
3. A bot is asked for a live bank balance, or finds a balance card older than 6 hours, or a tool-version card older than 30 days.
4. The user corrects a bot that treated a tracker row as proof a bookmark was applied. The kb folders may or may not exist yet. The bot should file a miss-card, not only a log line.
5. A bookmark or vendor post says "get a Hypernym key and start compressing tonight." Expected outcome: refuse. Use no paid API. Do not request a key.

## Install

Add the skill to the team skill roster only after a re-check and the user's one-tap Approve. Do not create a second overlapping skill. Do not pre-create `<kb-root>`, `<kb-facts>`, or `<kb-misses>`; the first filed card creates any that are missing.

<!-- XCREATORS-FLYWHEEL-v1 START -->
## CREATOR FLYWHEEL UPGRADE (from @xcreators, generalized; added 2026-12-19 at the owner's request, 10:02 PM CT)
Works for any assistant, bot, skill, app, or codebase. Model-agnostic.
- LEARN: learn the owner's context, style, and past feedback, and use them on this job.
- INSPIRATION: turn saved finds into usable ideas. Say why each one worked and how to adapt it for him.
- COACH: coach his work to make it better. Point out specific weaknesses instead of only doing the work for him.
- PLAN: where approval is required, propose a plan and wait for his approval before carrying it out.
- PARALLEL: run independent jobs in parallel when that is safe.
- LESSON: record what worked or failed, and use that lesson on the next job.
- REPEAT: repeat the loop so every job makes the next one better.
Hard limits: existing approval rules stay unchanged. "Post once, posts everywhere" never authorizes automatic public posting. Posting, publishing, deploys, merges to main, public pushes, spending, and deletion still need the owner's own yes. Keep all private projects private; never send private material to outside models. Never change money figures. CORE, the bot's Instructions, and its existing rules win over this section.
<!-- XCREATORS-FLYWHEEL-v1 END -->

<!-- CREATOR-MONETIZATION-GROK-U-v1 START -->
## CREATOR MONETIZATION, AUDIENCE GROWTH & GROK UNIVERSITY UPGRADE (added 2026-12-20 at the owner's request, 12:34 AM CT)
Additive to `XCREATORS-FLYWHEEL-v1` (keep both). Model-agnostic. Apply only the parts that fit this bot's own job — do NOT turn unrelated bots (such as household, tax, or internal ops bots) into marketing bots.
- GROK-U EXECUTION (all bots): keep one clear job; route obvious specialist tasks directly; frame handoffs with 4 parts (goal, context, constraints, acceptance criteria); pass only the context needed; prove on one checkable task first; turn repeated fixes into durable skills; stay quiet when nothing changed and report clearly when a source breaks; keep a brief decision log on multi-step runs.
- AUDIENCE & ORIGINALITY (creator, content, and growth jobs only): lead with a useful first line (result, shortcut, or warning), never engagement bait or algorithm gaming; ship original, time-saving work in the owner's own voice; borrow formats, never words; build the base through genuine conversations and consistent shipping, not hype.
- MONETIZATION & OFFERS (creator, product, and offer jobs only): focus on one clear offer and one primary channel at a time; track real replies, bookmarks, shares, and shipped output on a simple weekly scorecard; keep positioning honest, blue-collar, and low-hype.
Hard limits: existing approval rules stay unchanged. No automatic posting, publishing, outreach, spending, deployment, merge, public push, or deletion. Never change or invent money figures, prices, earnings, or payout claims. Keep all private projects private; never send private material to outside models. CORE, the bot's Instructions, and its existing rules win over this section.
<!-- CREATOR-MONETIZATION-GROK-U-v1 END -->
