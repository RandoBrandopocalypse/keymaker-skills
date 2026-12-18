#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "== 1. sync_skills_index.py =="
python3 "$ROOT/scripts/sync_skills_index.py"

echo "== 2. scrub-check.sh =="
"$ROOT/scripts/scrub-check.sh" "$ROOT"

echo "== 3. python syntax, CLI --help & --self-test invariants =="
PY_COUNT=0
SELF_TESTS=0
for f in "$ROOT"/scripts/*.py; do
  PY_COUNT=$((PY_COUNT + 1))
  python3 -m py_compile "$f"
  python3 "$f" --help >/dev/null
  if grep -q -- "--self-test" "$f"; then
    python3 "$f" --self-test >/dev/null
    SELF_TESTS=$((SELF_TESTS + 1))
  fi
done
rm -rf "$ROOT/scripts/__pycache__"
echo "Python invariants OK (py_scripts: $PY_COUNT, self_tests_passed: $SELF_TESTS)"

echo "== 4. manifest.json, CATALOG.md, README.md & SKILL.md invariants =="
python3 - "$ROOT" << 'PY'
import json
import os
import sys
from pathlib import Path

root = Path(sys.argv[1])
skills_dir = root / "skills"
scripts_dir = root / "scripts"
skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
script_files = sorted(p for p in scripts_dir.iterdir() if p.is_file())
errors = []

for sd in skill_dirs:
    sm = sd / "SKILL.md"
    if not sm.exists():
        errors.append(f"missing SKILL.md in {sd.name} -> create skills/{sd.name}/SKILL.md with YAML frontmatter")
        continue
    text = sm.read_text(encoding="utf-8", errors="ignore")
    if not text.startswith("---\n"):
        errors.append(f"{sd.name}/SKILL.md missing YAML frontmatter -> add leading --- name/description block")
        continue
    fm = text.split("---\n", 2)[1] if text.count("---\n") >= 2 else ""
    if "name:" not in fm or "description:" not in fm:
        errors.append(f"{sd.name}/SKILL.md frontmatter missing name or description -> add both keys")

for sf in script_files:
    if sf.suffix == ".sh" and not os.access(sf, os.X_OK):
        errors.append(f"scripts/{sf.name} is not executable -> run chmod +x scripts/{sf.name}")

catalog_text = (root / "CATALOG.md").read_text(encoding="utf-8") if (root / "CATALOG.md").exists() else ""
readme_text = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").exists() else ""

for sd in skill_dirs:
    rel = f"skills/{sd.name}/SKILL.md"
    if rel not in catalog_text:
        errors.append(f"CATALOG.md missing '{rel}' -> add it under its SM-* stall section in CATALOG.md")

for sf in script_files:
    rel = f"scripts/{sf.name}"
    if rel not in catalog_text:
        errors.append(f"CATALOG.md missing '{rel}' -> add it under its SM-* stall section in CATALOG.md")
    if rel not in readme_text:
        errors.append(f"README.md missing '{rel}' -> add a row for {rel} to the Scripts table in README.md")

manifest_path = root / "manifest.json"
if manifest_path.exists():
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("counts", {}).get("skills") != len(skill_dirs):
        errors.append(f"manifest skills count mismatch -> re-run scripts/sync_skills_index.py")
    if manifest.get("counts", {}).get("scripts") != len(script_files):
        errors.append(f"manifest scripts count mismatch -> re-run scripts/sync_skills_index.py")
    for s in manifest.get("skills", []):
        if s.get("stall") == "UNASSIGNED":
            errors.append(f"manifest has UNASSIGNED skill '{s.get('slug')}' -> map it under SM-* in CATALOG.md")
    for sc in manifest.get("scripts", []):
        if sc.get("stall") == "UNASSIGNED":
            errors.append(f"manifest has UNASSIGNED script '{sc.get('name')}' -> map it under SM-* in CATALOG.md")

if errors:
    for e in errors:
        print(f"INVARIANT FAIL: {e}", file=sys.stderr)
    sys.exit(1)
print(f"Frontmatter, CATALOG, README & manifest invariants OK (skills: {len(skill_dirs)}, scripts: {len(script_files)}, unassigned: 0)")
PY

echo "== 5. comment_audit.py --strict =="
if [ -f "$ROOT/scripts/comment_audit.py" ]; then
  python3 "$ROOT/scripts/comment_audit.py" "$ROOT/scripts" --strict >/dev/null
  echo "Comment audit OK (0 findings)"
fi

echo "ALL CHECKS PASSED (skills: $(find "$ROOT/skills" -mindepth 1 -maxdepth 1 -type d | wc -l), scripts: $(find "$ROOT/scripts" -maxdepth 1 -type f | wc -l), self_tests: $SELF_TESTS)"
