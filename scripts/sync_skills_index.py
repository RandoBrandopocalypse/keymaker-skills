#!/usr/bin/env python3
"""Deterministically rebuild skills/README.md and manifest.json from live repo files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
SCRIPTS_DIR = ROOT / "scripts"
ROUTINES_DIR = ROOT / "routines"
PLAYBOOKS_DIR = ROOT / "playbooks"
CATALOG_MD = ROOT / "CATALOG.md"


def parse_frontmatter(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    name = path.parent.name
    desc = ""
    if m:
        fm = m.group(1)
        nm = re.search(r"^name:\s*(.+)$", fm, re.M)
        if nm:
            name = nm.group(1).strip().strip('"').strip("'")
        dm = re.search(r"^description:\s*(>-|>|\|)?\s*(.*)$", fm, re.M)
        if dm:
            if dm.group(1):
                start = dm.end()
                block_lines = []
                for line in fm[start:].splitlines():
                    if not line.strip():
                        continue
                    if line.startswith((" ", "\t")):
                        block_lines.append(line.strip())
                    else:
                        break
                desc = " ".join(block_lines).strip()
            else:
                desc = dm.group(2).strip().strip('"').strip("'")
    desc = re.sub(r"\s+", " ", desc).strip()
    return name, desc


def parse_catalog_stalls() -> dict[str, str]:
    """Return mapping of repo-relative path -> stall code (e.g. SM-RECALL)."""
    mapping: dict[str, str] = {}
    if not CATALOG_MD.exists():
        return mapping
    current_stall = ""
    for line in CATALOG_MD.read_text(encoding="utf-8").splitlines():
        hm = re.search(r"`(SM-[A-Z]+)`", line)
        if line.startswith("## ") and hm:
            current_stall = hm.group(1)
            continue
        if current_stall:
            pm = re.match(r"^\s*-\s*`([^`]+)`", line)
            if pm:
                mapping[pm.group(1)] = current_stall
    return mapping


def main() -> int:
    stall_map = parse_catalog_stalls()
    rows: list[tuple[str, str, str]] = []
    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        slug = skill_md.parent.name
        name, desc = parse_frontmatter(skill_md)
        rows.append((slug, name, desc or f"Reusable skill `{name}`."))

    lines = [
        "# skills/",
        "",
        "Installable, reusable agent skills that have passed `scripts/scrub-check.sh` (`LEAKS: 0`). Each skill lives in its own folder with a SKILL.md file.",
        "",
        f"## Shipped skills ({len(rows)})",
        "",
    ]
    for slug, _name, desc in rows:
        lines.append(f"- `{slug}` — {desc}")
    lines.append("")

    readme = SKILLS_DIR / "README.md"
    readme.write_text("\n".join(lines), encoding="utf-8")

    scripts = sorted(
        p for p in SCRIPTS_DIR.iterdir() if p.is_file() and p.suffix in {".py", ".sh"}
    )
    routines = sorted(
        p for p in ROUTINES_DIR.glob("*.md") if p.name.lower() != "readme.md"
    ) if ROUTINES_DIR.exists() else []
    playbooks = sorted(
        p for p in PLAYBOOKS_DIR.glob("*.md") if p.name.lower() != "readme.md"
    ) if PLAYBOOKS_DIR.exists() else []

    manifest = {
        "name": "bstack-kit",
        "schema_version": "1.0",
        "license": "MIT",
        "counts": {
            "skills": len(rows),
            "scripts": len(scripts),
            "routines": len(routines),
            "playbooks": len(playbooks),
        },
        "entrypoints": {
            "verify": "scripts/test_kit.sh",
            "scrub": "scripts/scrub-check.sh",
            "index": "scripts/sync_skills_index.py",
        },
        "skills": [
            {
                "slug": slug,
                "name": name,
                "path": f"skills/{slug}/SKILL.md",
                "stall": stall_map.get(f"skills/{slug}/SKILL.md", "UNASSIGNED"),
                "description": desc,
            }
            for slug, name, desc in rows
        ],
        "scripts": [
            {
                "name": p.name,
                "path": f"scripts/{p.name}",
                "runtime": "python3" if p.suffix == ".py" else "bash",
                "stall": stall_map.get(f"scripts/{p.name}", "UNASSIGNED"),
            }
            for p in scripts
        ],
        "routines": [f"routines/{p.name}" for p in routines],
        "playbooks": [f"playbooks/{p.name}" for p in playbooks],
    }
    manifest_path = ROOT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Updated {readme} ({len(rows)} skills) and {manifest_path} ({len(scripts)} scripts).")
    return 0


if __name__ == "__main__":
    argparse.ArgumentParser(
        description="Rebuild bstack-kit/skills/README.md and manifest.json from live repo files."
    ).parse_args()
    raise SystemExit(main())
