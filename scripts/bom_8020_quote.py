#!/usr/bin/env python3
"""
[BK-3] Scan-to-80/20 T-Slot Extrusion Cut-List & Factory RFQ Generator.
Takes scanned part envelope (W x D x H in mm or inches) + clearance + series
and outputs a clean cut list, hardware count, and pre-assembled RFQ sheet.
"""
import argparse, json, math, sys

SERIES = {
    "1010": {"profile_mm": 25.4, "fastener": "1/4-20", "label": "10 Series (1.0 in / 25.4mm)"},
    "1515": {"profile_mm": 38.1, "fastener": "5/16-18", "label": "15 Series (1.5 in / 38.1mm)"},
    "2020": {"profile_mm": 20.0, "fastener": "M5",     "label": "20 Series (20mm Metric)"},
    "4040": {"profile_mm": 40.0, "fastener": "M8",     "label": "40 Series (40mm Metric)"},
}

def build_bom(name: str, w_mm: float, d_mm: float, h_mm: float, clearance_mm: float, series: str, shelves: int, preassembled: bool) -> dict:
    spec = SERIES[series]
    p = spec["profile_mm"]
    inner_w = round(w_mm + 2 * clearance_mm, 1)
    inner_d = round(d_mm + 2 * clearance_mm, 1)
    inner_h = round(h_mm + 2 * clearance_mm, 1)

    outer_w = round(inner_w + 2 * p, 1)
    outer_d = round(inner_d + 2 * p, 1)
    outer_h = round(inner_h + 2 * p, 1)

    # 4 vertical posts (full outer height), 4+2*shelves width rails (inner_w), 4+2*shelves depth rails (inner_d)
    w_rails = 4 + 2 * shelves
    d_rails = 4 + 2 * shelves
    cuts = [
        {"part": "Vertical corner post", "qty": 4,       "length_mm": outer_h, "length_in": round(outer_h / 25.4, 2)},
        {"part": "Width rail (X)",       "qty": w_rails, "length_mm": inner_w, "length_in": round(inner_w / 25.4, 2)},
        {"part": "Depth rail (Y)",       "qty": d_rails, "length_mm": inner_d, "length_in": round(inner_d / 25.4, 2)},
    ]
    total_mm = sum(c["qty"] * c["length_mm"] for c in cuts)
    joints = 8 + 4 * shelves  # 2 gussets per rail end where needed
    gussets = (w_rails + d_rails) * 2
    fasteners = gussets * 2  # 2 T-nuts + 2 bolts per 2-hole gusset

    return {
        "project": name,
        "series": series,
        "series_label": spec["label"],
        "preassembled_request": preassembled,
        "scanned_envelope_mm": {"w": w_mm, "d": d_mm, "h": h_mm, "clearance_each_side": clearance_mm},
        "outer_frame_mm": {"w": outer_w, "d": outer_d, "h": outer_h},
        "outer_frame_in": {"w": round(outer_w / 25.4, 2), "d": round(outer_d / 25.4, 2), "h": round(outer_h / 25.4, 2)},
        "extrusion_cuts": cuts,
        "total_extrusion_mm": round(total_mm, 1),
        "total_extrusion_ft": round(total_mm / 304.8, 2),
        "hardware": {
            "2_hole_corner_gussets": gussets,
            "t_nuts_and_bolts": f"{fasteners}x {spec['fastener']} drop-in T-nut + SHCS",
            "end_caps": 8,
            "leveling_feet_or_casters": 4,
        },
        "joints_count": joints,
    }

def render_rfq(bom: dict) -> str:
    lines = [
        f"# 80/20 Custom Frame RFQ — {bom['project']}",
        f"- **Profile:** {bom['series_label']}",
        f"- **Outer dimensions:** {bom['outer_frame_in']['w']} in W × {bom['outer_frame_in']['d']} in D × {bom['outer_frame_in']['h']} in H ({bom['outer_frame_mm']['w']} × {bom['outer_frame_mm']['d']} × {bom['outer_frame_mm']['h']} mm)",
        f"- **Assembly option:** {'Pre-assembled frame requested (also quote flat-pack kit)' if bom['preassembled_request'] else 'Flat-pack cut-to-length kit'}",
        "",
        "## Extrusion Cut List",
        "| Part | Qty | Length (in) | Length (mm) |",
        "|---|---:|---:|---:|",
    ]
    for c in bom["extrusion_cuts"]:
        lines.append(f"| {c['part']} | {c['qty']} | {c['length_in']} | {c['length_mm']} |")
    lines += [
        "",
        f"**Total extrusion:** {bom['total_extrusion_ft']} ft ({bom['total_extrusion_mm']} mm)",
        "",
        "## Hardware & Fasteners",
        f"- Corner gussets (2-hole): {bom['hardware']['2_hole_corner_gussets']}",
        f"- Fasteners: {bom['hardware']['t_nuts_and_bolts']}",
        f"- End caps: {bom['hardware']['end_caps']}",
        f"- Feet / casters: {bom['hardware']['leveling_feet_or_casters']}",
    ]
    return "\n".join(lines)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--w", type=float, required=True, help="Scanned object width")
    ap.add_argument("--d", type=float, required=True, help="Scanned object depth")
    ap.add_argument("--h", type=float, required=True, help="Scanned object height")
    ap.add_argument("--units", choices=["mm", "in"], default="mm")
    ap.add_argument("--clearance", type=float, default=10.0, help="Clearance per side in same units")
    ap.add_argument("--series", choices=list(SERIES.keys()), default="1010")
    ap.add_argument("--shelves", type=int, default=0)
    ap.add_argument("--preassembled", action="store_true")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    args = ap.parse_args()
    scale = 25.4 if args.units == "in" else 1.0
    bom = build_bom(args.name, args.w * scale, args.d * scale, args.h * scale, args.clearance * scale, args.series, args.shelves, args.preassembled)
    print(json.dumps(bom, indent=2) if args.format == "json" else render_rfq(bom))
