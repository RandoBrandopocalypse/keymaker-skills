---
name: hardware-buy-gate
description: "Gate hardware, homelab, and gadget buy-vs-wait calls behind verified live listings and resilience tier order (accounts L0 and power L1 before gadgets L2-L4)."
---

# Hardware Buy Gate

## Purpose
Prevent impulse hardware buys (like high-ticket homelab servers or edge gadgets) before foundational resilience gaps are closed, and enforce live listing verification on every price recommendation.

## When to use
- Before recommending a purchase for a local-AI rig, homelab server, backup internet kit, UPS, or sensor hardware.
- When evaluating hardware bookmarks or deals against a target price.

## Procedure
1. **Verify the listing live:** capture exact price, seller name, direct `https://` listing URL, condition/stock, and check timestamp. Never invent a price or URL.
2. **Classify the resilience tier:**
   - `L0`: Account recovery & offline 2FA keys
   - `L1`: Backup power (UPS / power station)
   - `L2`: Offline backup drive, LAN/mesh comms
   - `L3`: Local AI / offline knowledge host
   - `L4`: Gadgets, sensors, upgrades
3. **Run the deterministic gate:**
   ```bash
   python3 scripts/hardware_buy_gate.py \
     --name "Homelab Rig" --tier L4 --price 4299 --target 3500 \
     --seller "Example Store" --url "https://example.com/rig" \
     --checked-at "2026-11-27T04:30:00-06:00" \
     --readiness-state state/outage-readiness.json
   ```
4. **Report verdict as opinion:** label every buy/wait call as opinion with reasons (open L0/L1 blockers, target spread, sold comps). Never buy, reserve, or contact sellers without explicit owner approval.
