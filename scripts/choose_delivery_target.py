#!/usr/bin/env python3
"""Pick the smallest durable delivery target for a personal tool or app:
LOCAL_SCRIPT, SINGLE_FILE_HTML, CLAUDE_ARTIFACT, or CLOUDFLARE_WORKER.
Zero external dependencies."""

import argparse
import json
import sys


def choose_target(
    multi_device: bool,
    needs_auth: bool,
    needs_backend_state: bool,
    headless_or_cron: bool,
    one_off_prototype: bool,
) -> dict:
    if headless_or_cron and not multi_device:
        target = "LOCAL_SCRIPT"
        reason = "Runs headless or on a schedule with zero UI hosting overhead."
    elif multi_device or needs_auth or needs_backend_state:
        target = "CLOUDFLARE_WORKER"
        reason = "Stable public URL across phone and desktop with auth or persisted state."
    elif one_off_prototype:
        target = "CLAUDE_ARTIFACT"
        reason = "Fast interactive prototype before committing to a deployed host."
    else:
        target = "SINGLE_FILE_HTML"
        reason = "Zero-hosting offline-capable UI that opens directly in any local browser."

    return {
        "target": target,
        "reason": reason,
        "inputs": {
            "multi_device": multi_device,
            "needs_auth": needs_auth,
            "needs_backend_state": needs_backend_state,
            "headless_or_cron": headless_or_cron,
            "one_off_prototype": one_off_prototype,
        },
    }


def self_test() -> int:
    a = choose_target(True, True, True, False, False)
    b = choose_target(False, False, False, True, False)
    c = choose_target(False, False, False, False, True)
    d = choose_target(False, False, False, False, False)
    assert a["target"] == "CLOUDFLARE_WORKER", a
    assert b["target"] == "LOCAL_SCRIPT", b
    assert c["target"] == "CLAUDE_ARTIFACT", c
    assert d["target"] == "SINGLE_FILE_HTML", d
    print("SELF_TEST_PASS")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Choose the right delivery target: Artifact vs Worker vs Local Script vs HTML.")
    p.add_argument("--multi-device", action="store_true", help="Must open on phone and desktop")
    p.add_argument("--needs-auth", action="store_true", help="Requires login or private access control")
    p.add_argument("--needs-state", action="store_true", help="Persists shared state across sessions/devices")
    p.add_argument("--headless", action="store_true", help="Runs from CLI or cron with no UI")
    p.add_argument("--prototype", action="store_true", help="Throwaway or rapid visual spike")
    p.add_argument("--self-test", action="store_true", help="Run built-in assertions")
    args = p.parse_args()

    if args.self_test:
        return self_test()

    res = choose_target(
        multi_device=args.multi_device,
        needs_auth=args.needs_auth,
        needs_backend_state=args.needs_state,
        headless_or_cron=args.headless,
        one_off_prototype=args.prototype,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
