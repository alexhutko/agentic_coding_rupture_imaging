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

    def test_project_document_index_pairs_markdown_with_existing_pdfs(self):
        repo = Path(__file__).resolve().parents[1]
        index = (repo / "README.md").read_text().split("## Project documents", 1)[1]
        pairs = re.findall(r"\[Markdown\]\(([^)]+)\) \| \[PDF\]\(([^)]+)\)", index)
        expected = {"README", "STATUS", "STATUS_detailed", "README_prompt", "USAGE_CAP", "metaprompt",
                    "AGENTS", "REFERENCES", "Current_sticking_points", "DECISIONS", "Project_iteration", "TILLICUM"}
        self.assertEqual({Path(md).stem for md, _ in pairs}, expected)
        for md, pdf in pairs:
            self.assertTrue((repo / md).is_file(), md)
            self.assertTrue((repo / pdf).is_file(), pdf)
            self.assertEqual(Path(pdf).stem, Path(md).stem)

    def test_a_job_counts_with_its_measured_cpus_after_its_first_minute(self):
        import time
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from resource_monitoring import resources

        with TemporaryDirectory() as tmp, patch.object(resources, "GROUP", Path(tmp)), \
                patch.object(resources, "STATE", Path(tmp)):
            now = time.time()
            jobs = [dict(unit="old", cpus=26, started=now - 900), dict(unit="new", cpus=8, started=now - 5)]
            for job in jobs:
                (Path(tmp) / job["unit"]).mkdir()

            def used(unit, seconds):
                (Path(tmp) / unit / "cpu.stat").write_text(f"usage_usec {int(seconds * 1e6)}\n")

            used("old", 1000)
            used("new", 0)
            # Nothing measured yet: both count with what they asked for.
            self.assertEqual(resources.expected_cpus(jobs), 34)
            # 40 s later the first job has used 400 CPU seconds, so it runs on 10 CPUs.
            used("old", 1400)
            used("new", 40)
            with patch.object(resources.time, "time", return_value=now + 40):
                self.assertAlmostEqual(resources.expected_cpus(jobs), 18, places=1)
            # A job never counts for more than it asked for, and idle CPUs do not count.
            used("old", 1400)
            with patch.object(resources.time, "time", return_value=now + 120):
                self.assertLess(resources.expected_cpus(jobs), 8 + 6)

    def test_reserved_cpus_count_once_at_the_effective_worker_priority(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from resource_monitoring import resources

        with TemporaryDirectory() as tmp, patch.object(resources, "GROUP", Path(tmp)):
            jobs = []
            for scope, cpus, tids, launch in [
                ("catalog", 5, "1 2", 0), ("mixed", 3, "2 3", 10),
                ("normal", 1, "4", 0), ("starting", 2, "", 12),
                ("exiting", 1, "5", None),
            ]:
                directory = Path(tmp) / scope
                directory.mkdir()
                (directory / "cgroup.threads").write_text(tids)
                jobs.append(dict(unit=scope, cpus=cpus, launch_nice=launch))
            def priority(which, tid):
                if tid == 5:
                    raise ProcessLookupError
                return {1: 10, 2: 12, 3: 0, 4: -1}[tid]
            with patch.object(resources.os, "getpriority", priority):
                self.assertEqual(resources.cpu_allocation_by_nice(jobs),
                                 {"nice": 7, "non-nice": 4, "unknown": 1})
            self.assertEqual(resources.cpu_allocation_by_nice([]),
                             {"nice": 0, "non-nice": 0, "unknown": 0})

    def test_automatic_reports_follow_the_clock_after_a_manual_refresh(self):
        from resource_monitoring.status import scheduled_report_due

        hour = 1_800_000
        manual = hour + 111  # 01:51 past the hour
        marks = [minute for minute in range(2, 61)
                 if scheduled_report_due(hour + 60 * minute, manual)]
        self.assertEqual(marks, [10, 20, 30, 40, 50, 60])
        self.assertFalse(scheduled_report_due(hour + 601, hour + 600))
        self.assertFalse(scheduled_report_due(hour + 600, hour + 720))

    def test_uncommitted_landing_edit_does_not_hold_the_handoff(self):
        from resource_monitoring.status import LIVE_PATHS, publishable_reports

        original = "Title\n<!-- live -->old status<!-- /live -->\nMethods"
        updated = original.replace("old status", "new status")
        self.assertEqual(publishable_reports(original, updated), LIVE_PATHS)
        paths = publishable_reports(original, updated + " under review")
        self.assertIn("README_prompt.md", paths)
        self.assertIn("pdfs/README_prompt.pdf", paths)
        self.assertNotIn("README.md", paths)
        self.assertNotIn("pdfs/README.pdf", paths)

    def test_wrapped_copy_preserves_long_station_rows_in_raw_table(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from resource_monitoring import print_docs

        with TemporaryDirectory() as td:
            root = Path(td)
            source = root / "stations_EU.txt"
            line = "EU TEST -- HHZ " + " ".join(str(n) for n in range(100))
            source.write_text(line + "\n")
            with patch.object(print_docs, "REPO", root):
                print_docs.wrapped_markdown(source)
            copy = source.with_suffix(".md").read_text()
            display = copy.split("```text\n", 1)[1].split("```")[0]
            self.assertLessEqual(max(map(len, display.splitlines())), 88)
            self.assertEqual(display.split(), line.split())
            self.assertEqual(source.read_text(), line + "\n")
            source.write_text("New station count: 40\n")
            with patch.object(print_docs, "REPO", root):
                print_docs.wrapped_markdown(source)
            self.assertIn("New station count: 40", source.with_suffix(".md").read_text())
            self.assertNotIn("EU TEST", source.with_suffix(".md").read_text())
