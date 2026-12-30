"""Offline validation. No model requests and no writes to installed skills."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import correct


class Library(unittest.TestCase):
    def test_skills(self):
        names = set()
        descriptions = set()
        for p in correct.LIB.iterdir():
            if not p.is_dir():
                continue
            text = (p / "SKILL.md").read_text()
            meta, body = text.split("\n---\n", 1)
            header, name, desc = meta.splitlines()
            self.assertEqual(header, "---")
            self.assertEqual(name, "name: " + p.name)
            self.assertTrue(desc.startswith("description: ") and len(desc) > 35)
            self.assertNotIn(desc, descriptions)
            descriptions.add(desc)
            names.add(p.name)
            self.assertEqual((correct.ROOT / ".agents/skills" / p.name).resolve(), p)
            self.assertTrue((p / "CHANGELOG.md").read_text().strip())
            self.assertGreaterEqual(body.count("- Good"), 2)
            self.assertGreaterEqual(body.count("- Bad"), 1)
            cases = json.loads((p / "cases.json").read_text())
            self.assertGreaterEqual(len(cases), 3)
            self.assertEqual(len(cases), len({i["request"] for i in cases}))
            self.assertTrue(all(i["expected"] for i in cases))
        self.assertTrue(
            {
                "checkout-match",
                "installed-app-check",
                "pr-readiness",
                "served-release",
                "connector-proof",
                "skill-factory",
            }
            <= names
        )


class Corrections(unittest.TestCase):
    def setUp(self):
        oldroot, oldlib = correct.ROOT, correct.LIB
        self.name = "pr-readiness"
        t = tempfile.TemporaryDirectory(
            dir=oldroot / "tests" if (oldroot / "tests").is_dir() else oldroot
        )
        self.addCleanup(t.cleanup)
        self.addCleanup(setattr, correct, "ROOT", oldroot)
        self.addCleanup(setattr, correct, "LIB", oldlib)
        correct.ROOT = Path(t.name)
        correct.LIB = correct.ROOT / ".claude/skills"
        self.p = correct.LIB / self.name
        shutil.copytree(oldlib / self.name, self.p)
        self.spec = {
            "before": "## Examples",
            "after": "Report the SHA at the top.\n\n## Examples",
            "reason": "Test only. Make the tested commit visible.",
            "request": "Which commit ran CI in the offline example?",
            "expected": "State the tested SHA first.",
        }

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.p.iterdir()}

    def test_preview_then_approve(self):
        saved = self.snapshot()
        with contextlib.redirect_stdout(io.StringIO()) as preview:
            correct.run(self.name, self.spec)
        self.assertEqual(saved, self.snapshot())
        self.assertEqual(preview.getvalue().count("+++ b/"), 3)
        review = preview.getvalue().split()[-1]
        with contextlib.redirect_stdout(io.StringIO()):
            correct.run(self.name, self.spec, review)
        self.assertEqual(
            len([k for k, v in self.snapshot().items() if saved[k] != v]), 3
        )
        self.assertEqual(
            json.loads((self.p / "cases.json").read_text())[-1]["expected"],
            self.spec["expected"],
        )
        with self.assertRaises(ValueError):
            correct.run(self.name, self.spec, review)

    def test_stale_or_wrong_review(self):
        review = correct.build(self.name, self.spec)[-1]
        for key in ["bad", review]:
            if key == review:
                with (self.p / "SKILL.md").open("a") as f:
                    f.write("Another edit\n")
            saved = self.snapshot()
            with self.assertRaises(ValueError):
                correct.run(self.name, self.spec, key)
            self.assertEqual(saved, self.snapshot())

    def test_unrelated_or_ambiguous(self):
        with self.assertRaises(ValueError):
            correct.build("../other", self.spec)
        with self.assertRaises(ValueError):
            correct.build(self.name, dict(self.spec, before="the"))
        with self.assertRaises(ValueError):
            correct.build(self.name, dict(self.spec, before="missing passage"))

    def test_symlink_escape(self):
        file = self.p / "SKILL.md"
        moved = file.rename(correct.ROOT / "other.md")
        file.symlink_to(moved)
        with self.assertRaises(ValueError):
            correct.build(self.name, self.spec)


if __name__ == "__main__":
    unittest.main(verbosity=2)
