"""Fail when any skills markdown file still carries merge scaffolding."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

# Document shape left behind when skills are pasted together. Matched as a line
# prefix, as a whole heading title, or as the old-skill suffix phrase.
SCAFFOLD_PREFIX = "merges:"
SCAFFOLD_HEADINGS = frozenset({
    "which part to use",
    "old name map",
    "decided in the merge",
    "why one skill is better",
})
OLD_SKILL_PHRASE = "(from the old skill)"


def merge_scaffold(line: str) -> str | None:
    """Return a scaffold kind when the line is merge bookkeeping."""
    stripped = line.strip()
    folded = stripped.casefold()
    if folded.startswith(SCAFFOLD_PREFIX):
        return "merges-line"
    if OLD_SKILL_PHRASE in folded:
        return "old-skill-phrase"
    if not stripped.startswith("#"):
        return None
    title = stripped.lstrip("#").strip().casefold().rstrip(":")
    if title in SCAFFOLD_HEADINGS:
        return "scaffold-heading"
    return None


def find_merge_scaffold(text: str) -> list[str]:
    hits = []
    for n, line in enumerate(text.replace("\r\n", "\n").splitlines(), 1):
        kind = merge_scaffold(line)
        if kind:
            hits.append(f"{n}: {kind}: {line.strip()}")
    return hits


class MergeScaffoldTests(unittest.TestCase):
    def test_detector_flags_known_merge_scaffold(self):
        sample = (
            "Merges: one-tap-follow-up, single-funnel.\n"
            "## Why one skill is better\n"
            "## Which part to use\n"
            "## Old name map\n"
            "## Decided in the merge\n"
            "## Part A: one-tap-follow-up (from the old skill)\n"
            "Ordinary skill prose that mentions a merge in passing.\n"
        )
        hits = find_merge_scaffold(sample)
        kinds = [hit.split(": ", 2)[1] for hit in hits]
        self.assertEqual(
            kinds,
            [
                "merges-line",
                "scaffold-heading",
                "scaffold-heading",
                "scaffold-heading",
                "scaffold-heading",
                "old-skill-phrase",
            ],
            hits,
        )

    def test_skill_markdown_has_no_merge_scaffold(self):
        problems = []
        for path in sorted(SKILLS.rglob("*.md")):
            rel = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            for hit in find_merge_scaffold(text):
                problems.append(f"{rel}:{hit}")
        self.assertEqual(
            problems,
            [],
            "Merge scaffolding in skills markdown "
            "(a Merges: line, a scaffold heading, or '(from the old skill)'):\n  "
            + "\n  ".join(problems),
        )


if __name__ == "__main__":
    unittest.main()
