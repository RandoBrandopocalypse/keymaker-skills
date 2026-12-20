---
name: home-node-remote-server
description: "Turn an always-on home laptop or mini-PC into a safe private remote server behind a mesh VPN, with 5-minute local Wi-Fi/DNS triage verified via outage_readiness_check.py."
---

# Home Device as Remote Server

Use this skill when setting up, auditing, or troubleshooting an always-on home computer (laptop, mini-PC, or spare desktop) for remote access, local Wi-Fi reliability, or local-AI hosting.

## 1. Security First (Zero Public Ports)
- Never open router port forwards for SSH, RDP, or local AI endpoints.
- Connect through a private mesh VPN (such as Tailscale) and lock SSH/remote login to key-based authentication only.
- Never store or echo passwords, SSH private keys, recovery codes, or 2FA secrets in chat or logs.

## 2. Uptime & Power Hygiene
1. Disable OS sleep and lid-close suspend while on AC power.
2. Enable BIOS/UEFI auto-boot on AC power restore and connect the node to a tested battery backup / UPS.
3. Schedule automated encrypted backups of node state to a second drive or cloud target.

## 3. Verify with Script
Run `scripts/outage_readiness_check.py` (with optional `--probe-tcp <mesh-ip>:<port>` and `--probe-ollama <url>`) to track L0–L4 gaps in priority order and confirm reachability before relying on the node.

## 4. 5-Minute Home Wi-Fi & DNS Triage
When a home node or laptop has slow or dropping internet, isolate the exact layer before rebooting everything:
1. Run `scripts/outage_readiness_check.py --probe-wifi` (pass `--gateway <router-ip>` if auto-detection is unavailable).
2. Act on the verdict:
   - **`LOCAL_LAN_OR_WIFI_ISSUE`:** Test wired Ethernet vs Wi-Fi, move the node to 5 GHz (or wired), and switch off congested 2.4 GHz channels.
   - **`ISP_UPSTREAM_ISSUE`:** Local LAN is healthy; check modem/ONT lights or ISP outage before changing router settings.
   - **`DNS_RESOLUTION_ISSUE`:** Raw IP works; set router/device DNS to `1.1.1.1` or `9.9.9.9` and re-run `--probe-wifi`.
   - **`OK`:** Gateway, upstream IP, and DNS are healthy; inspect the target service or mesh VPN endpoint with `--probe-tcp`.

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
