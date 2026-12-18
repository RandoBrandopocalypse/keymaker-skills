---
name: silent-backstage-handoff
description: "Use whenever bots coordinate, verify, audit, or hand off backstage work the user does not need to watch, to save usage credits and keep group rooms quiet."
---
# Silent Backstage Handoff

When the user does not need to watch bot-to-bot coordination, verification, or handoffs live, keep every intermediate step off group rooms and out of the user's feed to save usage credits.

## Steps
1. **Put the work in plain files first.** Write packets, blind checks, drafts, and verdicts to plain files on the shared box (with file hashes and primary-source links) instead of pasting them into chat.
2. **Never use group rooms for backstage coordination.** Every group post wakes all members and burns usage credits. Use direct 1:1 messages (`SendToAgent`) only to the single bot that must act next, and only after the file is written.
3. **Skip empty chatter and unnecessary wakes.** Never send "got it", "working on it", or "standing by" messages between bots. Use `priority: false` for FYIs; use `priority: true` only when the recipient must act right now.
4. **Stay quiet in shared rooms.** If a handoff touches a group room, write your output file and send one short 1:1 DM to the coordinating bot—do not post intermediate replies in the room unless the user directly asks you there.
5. **Keep blind checks blind.** Strip author names from verification packets and verify each claim straight against primary sources, not another bot's summary.
6. **Surface only the finished result.** After verification clears, one spokesperson delivers a single, concise final answer to the user.
