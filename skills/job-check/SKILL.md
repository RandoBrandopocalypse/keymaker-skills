---
name: job-check
description: "Create and maintain a check sheet for each bot: every job it does, how to drive that job with a real input, and what result proves it worked. Use for 'make a job check for a bot', when a bot is added, or as a regular upkeep pass."
---

# Job check

A bot's work can only be trusted if someone can prove it works on demand. Each bot gets a check sheet.

## Create

For each job the bot does, write:
- **The job.** One line.
- **How to drive it.** A real, ordinary input that exercises the job.
- **The proof.** What the correct result looks like, and where to look to confirm it.
- **Known traps.** Mistakes this job has made before (from the rulebook).

Before handing the sheet over, run it once end to end on one job. If that run fails, fix the sheet before anyone uses it.

## Maintain

On a regular schedule (weekly is a good default):
1. Read each bot's current instructions and compare against its check sheet. Note any job that changed or disappeared.
2. Drive every job on the sheet once with a real input.
3. Report one of three outcomes:
   - **Clean.** Every job verified.
   - **Changed.** The sheet needed updates. List them.
   - **Blocked.** A job could not be checked. Name the blocker.

If a job fails, report it as a problem with the bot. Never edit the sheet to hide a failure.

Check sheets feed **blind-test**. Auditor uses them to pick finished work to grade after the fact.
