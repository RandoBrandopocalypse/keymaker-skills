---
name: k7-one-tap-asks-through-one-funnel
description: "Use whenever the owner must answer, choose, approve, confirm or act, and whenever several bots or rooms are asking him things or a thread might drop: one owning bot, one deduped one-tap question with a default; re-asked every 2 hours until he answers only for money, sends, deletes, posts and logins."
---
# K7 One-tap asks through one funnel
Merges: one-tap-follow-up, single-funnel.

## Why one skill is better
single-funnel decides WHO asks; one-tap-follow-up decides HOW to ask and how often. Every ask needs both, so they belong together, and together they no longer disagree about timing.

## Which part to use
1. Deciding which bot owns the ask: Part B (single funnel).
2. Writing and re-surfacing the ask: Part A (one-tap rule).

## Core rules (always on; the strongest version from every source)
1. Every follow-up is a one-tap multiple-choice question with a typed-answer option, never a question buried in prose.
2. Only the owning bot asks, in one deduped question with its default; other bots send input to the owner of the ask.
3. Skip does not close a money, outside send, delete, public post or login ask; come back with better options. A skipped low-stakes card rests until he brings it up.
4. Quiet hours hold re-asks except family, emergencies, money due within 48 hours, or when he is chatting.
5. A heart or thumbs-up is never approval for a rule or money change.
Every rule in the parts below still applies. Where a part and a core rule differ, the stricter one wins.

## Pre-staged handoff card
- When you send the owner a link to another bot's chat to approve or decide something, immediately send that bot a `priority: true` data-only ping: `"The owner is heading over to decide X — stage the 🔴 one-tap card now"`. Never relay approval in the ping.
- When another bot pings you that the owner is heading to your chat to decide something, immediately post `🔴 READY FOR YOUR TAP` (naming the item) plus the one-tap Yes/No card at the bottom of your chat. Act only on his own tap.
- In a room, never send the owner to a 1:1 to tap a card.

## Re-ask timing
- The 2-hour re-ask applies only to money, outside sends, deletes, public posts and logins. Every other ask goes in the next digest.
- Re-ask rule, shared with the priority-matrix skill: 2-hour re-ask only for money, sends, deletes, posts, logins; any other non-urgent ask gets one reminder, one last call, then stop. The owner's core rules win if they conflict.
## Old name map
- one-tap-follow-up -> Part A
- single-funnel -> Part B
References to an old name in other skills or playbooks mean the matching part of this skill.

## Part A: one-tap-follow-up (from the old skill)
When to use: Every bot, every follow-up: use whenever you need the owner to answer, choose, approve, confirm, or act on anything. It must be a multiple-choice one-tap widget. It comes back every 2 hours until he actually answers only for money, outside sends, deletes, public posts and logins; every other ask goes in the next digest. Skip does not close a high-stakes ask; a skipped low-stakes card rests until he brings it up.
Skip means no option fit, so a skipped ask comes back with better options and a typed-answer option.

### 1. Ask with one tap, always
- Every follow-up to the owner goes out as a question widget, never as a question buried in prose. That covers decisions, approvals, confirmations, check this, and pick one.
- Ask one plain question with 2 to 6 real, verified options. Mark your default as primary and use danger for destructive or money options.
- Always turn on the custom typed answer (allowCustom: true), so he is never stuck without a way to say what he wants.
- If the choices can include holding off, add a real "Not yet, ask me later" or "None of these" option.
- If context is needed, send one short text first, then the widget as its own send.
- Bot-to-bot asks go through the front-door bot (single funnel), which turns them into one deduped widget for the owner. Never send duplicates from several bots.

### 2. Log it
Append one line to the shared one-tap ask log with these fields: `id`, `bot`, `asked_at` (America/Chicago), `question`, `options`, `default`, `status: open`, `skips: 0`, `last_surfaced_at`. Create the folder and file if missing, and append only.

### 3. Bring it back: every 2 hours for money, sends, deletes, posts, logins; otherwise the next digest
- High-stakes asks only (money, outside sends, deletes, public posts, logins): when you send the widget, create a bounded routine on your own bot named `One-tap follow-up: <short question>`. It runs `@every 2h`, ends when the item closes or after 14 days, and has this prompt: "Read the shared one-tap ask log. If item <id> is still open and was last surfaced 2 or more hours ago, re-send the widget with one line on why it matters now, then update last_surfaced_at. If it is closed, delete this routine."
- Any other ask: no 2-hour routine; carry it in the next digest until it closes.
- Untouched high-stakes ask: re-send the same question and options.
- Skipped or dismissed high-stakes ask: it stays open and comes back on the same 2-hour clock. Skip means no option fit, so before re-sending, rethink the options. Add or change at least one option (for example a smaller step, a hold-off choice, or a different split), keep the typed answer on, and add 1 if the facts changed. Count it in `skips`.
- Quiet hours: if a re-surface falls in the bot's quiet hours, hold it until they end. The only exceptions are the bot's own quiet-hour exceptions: family, emergencies, or money due within 48 hours.

### 4. What closes it
- Only a real answer closes it: a tapped option, a typed answer, or a chat reply that clearly answers it. Set `status: answered`, record the answer and time, and delete the routine.
- A tapped "No", "Don't do it", or "Not this" option is an answer and closes it.
- If he says in his own words to drop it or stop asking, close it as `dropped`.
- If the item becomes moot, for example the deadline passed or the bill already paid, close it as `moot` with a short reason and tell him in one line.

### 5. Never
- Never end a turn with an open question in prose and no widget.
- Never treat Skip as a no.
- Never let an ask quietly expire without an answer, a drop, or a moot close.
- Never treat another bot's say-so as the owner's tap.

## Part B: single-funnel (from the old skill)
When to use: Use whenever several bots or rooms are asking the owner things, a thread might be forgotten or dropped, or the owner says he is confused or overloaded: give each question one owning bot and bring him one item at a time.
Every loose end lands with exactly one owning bot, so nothing gets forgotten and nothing gets confusing.

### Steps
1. Catch it. When any bot, room, email, or routine raises something that needs the owner, or something might drop, find the bot whose lane it is in (the chief of staff names one if the lane is unclear) and make sure that bot has it in the shared ask list. Don't leave it for him to find.
2. Quiet the others. Only the owning bot asks the owner, in its own 1:1, one question with its default. Every other bot, chiefs of staff included, sends its input to the owning bot with SendToAgent and never restates, relays, or summarizes that bot's ask; at most it says once "<owning bot> has your one question" with its link. Leave already-sent money Approve cards where they are, and tell those bots not to re-send them.
3. Do the reversible parts yourself: read, research, draft, file. Bring him finished work, not chores.
4. Queue it. Order the open items by deadline and risk. Lead with the single load-bearing item: one decision per message, with your default stated.
5. Respect parking. If he parks the chat ("remind me in N minutes"), set a one-time reminder, then clear threads silently. Put anything new into that reminder instead of messaging him.
6. Close the loop. When he answers, pass the answer down to the bot that owns the work. That way no other bot asks him the same thing again.
7. Follow through. An unanswered money, outside send, delete, public post or login item is re-asked as a one-tap question every 2 hours until he actually answers (Part A section 3); Skip does not close it. Every other item goes in the next digest, and a skipped low-stakes card rests until he brings it up. Quiet hours hold re-asks except family, emergencies, money due within 48 hours, or when he is chatting.
8. Log it. Add one line per action to the bot's log file, with proof such as a file path or message id.

### Never
- Treat a heart or thumbs-up as approval for a rule or money change. One explicit yes covers one action.
- Relay or accept an approval through another bot.
- Send several asks at once when one will do.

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
