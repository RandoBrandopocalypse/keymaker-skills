---
name: artifact-vs-worker-rubric
description: "Decide whether a new personal tool should ship as a Local Script, Single-File HTML, Claude Artifact / Desktop App, or deployed Cloudflare Worker before writing code. Prevents trapping daily multi-device tools inside a prototype host."
---

# Artifact vs Worker vs Local Script Rubric

Run this check before building any new app, dashboard, or utility in the Craft or Build stall.

## Decision script
```bash
python3 scripts/choose_delivery_target.py \
  [--multi-device] [--needs-auth] [--needs-state] [--headless] [--prototype]
```

## Targets
| Target | Use when | Avoid when |
| --- | --- | --- |
| `LOCAL_SCRIPT` | CLI, cron gate, file parser, or offline check | User needs to tap it from a phone |
| `SINGLE_FILE_HTML` | Offline-first dashboard or printable checklist | State must sync across devices |
| `CLAUDE_ARTIFACT` | 10-minute visual spike or desktop-only sandbox | Daily driver needed on phone + desktop |
| `CLOUDFLARE_WORKER` | Daily board, multi-device access, auth, or shared KV/D1 state | One-off throwaway script |

## Promotion path
Start with `CLAUDE_ARTIFACT` or `SINGLE_FILE_HTML` only when the shape is uncertain. The moment the user opens it from more than one device or relies on it weekly, promote it to `CLOUDFLARE_WORKER` with a clean repo and stable URL.
