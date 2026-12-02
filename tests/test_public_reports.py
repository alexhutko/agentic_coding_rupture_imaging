"""Preserve the four reading levels requested for the published operating report."""

from pathlib import Path
import re
import unittest


class ReportTests(unittest.TestCase):
    def test_first_level_is_operating_summary_and_each_level_expands(self):
        repo = Path(__file__).resolve().parents[1]
        simple = (repo / "STATUS.txt").read_text().strip()
        report = (repo / "STATUS_detailed.txt").read_text()
        parts = re.split(r"(?m)^([1-4]\. [^\n]+)\n\n", report)
        levels = [s.strip() for s in parts[2::2]]
        self.assertEqual(len(levels), 4)
        self.assertEqual(levels[0], simple)
        self.assertIn("Phase ", simple)
        self.assertIn("Catalog ", simple)
        for first, second in zip(levels, levels[1:]):
            self.assertGreater(len(second.split()), len(first.split()))
            self.assertGreater(len(second.splitlines()), len(first.splitlines()))
