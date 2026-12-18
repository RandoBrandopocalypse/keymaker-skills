#!/usr/bin/env python3
"""Lint every skills/*/SKILL.md frontmatter and fail on references to files that don't exist.

Checks
- frontmatter block present; `name` matches the folder, lowercase letters/digits/hyphens, <= 64 chars;
  `description` present, <= 1024 chars, no angle brackets.
- every Markdown link target and every backticked path-like token (contains "/" or ends in a known
  file extension) in any tracked .md file resolves to an existing file or folder, relative to the file
  or to the repo root. URLs, ~/ install paths, <placeholders> and generated dist/ outputs are skipped.
- defined terms (skills with a "## Terms" section): every ALL-CAPS label used outside code is defined
  as a `- **TERM**:` line under ## Setup (the roster) or ## Terms, and a term that starts with a number ("5 Funnels") must name
  that many items in its definition, or drop the number.
Usage: python3 scripts/check_skills.py [REPO_ROOT]   (exit 0 ok, 1 problems)
"""
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
EXTS = (".md", ".py", ".json", ".yaml", ".yml", ".sh", ".txt", ".zip", ".toml")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
TICK_RE = re.compile(r"`([^`\s]+)`")
GENERATED = ("dist/",)


def frontmatter(text: str):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    out = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def lint_skill(skill_md: Path) -> list[str]:
    errs, rel = [], skill_md.as_posix()
    fm = frontmatter(skill_md.read_text(encoding="utf-8").replace("\r\n", "\n"))
    if fm is None:
        return [f"{rel}: missing YAML frontmatter"]
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not name:
        errs.append(f"{rel}: frontmatter has no name")
    elif name != skill_md.parent.name or not NAME_RE.match(name) or len(name) > 64:
        errs.append(f"{rel}: bad name {name!r} (must match folder, lowercase-hyphen, <= 64 chars)")
    if not desc:
        errs.append(f"{rel}: frontmatter has no description")
    elif len(desc) > 1024 or "<" in desc or ">" in desc:
        errs.append(f"{rel}: description too long or contains angle brackets")
    return errs


TERM_LINE_RE = re.compile(r"^- \*\*([^*]+)\*\*:\s*(.*)$", re.M)
CAPS_RE = re.compile(r"\b[A-Z][A-Z_]{2,}(?:\*(?!\*))?")
COMMON_ACRONYMS = {"YAML", "JSON", "URL", "README"}


def undefined_terms(skill_md: Path) -> list[str]:
    text = skill_md.read_text(encoding="utf-8").replace("\r\n", "\n")
    if "\n## Terms" not in text:
        return []
    rel, errs = skill_md.as_posix(), []
    body = text.split("\n---\n", 1)[-1]
    sections = re.split(r"(?m)^## ", body)
    glossary = "\n".join(sec for sec in sections if sec.startswith(("Setup", "Terms")))
    terms = {m.group(1).strip(): m.group(2) for m in TERM_LINE_RE.finditer(glossary)}
    defined = {w for t in terms for w in CAPS_RE.findall(t)}
    prose = re.sub(r"```.*?```", "", body, flags=re.S)
    prose = re.sub(r"`[^`]*`", "", prose)
    for tok in sorted(set(CAPS_RE.findall(prose))):
        if tok in defined or tok in COMMON_ACRONYMS:
            continue
        if tok.endswith("_*") and any(d.startswith(tok[:-1]) for d in defined):
            continue
        errs.append(f"{rel}: term {tok!r} is used but never defined; add a '- **{tok}**: ...' line under ## Terms")
    for term, definition in terms.items():
        m = re.match(r"(\d+)\s", term)
        if not m:
            continue
        named = definition.rsplit(":", 1)[-1] if ":" in definition else ""
        items = [x for x in re.split(r",|\band\b", named) if x.strip()]
        if len(items) != int(m.group(1)):
            errs.append(f"{rel}: term {term!r} promises {m.group(1)} items but its definition does not name them; "
                        "name them after a colon, or drop the number")
    return errs


def candidate_refs(text: str):
    for m in LINK_RE.finditer(text):
        yield m.group(1).split("#", 1)[0]
    for m in TICK_RE.finditer(text):
        tok = m.group(1).rstrip(".,;:")
        if "/" in tok or tok.lower().endswith(EXTS):
            yield tok


def check_refs(md: Path, root: Path) -> list[str]:
    errs = []
    for ref in candidate_refs(md.read_text(encoding="utf-8")):
        if not ref or re.match(r"^[a-z][a-z0-9+.-]*:", ref, re.I) or ref.startswith(("~", "#", "/")):
            continue
        if "<" in ref or "*" in ref or ref.startswith(GENERATED):
            continue
        if not ((md.parent / ref).exists() or (root / ref).exists()):
            errs.append(f"{md.relative_to(root).as_posix()}: reference to missing file {ref!r}")
    return errs


def run(root: Path) -> list[str]:
    root = root.resolve()
    errs = []
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    if not skills:
        errs.append("no skills/*/SKILL.md found")
    for s in skills:
        errs += [e.replace(root.as_posix() + "/", "") for e in lint_skill(s) + undefined_terms(s)]
    for md in sorted(root.rglob("*.md")):
        if ".git" in md.parts or "dist" in md.relative_to(root).parts:
            continue
        errs += check_refs(md, root)
    return errs


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    root = Path(argv[0]) if argv else Path(__file__).resolve().parents[1]
    errs = run(root)
    for e in errs:
        print(f"FAIL {e}")
    print(f"check_skills: {len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
