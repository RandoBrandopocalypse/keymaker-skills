# Home Device as Remote Server Runbook

Turn one dedicated home machine into an always-reachable local execution and LAN bridge node for your assistants—without opening your whole home network blindly.

## 1. Pick ONE dedicated device
- Prefer an always-on desktop, mini PC, or retired laptop on wired Ethernet and a UPS.
- Avoid using your primary daily-driver laptop if it sleeps, travels, or holds unrelated sensitive sessions.

## 2. Explicit owner opt-in (risk boundary)
Enabling **local execution** and **LAN traffic routing** on a home device means authorized assistants can:
- update local files on that machine from anywhere, and
- reach local-network devices and web UIs (routers, printers, NAS, home automation) from that machine.

**Rule:** Never flip these toggles silently or on more than one machine until the first node is proven. Keep a single-toggle rollback plan (turn off local execution / disconnect node).

## 3. Pre-flight checklist (tracked in `scripts/outage_readiness_check.py`)
1. `L4_remote_node_policy_set` — Owner explicitly approved which machine is the node and which folders/LAN services are in scope.
2. `L4_remote_node_uptime_ready` — Sleep disabled on AC power, auto-boot after power loss enabled (if supported), UPS attached, and kill-switch toggle documented.
3. Verify local services with `python3 scripts/outage_readiness_check.py --probe-tcp 127.0.0.1:<port>` (and `--probe-ollama http://127.0.0.1:11434` if serving local AI).

## 4. Zero-secret logging
Record only boolean readiness, host/port reachability, and physical/location notes. Never store passwords, SSH private keys, or 2FA codes in readiness state files.
