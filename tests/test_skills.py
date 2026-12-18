"""keymaker-skills checks: frontmatter lint, no dangling file references, F15/F25/F30/F34 content."""
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_zip  # noqa: E402
import check_skills  # noqa: E402

SKILL = ROOT / "skills" / "burn-down-funnel-public"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def body(text: str) -> str:
    return text.split("\n---\n", 1)[1] if text.startswith("---\n") else text


class Lint(unittest.TestCase):
    def test_repo_passes_check_skills(self):
        self.assertEqual(check_skills.run(ROOT), [])

    def test_lint_catches_missing_file_and_bad_frontmatter(self):
        with tempfile.TemporaryDirectory() as d:
            s = Path(d, "skills", "demo")
            s.mkdir(parents=True)
            (s / "SKILL.md").write_text("---\nname: Wrong_Name\n---\nSee `references/missing.md`.\n", encoding="utf-8")
            errs = "\n".join(check_skills.run(Path(d)))
            self.assertIn("bad name", errs)
            self.assertIn("no description", errs)
            self.assertIn("missing file 'references/missing.md'", errs)


    def test_lint_catches_undefined_and_unnamed_terms(self):
        bad = ("---\nname: demo\ndescription: x\n---\n## Setup\n- **HUMAN**: you.\n"
               "## Terms\n- **5 Funnels**: the five areas.\n## Steps\nGive it to BOT. HUMAN reviews.\n")
        good = ("---\nname: demo\ndescription: x\n---\n## Setup\n- **HUMAN**: you.\n"
                "## Terms\n- **3 Pillars**: the areas: Work, Home, and Money.\n- **BOT**: agent work.\n"
                "## Steps\nGive it to BOT. HUMAN reviews.\n")
        for text, want in ((bad, 2), (good, 0)):
            with tempfile.TemporaryDirectory() as d:
                s = Path(d, "skills", "demo")
                s.mkdir(parents=True)
                (s / "SKILL.md").write_text(text, encoding="utf-8")
                errs = check_skills.undefined_terms(s / "SKILL.md")
                self.assertEqual(len(errs), want, errs)


class F15Install(unittest.TestCase):
    def test_claude_ai_steps_are_the_zip_flow(self):
        for p in (ROOT / "README.md", SKILL / "README.md"):
            t = read(p)
            with self.subTest(p.name):
                self.assertIn("Customize > Skills > +", t)
                self.assertNotRegex(t, r"upload `SKILL\.md`")

    def test_zip_build_has_skill_folder_at_top(self):
        with tempfile.TemporaryDirectory() as d:
            z = build_zip.build(SKILL, Path(d))
            names = zipfile.ZipFile(z).namelist()
            self.assertIn("burn-down-funnel-public/SKILL.md", names)
            first = z.read_bytes()
            self.assertEqual(build_zip.build(SKILL, Path(d)).read_bytes(), first, "build is deterministic")

    def test_release_step_documented(self):
        self.assertIn("build_zip.py", read(ROOT / "RELEASING.md"))


class F25Contradictions(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL / "SKILL.md")
        self.body = body(self.text)

    def test_logins_are_human_only(self):
        bot = next(l for l in self.body.splitlines() if l.startswith("- **AGENT**: lookups"))
        human = next(l for l in self.body.splitlines() if l.startswith("- **HUMAN**: 5 minutes"))
        self.assertNotIn("login", bot.lower())
        self.assertIn("Logins", human)

    def test_bot_maps_to_agent_roles(self):
        bot = next(l for l in self.body.splitlines() if l.startswith("- **AGENT**: lookups"))
        self.assertIn("AGENT_*", bot)

    def test_trigger_is_narrow(self):
        desc = check_skills.frontmatter(self.text)["description"]
        self.assertTrue(desc.startswith("Use when the user asks to plan, prioritize, or triage"))
        self.assertNotIn("Every reply", self.body)

    def test_counts_header_optional(self):
        self.assertRegex(self.body, r"1\. Optional: open with counts")


class F30F34Repo(unittest.TestCase):
    def test_license_holder(self):
        self.assertEqual(read(ROOT / "LICENSE").splitlines()[2], "Copyright (c) 2026 RandoBrandopocalypse")

    def test_root_readme_lists_every_skill(self):
        t = read(ROOT / "README.md")
        for s in (ROOT / "skills").iterdir():
            if s.is_dir():
                self.assertIn(f"skills/{s.name}/", t)

    def test_description_is_platform_neutral_and_consistent(self):
        self.assertNotIn("A Claude skill", read(SKILL / "README.md"))
        self.assertIn("Portable agent skills", read(ROOT / "README.md"))


if __name__ == "__main__":
    unittest.main()
