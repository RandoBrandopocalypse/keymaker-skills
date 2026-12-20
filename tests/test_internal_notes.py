"""Fail when a public skill ships internal process notes."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

# Phrases and chat ids that belong in private install history, not a public skill.
NOTE_PATTERNS = (
    ("draft leftover", re.compile(r"Until then this file stays a draft")),
    ("approval history", re.compile(r"Approved by the user in")),
    ("install yes", re.compile(r"on the user's yes")),
    ("chat message id", re.compile(r"\bt\d{2,}u\b")),
)


def find_internal_notes(text: str) -> list[str]:
    hits = []
    for label, pattern in NOTE_PATTERNS:
        for match in pattern.finditer(text):
            hits.append(f"{label}: {match.group(0)}")
    return hits


class InternalNotesTests(unittest.TestCase):
    def test_detector_flags_known_process_notes(self):
        sample = (
            "Installed 2026-11-24 on the user's yes (Coach 1:1, t290u).\n"
            "Approved by the user in Mastermind Session.\n"
            "Until then this file stays a draft.\n"
        )
        hits = find_internal_notes(sample)
        self.assertTrue(any(h.startswith("install yes:") for h in hits), hits)
        self.assertTrue(any(h.startswith("approval history:") for h in hits), hits)
        self.assertTrue(any(h.startswith("draft leftover:") for h in hits), hits)
        self.assertTrue(any(h.startswith("chat message id:") for h in hits), hits)

    def test_public_skills_have_no_internal_process_notes(self):
        hits = []
        for path in sorted(SKILLS.rglob("*.md")):
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel = path.relative_to(ROOT).as_posix()
            for hit in find_internal_notes(text):
                hits.append(f"{rel}: {hit}")
        self.assertEqual(hits, [], "internal process notes in public skills:\n" + "\n".join(hits))


if __name__ == "__main__":
    unittest.main()
