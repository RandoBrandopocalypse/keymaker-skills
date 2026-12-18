---
name: scan-to-8020-quote
description: "Turn a 3D scan (e.g., Bambu Lab S1 or phone LiDAR) or measured part envelope into a verified 80/20 T-slot aluminum extrusion cut list, hardware BOM, and ready-to-send factory RFQ (flat-pack or pre-assembled)."
---

# Scan-to-80/20 Quote Workflow

## When to use
When the user wants a custom aluminum extrusion frame, desk rig, enclosure, or mounting rack built around a real scanned or measured object without hand-calculating cut lengths and hardware counts.

## Steps
1. **Capture dimensions:** Extract bounding box `W × D × H` (mm or inches) from the 3D scan export (`.stl`/`.obj`/`.3mf`) or user measurements, plus cable/airflow clearance per side (default `10mm` or `0.5 in`).
2. **Pick profile series:**
   - Light desk rigs / displays / sensors: `1010` (1 in) or `2020` (20mm).
   - Heavy workstations / servers / workbench frames: `1515` (1.5 in) or `4040` (40mm).
3. **Generate exact cut list & RFQ:** Run `scripts/bom_8020_quote.py`:
   ```bash
   python3 scripts/bom_8020_quote.py --name "<project>" --w <W> --d <D> --h <H> --units in --clearance 0.5 --series 1010 --preassembled
   ```
4. **Verify before quoting:** Confirm outer footprint fits the target desk/space, check cable routing clearance, and confirm whether the supplier quotes pre-assembled vs. flat-pack.
5. **Draft only:** Hand the finished RFQ markdown to the user to send; never place an order or contact a vendor without explicit approval.
