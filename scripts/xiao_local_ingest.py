#!/usr/bin/env python3
"""Local-only desk-sensor ingestion starter for ESP32-S3 camera modules (e.g. XIAO ESP32-S3 Sense).
Pulls a JPEG snapshot from a LAN-only `/capture` endpoint (zero cloud APIs),
saves it with a local timestamp, and optionally posts base64 to a local Ollama server.
"""
import argparse
import base64
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def resolve_tz(name: str):
    # Windows CPython has no IANA tz database unless tzdata is installed.
    # UTC is available from the standard library on every supported OS.
    if name.upper() in {"UTC", "GMT", "ETC/UTC", "ETC/GMT"}:
        return timezone.utc
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise SystemExit(f"unknown timezone {name!r}: {exc}") from exc


def fetch_frame(url: str, timeout: int = 5) -> bytes:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return resp.read()


def query_local_ollama(image_bytes: bytes, model: str, prompt: str, endpoint: str) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "images": [base64.b64encode(image_bytes).decode("ascii")],
        "stream": False,
    }
    req = urllib.request.Request(
        f"{endpoint.rstrip('/')}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return body.get("response", "").strip()


def main() -> int:
    p = argparse.ArgumentParser(description="Local ESP32-S3 frame ingest -> local Ollama")
    p.add_argument("--camera-url", default="http://192.168.1.50/capture", help="LAN /capture URL")
    p.add_argument("--out-dir", default="./captures", help="Local save directory")
    p.add_argument("--ollama-url", default="http://127.0.0.1:11434", help="Local Ollama base URL")
    p.add_argument("--model", default="llava:7b", help="Local vision model name in Ollama")
    p.add_argument("--prompt", default="Describe what is in this image in one short sentence.")
    p.add_argument("--tz", default="UTC", help="IANA timezone for filenames (e.g. UTC)")
    p.add_argument("--skip-ollama", action="store_true", help="Save frame only; do not call Ollama")
    p.add_argument("--self-test", action="store_true", help="Run offline dry-run with a test byte payload")
    args = p.parse_args()

    stamp = datetime.now(resolve_tz(args.tz)).strftime("%Y%m%d-%H%M%S")

    if args.self_test:
        if args.out_dir == "./captures":
            with tempfile.TemporaryDirectory(prefix="xiao-selftest-") as tmpdir:
                out_path = os.path.join(tmpdir, f"selftest-{stamp}.bin")
                with open(out_path, "wb") as f:
                    f.write(b"ESP32-SELFTEST-OK")
                print(json.dumps({"status": "ok", "mode": "self-test", "saved": out_path, "ts": stamp}))
            return 0
        os.makedirs(args.out_dir, exist_ok=True)
        out_path = os.path.join(args.out_dir, f"selftest-{stamp}.bin")
        with open(out_path, "wb") as f:
            f.write(b"ESP32-SELFTEST-OK")
        print(json.dumps({"status": "ok", "mode": "self-test", "saved": out_path, "ts": stamp}))
        return 0

    os.makedirs(args.out_dir, exist_ok=True)

    try:
        frame = fetch_frame(args.camera_url)
    except (urllib.error.URLError, TimeoutError) as exc:
        print(json.dumps({"status": "unreachable", "camera_url": args.camera_url, "error": str(exc)}))
        return 2

    out_path = os.path.join(args.out_dir, f"frame-{stamp}.jpg")
    with open(out_path, "wb") as f:
        f.write(frame)

    result = {"status": "ok", "saved": out_path, "bytes": len(frame), "ts": stamp}
    if not args.skip_ollama:
        try:
            result["ollama_summary"] = query_local_ollama(frame, args.model, args.prompt, args.ollama_url)
        except (urllib.error.URLError, TimeoutError) as exc:
            result["ollama_error"] = str(exc)

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
