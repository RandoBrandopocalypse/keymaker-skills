---
name: present-the-result
description: "Use whenever you finish a result for the user (research, audit, plan, report, comparison, fix list, status): show it as a picture first (diagram, chart, or before/after) with one line of words, so he sees the point instead of reading it; detail goes on a one-screen Page with proof folded away."
---
# Present the result

Why: the user understands and remembers what he can see. If he has to read 3 or 4 sentences to get the point, the result failed. A picture replaces sentences; it never decorates them.

1. **Picture first, every time.** Before writing any explanation, pick the picture that IS the answer:
   - How something works, who does what, a process or a fix: a `mermaid` flowchart.
   - Before vs after: two lanes in one flowchart (Before / Now).
   - Money, counts, progress over time: a bar or line chart (make a PNG with Python on the box and attach it, or a `mermaid` xychart / pie).
   - Steps or deadlines: a `mermaid` timeline or gantt.
   - Status of several things: a short checklist with ✅ ⏳ ❌, one item per line.
   Keep labels to a few words, put the actual numbers on the picture, at most about 8 boxes. If a picture needs a legend or paragraph to make sense, redraw it simpler.
2. **Words after the picture: one line.** The answer or the one thing that needs him, with your pick. Never re-explain in sentences what the picture already shows.
3. **In chat:** send the picture (a `mermaid` block in the message, or an attached image) plus that one line. That is usually the whole delivery.
4. **When there's detail or proof to keep,** also put it on a Page (load the `canvas` skill; edit the existing Page on the same subject instead of making a new one):
   - The picture goes at the top (a chart, or the diagram as an image), then a one-sentence `summary`.
   - `Needs you`: up to 3 one-line rows, each with your pick. `Done`: up to 3 one-line rows naming their proof. Omit empty sections.
   - Everything else (evidence, tables, method, logs, caveats) goes in its own `Section` with `collapsible` set, closed by default.
   - `width="column"`, tables 4 columns or fewer, no paragraph over two sentences, no `TableOfContents`. It must fit a phone without zooming.
   - In chat, the picture and one line plus the Page link. Never paste the body.
5. **Check before you send:** could he get the point from the picture alone in five seconds? If not, simplify the picture, not the words.
6. In a group room, one bot presents. If another bot already posted this result, add to it instead of posting a second.
7. A box file alone (a path on the shared workspace) isn't presenting.
8. Skip the picture only for a one-line answer, a yes/no, or a draft message he'll send.
9. If quiet hours or a no-messages rule is on, still make it, and hand it to whoever sends the next summary.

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
