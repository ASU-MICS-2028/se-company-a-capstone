"""Checks scripts/ai_declaration.py against a throwaway changes/ folder. Run: python3 -m unittest discover -s tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ai_declaration as ad  # noqa: E402

WITH_CHECK = """---
title: Board | queue
date: 2026-12-01
owner: Kobina
issue: "#10"
ai_used: yes
---

# Board

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Screen | Claude Code (Opus) | Wrote it | Kobina ran it |
| Tests | Claude Code subagent | Wrote tests | Not yet checked |
| Docs | Claude Code | Wrote docs | Draft by Claude Code, not yet confirmed by Eric: I read it |

## How to check it

Run it.
"""

NO_CHECK = """---
title: Logo
date: 2026-11-15
owner: Liza Aikins
ai_used: yes
---

## AI use

| Part | Tool | What the AI did |
|---|---|---|
| Glyph | OpenAI image generation | Drew a draft |
"""

NO_AI = "---\ntitle: Notes\ndate: 2026-11-14\nowner: Eric Sunu\nai_used: no\n---\n\n## AI use\n\nNone.\n"
NO_TABLE = "---\ntitle: Says yes, no table\ndate: 2026-11-16\nowner: Joseph\nai_used: yes\n---\nbody\n"


class AiDeclarationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "changes").mkdir()
        for name, text in {"2026-12-01-board.md": WITH_CHECK, "2026-11-15-logo.md": NO_CHECK,
                           "2026-11-14-notes.md": NO_AI, "2026-11-16-x.md": NO_TABLE,
                           "TEMPLATE.md": "---\ntitle: <t>\nai_used: <yes | no>\n---\n", "index.md": "x"}.items():
            (self.root / "changes" / name).write_text(text, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_rows_keep_escaped_pipes_and_find_the_check_column(self):
        rows = ad.ai_rows(WITH_CHECK)
        self.assertEqual([r["checked"] for r in rows], ["Kobina ran it", "Not yet checked", "Draft by Claude Code, not yet confirmed by Eric: I read it"])
        self.assertEqual(ad.ai_rows(NO_CHECK)[0]["checked"], None)
        self.assertEqual(ad.split_row(r"| a \| b | c |"), [r"a \| b", "c"])

    def test_totals_are_honest_about_missing_checks(self):
        text = ad.render(ad.collect(self.root))
        self.assertIn("Change files: **4**. With `ai_used: yes`: **3**.", text)  # template and index skipped
        self.assertIn("Rows in their AI-use tables: **4**.", text)
        self.assertIn("no \"what a person checked\" column: **1**.", text)  # the logo
        self.assertIn("or confirmed, or is empty: **2**.", text)  # a first-person check drafted by AI is not a check
        self.assertIn("with no AI-use table: **1**.", text)
        self.assertIn("| Claude Code (Anthropic) | 3 |", text)  # two spellings grouped
        self.assertIn("| Kobina Opei Jr. | 1 |", text)  # first name mapped to full name
        self.assertIn("| Joseph Etse | 1 |", text)
        self.assertNotIn("Notes", text)  # ai_used: no is left out
        self.assertIn("[Board \\| queue](../../changes/2026-12-01-board.md)", text)
        self.assertIn("| not recorded |", text)

    def test_check_fails_until_written_then_passes_and_never_writes(self):
        self.assertEqual(ad.main(check=True, root=self.root), 1)
        self.assertFalse((self.root / ad.OUT).exists())
        self.assertEqual(ad.main(check=False, root=self.root), 0)
        self.assertEqual(ad.main(check=True, root=self.root), 0)
        (self.root / "changes" / "2026-12-02-new.md").write_text(NO_CHECK.replace("Logo", "New"), encoding="utf-8")
        self.assertEqual(ad.main(check=True, root=self.root), 1)  # a new change file makes the log stale

    def test_a_file_without_front_matter_is_skipped(self):
        (self.root / "changes" / "stray.md").write_text("no front matter", encoding="utf-8")
        self.assertIn("Change files: **4**", ad.render(ad.collect(self.root)))


if __name__ == "__main__":
    unittest.main()
