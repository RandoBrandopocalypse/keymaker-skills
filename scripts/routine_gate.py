#!/usr/bin/env python3
"""
Script-First Routine Gate (zero LLM inference on no-change).
Exit codes:
  0  = CHANGED (proceed with routine work)
  10 = NO_CHANGE (stay silent, end turn immediately)
  20 = HALTED (stop and report)
"""
import argparse, hashlib, json, pathlib, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True, help="State file path")
    ap.add_argument("--probe-cmd", help="Shell command whose stdout is hashed")
    ap.add_argument("--probe-file", help="File path whose content hash is checked")
    ap.add_argument("--halt-file", help="Optional HALT kill-switch file path")
    ap.add_argument("--commit", action="store_true", help="Persist new fingerprint")
    args = ap.parse_args()

    if args.halt_file and pathlib.Path(args.halt_file).exists():
        print(json.dumps({"wake": False, "status": "HALTED"}))
        sys.exit(20)

    if args.probe_file:
        pf = pathlib.Path(args.probe_file)
        fp = hashlib.sha256(pf.read_bytes()).hexdigest()[:16] if pf.exists() else "MISSING"
    elif args.probe_cmd:
        out = subprocess.check_output(args.probe_cmd, shell=True, text=True).strip()
        fp = hashlib.sha256(out.encode()).hexdigest()[:16]
    else:
        print(json.dumps({"wake": True, "status": "PREFLIGHT_OK"}))
        sys.exit(0)

    sp = pathlib.Path(args.state)
    prev = sp.read_text().strip() if sp.exists() else ""
    if prev == fp:
        print(json.dumps({"wake": False, "status": "NO_CHANGE", "fingerprint": fp}))
        sys.exit(10)

    if args.commit:
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(fp + "\n")

    print(json.dumps({"wake": True, "status": "CHANGED", "prev": prev or None, "fingerprint": fp}))
    sys.exit(0)

if __name__ == "__main__":
    main()
