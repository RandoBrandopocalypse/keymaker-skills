#!/usr/bin/env python3
"""Offline outage, home-node remote server, local Wi-Fi/DNS, and local-AI readiness checker (L0-L4).
Zero external dependencies. Never stores or prints passwords, recovery keys, or 2FA secrets:
records only boolean status and a generic physical/storage location note.
"""
import argparse
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request

DEFAULT_CHECKS = [
    {
        "id": "L0_disk_recovery_key",
        "tier": "L0",
        "priority": 1,
        "title": "Disk encryption recovery key saved offline on paper",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L0_2fa_offline_codes",
        "tier": "L0",
        "priority": 2,
        "title": "Critical 2FA moved off SMS with printed backup codes offline",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L1_backup_power_tested",
        "tier": "L1",
        "priority": 3,
        "title": "Backup battery / power station charged and tested on primary device",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L2_mesh_comms_preinstalled",
        "tier": "L2",
        "priority": 4,
        "title": "Offline mesh messaging app pre-installed on household phones",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L3_rescue_usb_staged",
        "tier": "L3",
        "priority": 5,
        "title": "Bootable Linux rescue USB + offline tools staged",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L4_wifi_off_drill_passed",
        "tier": "L4",
        "priority": 6,
        "title": "5-minute Wi-Fi-off local AI + offline reference drill passed",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L4_remote_node_policy_set",
        "tier": "L4",
        "priority": 7,
        "title": "Dedicated home server node scope & LAN-routing opt-in explicitly approved by owner",
        "done": False,
        "location_note": "unverified",
    },
    {
        "id": "L4_remote_node_uptime_ready",
        "tier": "L4",
        "priority": 8,
        "title": "Home server node wake/sleep policy, UPS, and one-toggle kill switch verified",
        "done": False,
        "location_note": "unverified",
    },
]


def probe_ollama(endpoint: str, timeout: int = 3) -> dict:
    url = f"{endpoint.rstrip('/')}/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            models = [m.get("name", "unknown") for m in data.get("models", [])]
            return {"reachable": True, "endpoint": endpoint, "models": models}
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return {"reachable": False, "endpoint": endpoint, "error": str(exc)}


def probe_tcp(target: str, timeout: int = 2) -> dict:
    if ":" not in target:
        return {"target": target, "reachable": False, "error": "expected HOST:PORT"}
    host, port_s = target.rsplit(":", 1)
    try:
        port = int(port_s)
    except ValueError:
        return {"target": target, "reachable": False, "error": "invalid port"}
    t0 = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            latency_ms = round((time.monotonic() - t0) * 1000.0, 1)
            return {"target": target, "reachable": True, "latency_ms": latency_ms}
    except OSError as exc:
        return {"target": target, "reachable": False, "error": str(exc)}


def detect_default_gateway() -> str | None:
    route_path = "/proc/net/route"
    if not os.path.exists(route_path):
        return None
    try:
        with open(route_path, "r", encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                parts = line.strip().split()
                if len(parts) >= 3 and parts[1] == "00000000":
                    raw = bytes.fromhex(parts[2])
                    return ".".join(str(b) for b in reversed(raw))
    except (OSError, ValueError):
        return None
    return None


def classify_wifi_diag(gateway_ok: bool | None, upstream_ok: bool, dns_ok: bool) -> tuple[str, str]:
    if gateway_ok is False and not upstream_ok:
        return (
            "LOCAL_LAN_OR_WIFI_ISSUE",
            "Local gateway unreachable: check Wi-Fi signal/5GHz band, router power, or test wired Ethernet.",
        )
    if not upstream_ok:
        return (
            "ISP_UPSTREAM_ISSUE",
            "Local network up but public IP unreachable: restart modem/ONT or check ISP outage.",
        )
    if not dns_ok:
        return (
            "DNS_RESOLUTION_ISSUE",
            "IP connectivity works but DNS failed: switch router/device DNS to 1.1.1.1 or 9.9.9.9.",
        )
    return (
        "OK",
        "Gateway, upstream IP, and DNS all responded cleanly.",
    )


def probe_wifi_diag(
    gateway: str | None = None,
    upstream_target: str = "1.1.1.1:53",
    dns_domain: str = "example.com",
    timeout: int = 2,
) -> dict:
    gw = gateway or detect_default_gateway()
    gw_probe = None
    gw_ok: bool | None = None
    if gw:
        for port in (53, 80, 443):
            res = probe_tcp(f"{gw}:{port}", timeout=timeout)
            gw_probe = res
            if res.get("reachable"):
                gw_ok = True
                break
        if gw_ok is None:
            gw_ok = False

    upstream_probe = probe_tcp(upstream_target, timeout=timeout)
    t0 = time.monotonic()
    try:
        socket.getaddrinfo(dns_domain, 443)
        dns_probe = {
            "domain": dns_domain,
            "resolved": True,
            "latency_ms": round((time.monotonic() - t0) * 1000.0, 1),
        }
    except OSError as exc:
        dns_probe = {"domain": dns_domain, "resolved": False, "error": str(exc)}

    verdict, next_step = classify_wifi_diag(
        gw_ok,
        bool(upstream_probe.get("reachable")),
        bool(dns_probe.get("resolved")),
    )
    return {
        "verdict": verdict,
        "next_step": next_step,
        "gateway": gw or "unavailable",
        "gateway_probe": gw_probe,
        "upstream_probe": upstream_probe,
        "dns_probe": dns_probe,
    }


def evaluate(
    checks: list,
    ollama_status: dict | None = None,
    tcp_probes: list | None = None,
    wifi_diag: dict | None = None,
) -> dict:
    ordered = sorted(checks, key=lambda c: (c.get("priority", 99), c.get("id", "")))
    open_gaps = [c for c in ordered if not c.get("done", False)]
    done_items = [c for c in ordered if c.get("done", False)]
    next_action = open_gaps[0] if open_gaps else None
    return {
        "total": len(ordered),
        "done": len(done_items),
        "open": len(open_gaps),
        "next_critical_gap": next_action,
        "open_gaps": open_gaps,
        "ollama": ollama_status,
        "tcp_probes": tcp_probes or [],
        "wifi_diag": wifi_diag,
    }


def render_markdown(report: dict) -> str:
    lines = [
        f"# Offline & Home-Node Readiness Report ({report['done']}/{report['total']} complete)",
    ]
    if report["next_critical_gap"]:
        g = report["next_critical_gap"]
        lines.append(f"- **Next critical gap ({g['tier']}):** {g['title']} (location: {g['location_note']})")
    else:
        lines.append("- **Status:** All tracked L0-L4 offline and home-node readiness checks passed.")
    if report["open_gaps"]:
        lines.append("")
        lines.append("## Open Gaps (Priority Order)")
        for g in report["open_gaps"]:
            lines.append(f"- [{g['tier']}] `{g['id']}` — {g['title']} ({g['location_note']})")
    if report.get("ollama") is not None:
        o = report["ollama"]
        if o.get("reachable"):
            lines.append(f"\n- **Local Ollama:** reachable ({len(o.get('models', []))} models)")
        else:
            lines.append(f"\n- **Local Ollama:** unreachable ({o.get('error', 'offline')})")
    if report.get("tcp_probes"):
        lines.append("\n## Home-Node Endpoint Probes")
        for p in report["tcp_probes"]:
            state = "reachable" if p.get("reachable") else f"unreachable ({p.get('error', 'offline')})"
            lines.append(f"- `{p['target']}`: {state}")
    if report.get("wifi_diag") is not None:
        w = report["wifi_diag"]
        lines.append("\n## Local Wi-Fi & DNS Diagnostic")
        lines.append(f"- **Verdict:** `{w['verdict']}` — {w['next_step']}")
        lines.append(f"- **Gateway:** `{w['gateway']}`")
        up = w["upstream_probe"]
        up_state = f"reachable ({up.get('latency_ms')} ms)" if up.get("reachable") else f"unreachable ({up.get('error', 'offline')})"
        lines.append(f"- **Upstream ({up['target']}):** {up_state}")
        dp = w["dns_probe"]
        dp_state = f"resolved ({dp.get('latency_ms')} ms)" if dp.get("resolved") else f"failed ({dp.get('error', 'error')})"
        lines.append(f"- **DNS ({dp['domain']}):** {dp_state}")
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(description="Offline outage, home-node, Wi-Fi/DNS, and local-AI readiness checker (L0-L4)")
    p.add_argument("--state", help="Path to JSON checklist file")
    p.add_argument("--init", action="store_true", help="Write starter checklist JSON to --state")
    p.add_argument("--probe-ollama", metavar="URL", help="Optional local Ollama URL (e.g. http://127.0.0.1:11434)")
    p.add_argument(
        "--probe-tcp",
        action="append",
        default=[],
        metavar="HOST:PORT",
        help="Optional TCP health check for a local/remote home-node service (repeatable)",
    )
    p.add_argument("--probe-wifi", action="store_true", help="Run 5-minute local gateway, upstream IP, and DNS diagnostic")
    p.add_argument("--gateway", metavar="IP", help="Optional router/gateway IP override for --probe-wifi")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p.add_argument("--strict", action="store_true", help="Exit 1 if any gap remains open")
    p.add_argument("--self-test", action="store_true", help="Run offline self-test")
    args = p.parse_args()

    if args.self_test:
        sample = [dict(c) for c in DEFAULT_CHECKS]
        sample[0]["done"] = True
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        port = srv.getsockname()[1]
        try:
            probe_ok = probe_tcp(f"127.0.0.1:{port}", timeout=1)
        finally:
            srv.close()
        assert classify_wifi_diag(False, False, False)[0] == "LOCAL_LAN_OR_WIFI_ISSUE"
        assert classify_wifi_diag(True, False, False)[0] == "ISP_UPSTREAM_ISSUE"
        assert classify_wifi_diag(True, True, False)[0] == "DNS_RESOLUTION_ISSUE"
        assert classify_wifi_diag(True, True, True)[0] == "OK"
        rep = evaluate(sample, tcp_probes=[probe_ok])
        assert rep["total"] == 8 and rep["done"] == 1 and rep["open"] == 7
        assert rep["next_critical_gap"]["id"] == "L0_2fa_offline_codes"
        assert probe_ok["reachable"] is True
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "self-test",
                    "next_gap": rep["next_critical_gap"]["id"],
                    "tcp_probe": "pass",
                    "wifi_diag_matrix": "4/4",
                }
            )
        )
        return 0

    if args.init:
        if not args.state:
            print("error: --init requires --state <path>", file=sys.stderr)
            return 2
        os.makedirs(os.path.dirname(os.path.abspath(args.state)), exist_ok=True)
        with open(args.state, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CHECKS, f, indent=2)
        print(json.dumps({"status": "initialized", "state": args.state, "checks": len(DEFAULT_CHECKS)}))
        return 0

    if args.state:
        with open(args.state, "r", encoding="utf-8") as f:
            checks = json.load(f)
    else:
        checks = DEFAULT_CHECKS

    ollama_status = probe_ollama(args.probe_ollama) if args.probe_ollama else None
    tcp_probes = [probe_tcp(t) for t in args.probe_tcp] if args.probe_tcp else None
    wifi_diag = probe_wifi_diag(gateway=args.gateway) if args.probe_wifi else None
    report = evaluate(checks, ollama_status, tcp_probes, wifi_diag)
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(render_markdown(report))
    return 1 if (args.strict and report["open"] > 0) else 0


if __name__ == "__main__":
    sys.exit(main())
