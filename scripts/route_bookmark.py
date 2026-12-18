#!/usr/bin/env python3
"""Public bookmark router + local skills overlap checker."""
import argparse, json, pathlib, re

RULES = [
    ("SM-OPS",      "ops",      r"routine|harness|usage|cron|token|script-first|guardrail"),
    ("SM-HARDWARE", "hardware", r"esp32|xiao|scanner|3d|80/20|extrusion|ollama|gpu|offline|outage|hardware|bom|sensor"),
    ("SM-DESIGN",   "design",   r"design|ui|ux|motif|picasso|css|theme|typography|layout"),
    ("SM-PERSONA",  "persona",  r"github|portfolio|kit|template|post|launch|public"),
    ("SM-VERIFY",   "verify",   r"audit|verify|interrogate|postmortem|eval|test|slop"),
    ("SM-BUILD",    "build",    r"app|tool|saas|teardown|reverse|api|worker|vercel|cloudflare|code|cli"),
]

def find_overlaps(text: str, skills_dir: pathlib.Path) -> list[str]:
    if not skills_dir.exists():
        return []
    words = {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 4}
    hits = []
    for p in sorted(skills_dir.iterdir()):
        if p.is_dir() and (words & set(p.name.lower().split("-"))):
            hits.append(p.name)
    return hits[:8]

def route(text: str, skills_dir: pathlib.Path) -> dict:
    t = text.lower()
    cat, lane = "SM-BUILD", "build"
    for c, l, pat in RULES:
        if re.search(pat, t):
            cat, lane = c, l
            break
    overlaps = find_overlaps(text, skills_dir)
    return {
        "category": cat,
        "lane": lane,
        "overlap_skills": overlaps,
        "action": "UPGRADE_OR_REPLACE" if overlaps else "NEW_DRAFT",
    }

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skills-dir", default="skills", help="Directory of existing skill folders")
    ap.add_argument("text", nargs="+")
    args = ap.parse_args()
    print(json.dumps(route(" ".join(args.text), pathlib.Path(args.skills_dir))))
