#!/usr/bin/env python3
"""Lint a local Markdown knowledge base (fact cards) for citations, freshness, and duplicates.

Zero external dependencies. Exit 0 on clean pass, 1 when --strict finds issues.
Run --self-test to verify.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

FIELD_RE = re.compile(r"^\s*[-*]\s*([a-zA-Z0-9_-]+)\s*:\s*(.*)$")
DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
SLUG_DATE_PREFIX_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-")


def parse_card(path: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = FIELD_RE.match(line)
        if m:
            key = m.group(1).strip().lower()
            val = m.group(2).strip()
            if key not in fields:
                fields[key] = val
    return fields


def parse_date(val: str) -> dt.date | None:
    m = DATE_RE.search(val or "")
    if not m:
        return None
    try:
        return dt.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def lint_kb(
    kb_dir: Path,
    max_age_days: int = 90,
    today: dt.date | None = None,
) -> dict[str, Any]:
    ref_today = today or dt.date.today()
    files = sorted(p for p in kb_dir.rglob("*.md") if p.name.lower() not in {"readme.md", "index.md"})
    issues: list[dict[str, str]] = []
    slug_map: dict[str, list[str]] = {}

    for path in files:
        rel = str(path.relative_to(kb_dir))
        fields = parse_card(path)
        slug = SLUG_DATE_PREFIX_RE.sub("", path.stem).lower()
        slug_map.setdefault(slug, []).append(rel)

        if not fields.get("claim"):
            issues.append({"file": rel, "code": "MISSING_CLAIM", "detail": "No 'claim:' field found."})
        if not fields.get("source"):
            issues.append({"file": rel, "code": "MISSING_SOURCE", "detail": "No 'source:' citation found."})

        as_of = parse_date(fields.get("as-of", "") or fields.get("date", "") or path.stem)
        kind = fields.get("kind", "").lower()
        expires = parse_date(fields.get("expires", ""))

        if expires and expires < ref_today:
            issues.append({
                "file": rel,
                "code": "EXPIRED",
                "detail": f"Card expired on {expires.isoformat()} (today {ref_today.isoformat()}).",
            })
        elif as_of is None:
            issues.append({"file": rel, "code": "MISSING_DATE", "detail": "No ISO date in 'as-of:' or filename."})
        elif kind != "evergreen" and (ref_today - as_of).days > max_age_days:
            age = (ref_today - as_of).days
            issues.append({
                "file": rel,
                "code": "STALE",
                "detail": f"Card as-of {as_of.isoformat()} is {age}d old (max {max_age_days}d).",
            })

    duplicates = {slug: paths for slug, paths in slug_map.items() if len(paths) > 1}
    for slug, paths in sorted(duplicates.items()):
        issues.append({
            "file": ", ".join(paths),
            "code": "DUPLICATE_TOPIC",
            "detail": f"Multiple cards share topic slug '{slug}'.",
        })

    return {
        "kb_dir": str(kb_dir),
        "cards_checked": len(files),
        "issues_count": len(issues),
        "status": "PASS" if not issues else "WARN",
        "duplicates": duplicates,
        "issues": issues,
    }


def render_markdown(rep: dict[str, Any]) -> str:
    lines = [
        f"# Local KB Lint Report: `{rep['status']}`",
        f"- **Directory:** `{rep['kb_dir']}`",
        f"- **Cards checked:** {rep['cards_checked']} · **Issues:** {rep['issues_count']}",
    ]
    if rep["issues"]:
        lines.append("\n## Findings")
        for item in rep["issues"]:
            lines.append(f"- `{item['code']}` — `{item['file']}`: {item['detail']}")
    else:
        lines.append("- **Findings:** None (all cards cited, fresh, and unique).")
    return "\n".join(lines) + "\n"


def run_self_test() -> int:
    ref = dt.date(2026, 11, 27)
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "2026-11-25-good-card.md").write_text(
            "# Fact card\n- claim: Example verified fact\n- kind: evergreen\n- source: https://example.org\n- as-of: 2026-11-25\n",
            encoding="utf-8",
        )
        (d / "2026-01-01-bad-card.md").write_text(
            "# Fact card\n- claim: Old fact\n- as-of: 2026-01-01\n- expires: 2026-06-01\n",
            encoding="utf-8",
        )
        (d / "2026-11-26-good-card.md").write_text(
            "# Fact card\n- claim: Duplicate topic\n- source: https://example.org/2\n- as-of: 2026-11-26\n",
            encoding="utf-8",
        )
        rep = lint_kb(d, max_age_days=90, today=ref)
        codes = {i["code"] for i in rep["issues"]}
        assert rep["cards_checked"] == 3, rep
        assert {"MISSING_SOURCE", "EXPIRED", "DUPLICATE_TOPIC"} <= codes, rep
    print(json.dumps({"self_test": "PASS", "codes_verified": ["MISSING_SOURCE", "EXPIRED", "DUPLICATE_TOPIC"]}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Lint a local Markdown KB for citations, freshness, and duplicates.")
    p.add_argument("kb_dir", nargs="?", type=Path, help="Directory of Markdown fact cards")
    p.add_argument("--max-age-days", type=int, default=90, help="Staleness threshold for non-evergreen cards")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p.add_argument("--strict", action="store_true", help="Exit 1 if any issues are found")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.kb_dir:
        p.error("Provide a kb_dir path or --self-test")

    rep = lint_kb(args.kb_dir, max_age_days=args.max_age_days)
    if args.format == "json":
        print(json.dumps(rep, indent=2))
    else:
        print(render_markdown(rep))
    return 1 if (args.strict and rep["issues_count"] > 0) else 0


if __name__ == "__main__":
    sys.exit(main())
