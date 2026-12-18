# playbooks/

Multi-step playbooks that route a job from intake to verified output. Every playbook passes `scripts/scrub-check.sh` (`LEAKS: 0`).

## Playbooks

- `bookmark-router.md` — Seven-stall taxonomy, `scripts/route_bookmark.py` overlap check, and Subtract-Before-Add workflow for turning bookmarks into skills.
