---
name: home-node-remote-server
description: "Turn an always-on home laptop or mini-PC into a safe private remote server behind a mesh VPN, with 5-minute local Wi-Fi/DNS triage verified via outage_readiness_check.py."
---

# Home Device as Remote Server

Use this skill when setting up, auditing, or troubleshooting an always-on home computer (laptop, mini-PC, or spare desktop) for remote access, local Wi-Fi reliability, or local-AI hosting.

## 1. Security First (Zero Public Ports)
- Never open router port forwards for SSH, RDP, or local AI endpoints.
- Connect through a private mesh VPN (such as Tailscale) and lock SSH/remote login to key-based authentication only.
- Never store or echo passwords, SSH private keys, recovery codes, or 2FA secrets in chat or logs.

## 2. Uptime & Power Hygiene
1. Disable OS sleep and lid-close suspend while on AC power.
2. Enable BIOS/UEFI auto-boot on AC power restore and connect the node to a tested battery backup / UPS.
3. Schedule automated encrypted backups of node state to a second drive or cloud target.

## 3. Verify with Script
Run `scripts/outage_readiness_check.py` (with optional `--probe-tcp <mesh-ip>:<port>` and `--probe-ollama <url>`) to track L0–L4 gaps in priority order and confirm reachability before relying on the node.

## 4. 5-Minute Home Wi-Fi & DNS Triage
When a home node or laptop has slow or dropping internet, isolate the exact layer before rebooting everything:
1. Run `scripts/outage_readiness_check.py --probe-wifi` (pass `--gateway <router-ip>` if auto-detection is unavailable).
2. Act on the verdict:
   - **`LOCAL_LAN_OR_WIFI_ISSUE`:** Test wired Ethernet vs Wi-Fi, move the node to 5 GHz (or wired), and switch off congested 2.4 GHz channels.
   - **`ISP_UPSTREAM_ISSUE`:** Local LAN is healthy; check modem/ONT lights or ISP outage before changing router settings.
   - **`DNS_RESOLUTION_ISSUE`:** Raw IP works; set router/device DNS to `1.1.1.1` or `9.9.9.9` and re-run `--probe-wifi`.
   - **`OK`:** Gateway, upstream IP, and DNS are healthy; inspect the target service or mesh VPN endpoint with `--probe-tcp`.
