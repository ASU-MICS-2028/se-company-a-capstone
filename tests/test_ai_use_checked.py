"""Every AI-use row in changes/ says what a person checked (AGENTS.md)."""
import pathlib
import re
import unittest

CHANGES = pathlib.Path(__file__).resolve().parent.parent / "changes"
UNCHECKED = re.compile(r"\|\s*not yet checked\s*\|\s*$", re.IGNORECASE)


class AiUseChecked(unittest.TestCase):
    def test_no_row_says_not_yet_checked(self):
        bad = [
            f"{p.name}:{i}"
            for p in sorted(CHANGES.glob("*.md"))
            if p.name != "TEMPLATE.md"
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
            if UNCHECKED.search(line)
        ]
        self.assertEqual(bad, [], "Ask the person what they checked and write it in: " + ", ".join(bad))

    def test_pattern(self):
        self.assertTrue(UNCHECKED.search("| x | Claude Code | wrote it | not yet checked |"))
        self.assertFalse(UNCHECKED.search("the values are not yet checked against [1]."))


if __name__ == "__main__":
    unittest.main()
