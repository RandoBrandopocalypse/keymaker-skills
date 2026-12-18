---
name: teardown
description: "Use when the user drops a link, product, app, or overpriced tool and wants to reverse engineer how it works and build a cheaper, simpler, turnkey personal version (zero-soldering hardware or clean-room software), gated by pstack-gate."
---
# Teardown — Turnkey Reverse-Engineering & Personal Build Skill

Use this skill whenever the user drops a URL, product, SaaS tool, or piece of gear and wants to reverse engineer how it actually works and build a cheaper, simpler, turnkey personal version.

## 0. Mandatory Quality Gate (`pstack-gate`)
Load and enforce `pstack-gate` (`poteto-mode` + `interrogate` + `correct`) on **every** teardown before sending anything to the user:
- If any part link, price, protocol, vehicle/device compatibility, or code block is unverified or sloppy, **kill the draft internally**, isolate the root mistake, switch methodology, and refire (max 2 retries) until it passes live verification.
- When a refire exposes a repeatable mistake class, encode the prevention guard into this skill (or log to the postmortems folder for Coach) — never create rogue background routines without explicit approval.

## 1. Zero-Friction Start (Drop a Link, Take It Over)
Accept a bare URL, screenshot, product name, or short description. Do NOT stall with a setup interview. Inspect the target live first (`WebFetch`, `WebSearch`, `ProductSearch`) to see its exact features, pricing, specs, and underlying tech.

## 2. Phase 1 — Ruthless Deconstruction
Break the product down to brass tacks:
1. **The Real Job:** One plain sentence saying what it actually does.
2. **The 20% That Matters vs. 80% Bloat:** Strip out enterprise fluff, brand tax, and artificial paywalls. Focus on the core 1-3 jobs the user actually wants.
3. **Under the Hood:**
   - **Software / SaaS:** Core data model, UI flow, open-source libraries or public APIs that already solve the hard parts, and free/cheap hosting (Cloudflare Workers, Vercel, or local app/script).
   - **Physical / Hardware / Automotive / Home:** Identify the real underlying standard or mechanical principle (e.g., OBD-II/CAN/J1850, USB serial, Bluetooth LE, Matter/Wi-Fi relay, off-the-shelf sensors, standard 80/20 aluminum extrusion, or stock hardware).
4. **The Honesty Wall:** Call out immediately if the real moat is a private live database, encrypted cloud DRM, or safety-critical certified hardware. Never burn the user's time on a dead end.

## 3. Phase 2 — Zero-Soldering, Plug-and-Play First (Hardware & Physical)
Assume the user does NOT want to solder microchips, design PCBs, or wire breadboards:
- Default to **off-the-shelf plug-in adapters and bridges** (USB/Bluetooth dongles, pre-built modules, standard connectors, ready-made enclosures, or cut-to-size extrusion/hardware) paired with custom software doing the brains.
- Verify every part's real live price, compatibility, and seller link (`ProductSearch` / `WebFetch`). Never invent prices, specs, pinouts, or URLs.

## 4. Phase 3 — Sticker Price vs. Your Build
Give a crisp 3-line bottom line before building:
- **What they charge:** Live sticker or annual subscription price.
- **Your turnkey cost:** Verified parts + hosting (default zero-cost free tier when possible).
- **Verdict:** **BUILD IT**, **HYBRID HACK** (cheap plug-in part + custom code), or **JUST BUY IT** (if a cheap existing product beats DIY).

## 5. Phase 4 — Take It Over (Deliver the Build, Not Homework)
Do not hand the user vague advice. Deliver the actual working path:
- **Personal Web App / SaaS Replacement:** Load the `picasso` skill for visual polish, build a clean-room working v1, and prepare it for personal hosting (Cloudflare Workers / Vercel / local).
- **Code / Device Bridge (e.g., car/sensor/CLI tool):** Write the real, runnable script or bridge, verify syntax/logic by running it, and pair it with the exact verified plug-in adapter list and plain-English plug-in steps.
- **Physical / Shop Build:** Deliver a clean Bill of Materials (BOM), verified part links, and exact dimensions/cut list ready to hand to a shop or hardware store.

## 6. Clean-Room & Safety Boundaries
- **Personal clean-room builds only:** Rebuild the workflow and function from scratch with your own code and design. Never copy proprietary source code, bypass DRM/paywalls, steal private data, or clone trademarks/logos.
- **Never fabricate specs or compatibility:** Especially on vehicles, electrical, or mechanical parts, verify exact year/model/protocol from live docs or state plainly what must be confirmed.
- **Never spend money, sign up, or publish publicly** without the user's explicit approval.
