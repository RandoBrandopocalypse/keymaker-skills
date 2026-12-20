---
name: on-screen-walkthrough-bubbles
description: Use when the user wants a walkthrough where a bubble pops up on their screen and shows exactly where to tap or click (for example pinning repos, changing a setting, or finding a button on a website), or asks why a bot cannot draw a bubble on their screen. Build a browser userscript that highlights the target page elements step by step, test it on a local mock page, and wait for the user's own yes from the device where the walkthrough will run before installing anything.
---
# On-screen walkthrough bubbles

## What to say
- Do not flatly say a bubble on the user's screen is impossible. Say what is true: the bot itself runs on a separate computer, so it cannot draw straight onto the user's display, but a program running on the user's own computer can.
- For a website, the most reliable program is a browser script. A userscript (for example Tampermonkey) or a small browser extension can find the target button by its text or label and attach a step bubble to it. The bubble follows the element when the window moves, the page scrolls, or the zoom changes.
- This works the same way on Windows and Mac, because it runs inside the browser page.
- A desktop overlay (an always-on-top window) is possible on both Windows and Mac, but it points at screen coordinates, which shift with window position, zoom, and scrolling. Prefer the in-page bubble for web pages.
- A bookmarklet may be blocked by a site's Content-Security-Policy. Do not rely on it for sites with a strict policy.

## Consent gate
- If the user postpones a walkthrough until they are on a certain device (for example "later, on my laptop"), do not install, set up, or proceed on that device until the user says yes from that device. A yes sent from another device, such as a phone, does not count.
- Until then, prepare everything locally: build the script, test it on a mock page, write short install steps, and take screenshots.
- Never install anything on the user's devices, change their account settings, or click through the real page for them without that yes.
- In the next reply after the user sets that gate, remind them plainly that setup waits for their yes from that device.

## Build steps
1. Write down the exact steps and the target element for each step (button text, label, or role).
2. Pick a small tour library that highlights one element and shows a popover (for example Driver.js, MIT license).
3. Make the userscript self-contained: bundle the library and its CSS inside the script instead of using `@require` from a remote CDN. Strict site policies and offline use both favor one file. Keep the bundled library's license notice in the file.
4. Add the bundled CSS with constructable stylesheets (`new CSSStyleSheet()` + `adoptedStyleSheets`) and fall back to a `<style>` tag.
5. Add a small launcher button (for example bottom right) so the user starts the walkthrough when ready.
6. Find targets by visible text, with fallbacks (for example fall back to the open dialog if a button is not found). If a target is missing, show a plain message telling the user which page to open.
7. When a step asks the user to pick several items from a list, outline each matching row when its label can be found, and match names exactly so look-alike names are not marked. If rows cannot be found, list the names in the bubble.
8. Advance automatically when the user clicks the highlighted control, if that is reliable; otherwise let them click Next.
9. Clear any added highlights when the walkthrough ends.

## Test and report
- Test on a local mock page that imitates the real page, with the userscript injected alone, and confirm it works without the library loaded separately.
- Also test with a response header that copies the real site's Content-Security-Policy, if known.
- Save a screenshot of each step.
- Say plainly what is untested. A mock page is not the real signed-in site; the real page's markup, labels, and dialog structure may differ. Never claim it works on the real site unless it was tested there.
- Do not offer a static page or document as a substitute for a demo or walkthrough when the user asked for a walkthrough.

## Install steps for the user
- Keep them very few and simple, one action per step.
- For Tampermonkey on Chrome 138 or newer (and current Edge), tell the user to turn on **Allow User Scripts** in the extension's Details page, or turn on Developer mode.
- Give a one-line way to turn the script off later.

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
