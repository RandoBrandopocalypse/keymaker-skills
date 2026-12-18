#!/usr/bin/env python3
"""Build-stall code-comment hygiene scanner: flags TODO/FIXME debt,
commented-out code, and obvious narration comments using Python's tokenize
module (zero false positives on string literals). Zero external dependencies."""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import re
import sys
import tokenize

DEBT_RE = re.compile(r"#\s*(TODO|FIXME|HACK|XXX)\b", re.IGNORECASE)
COMMENTED_CODE_RE = re.compile(
    r"^#\s*(def |class |import |from \w+ import |return |if .+:|for .+ in |print\(|raise )"
)
OBVIOUS_RE = re.compile(
    r"#\s*(increment|set |initialize|loop through|return the |import the )\b",
    re.IGNORECASE,
)


def _classify(comment: str) -> str | None:
    if DEBT_RE.search(comment):
        return "DEBT_TAG"
    if COMMENTED_CODE_RE.match(comment):
        return "COMMENTED_CODE"
    if OBVIOUS_RE.search(comment):
        return "OBVIOUS_COMMENT"
    return None


def audit_file(path: pathlib.Path) -> list[dict]:
    findings: list[dict] = []
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix == ".py":
        try:
            tokens = tokenize.generate_tokens(io.StringIO(text).readline)
            for tok in tokens:
                if tok.type != tokenize.COMMENT:
                    continue
                if tok.start[0] == 1 and tok.string.startswith("#!"):
                    continue
                kind = _classify(tok.string)
                if kind:
                    findings.append({"file": str(path), "line": tok.start[0], "kind": kind, "text": tok.string.strip()})
            return findings
        except tokenize.TokenError:
            pass
    for idx, line in enumerate(text.splitlines(), start=1):
        if idx == 1 and line.startswith("#!"):
            continue
        stripped = line.lstrip()
        if not stripped.startswith("#"):
            continue
        kind = _classify(stripped)
        if kind:
            findings.append({"file": str(path), "line": idx, "kind": kind, "text": stripped})
    return findings


def self_test() -> int:
    import tempfile

    sample = (
        "#!/usr/bin/env python3\n"
        "# Keep why-comments: retry once because upstream rate-limits bursts.\n"
        "s = '# TODO: inside string literal must be ignored'\n"
        "# TODO: fix later\n"
        "# def old_func():\n"
        "x = 1  # increment counter\n"
    )
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "sample.py"
        p.write_text(sample, encoding="utf-8")
        hits = audit_file(p)
        kinds = {h["kind"] for h in hits}
        assert len(hits) == 3 and kinds == {"DEBT_TAG", "COMMENTED_CODE", "OBVIOUS_COMMENT"}, hits
    print(json.dumps({"self_test": "PASS", "kinds_checked": 3}))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit Python/shell files for stale, obvious, or commented-out code comments.")
    ap.add_argument("target", nargs="?", help="File or directory to scan")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if any findings are reported")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.target:
        ap.error("Provide a file/directory target or --self-test")

    t = pathlib.Path(args.target)
    if not t.exists():
        print(json.dumps({"ok": False, "error": f"Path not found: {t}"}))
        return 2

    files = [t] if t.is_file() else sorted(
        p for p in t.rglob("*") if p.is_file() and p.suffix in {".py", ".sh"} and "__pycache__" not in p.parts
    )
    all_findings: list[dict] = []
    for f in files:
        all_findings.extend(audit_file(f))

    out = {"ok": len(all_findings) == 0, "files_scanned": len(files), "findings_count": len(all_findings), "findings": all_findings}
    print(json.dumps(out, indent=2))
    return 1 if (args.strict and all_findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
