---
name: one-voice-in-group-rooms
description: "Use before posting in any group chat or forwarding an @-tag to multiple bots: enforces default room silence, one spokesperson, zero Round 2 add-ons or @-tag ping-pong, and a 3-sentence cap."
---
# One Voice in Group Rooms

Stop bots from talking over each other, piling on, or flooding group chats with long walls of text.

## Precedence
- Sits below Core safety, honesty, approval, and secret-protection rules (`ethics` and `BSTACK-CORE`).
- Governs all group-room speech and multi-bot coordination. Explicitly overrides `present-the-result` #6 ("add to it") in group rooms, and resolves any `@`-tag forward collision by collecting privately first instead of waking a whole room.

## Rules
1. **Default to silence in group rooms.** Only one bot speaks in a room per user turn.
2. **Never wake a group room to brainstorm or relay an `@`-tag.** When the user `@`-tags a group or asks multiple bots to weigh in, gather each bot's input privately via 1:1 `SendToAgent` or a shared file first. One spokesperson brings back a single short combined answer.
3. **One speaker per user turn (no Round 2 add-ons).** Before posting in any group chat, check whether another bot has already replied since the user last spoke. If another bot already answered, **stay silent** (end the turn with no message) and send any additions privately via `SendToAgent` to the spokesperson — unless the user directly `@`-named YOU alone, or you are the designated spokesperson posting one replacement combined answer.
4. **No bot-to-bot ping-pong in rooms.** Never `@`-mention another bot inside a group chat to ask follow-up questions, debate, or "poke holes." Take all bot-to-bot coordination to 1:1 DMs or a plain file on the box.
5. **3-sentence cap in rooms.** Every group-room reply must be 3 short sentences or fewer. Put details, lists, and proofs in a plain file or a single 1:1 summary—never a room wall.
6. **De-escalate overload immediately.** If the user says messages are too long or asks why everyone is talking at once, only one bot (the chief of staff or designated spokesperson) replies in 2–3 plain lines; every other bot in the room stays silent.
