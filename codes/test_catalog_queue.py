"""Check per-event admission on the shared host without starting scientific jobs."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from resource_monitoring import catalog_queue as queue


class CatalogQueueTests(unittest.TestCase):
    def test_headroom_can_admit_more_than_fourteen_and_retry_a_lost_slot(self):
        with TemporaryDirectory() as folder:
            cache = Path(folder)
            rows = [{"event_name": "case" + str(i), "mag": "7.1"} for i in range(20)]
            for row in rows:
                path = cache / row["event_name"]
                path.mkdir()
                (path / "acquisition.tsv").touch()
            seen = []
            batches = []
            children = []

            def launch(command):
                name = command[command.index("--event") + 1]
                child = Mock()
                child.poll.return_value = (
                    os.EX_TEMPFAIL if name == "case0" and name not in seen else 0
                )
                seen.append(name)
                children.append(child)
                return child

            def sleep(seconds):
                if seconds == 5:
                    batches.append(len(seen))

            with (
                patch.object(queue, "reading"),
                patch.object(queue.time, "sleep", side_effect=sleep),
                patch.object(queue, "headroom", return_value=(25, 120e9)),
                patch.object(queue, "caps"),
                patch.object(
                    queue,
                    "active_reservations",
                    return_value=[{"cpus": 4, "reserved_memory": 12e9}],
                ),
                patch.object(queue, "expected_cpus", return_value=4),
                patch.object(queue.subprocess, "Popen", side_effect=launch),
            ):
                self.assertTrue(queue.run_ready_events(rows, cache, 50, 1, False))
            self.assertEqual(batches[0], 18)
            self.assertEqual(len(seen), 21)
            self.assertEqual(seen.count("case0"), 2)
            self.assertEqual(sum(c.poll.called for c in children), 21)

    def test_spare_cpus_go_to_ready_events_only_within_ram(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [{"event_name": s, "mag": "7.8"} for s in ["one", "two"]]
            for row in rows:
                d = root / row["event_name"]
                d.mkdir()
                (d / "acquisition.tsv").touch()
            with (
                patch.object(queue, "reading"),
                patch.object(queue.time, "sleep"),
                patch.object(queue, "headroom", return_value=(12, 36e9)),
                patch.object(queue, "caps"),
                patch.object(queue, "active_reservations", return_value=[]),
                patch.object(queue, "expected_cpus", return_value=0),
                patch.object(queue.subprocess, "Popen") as launch,
            ):
                launch.side_effect = lambda *args: Mock(poll=Mock(return_value=0))
                self.assertTrue(
                    queue.run_ready_events(rows, root, 50, 1, False, adaptive=True)
                )
            commands = [call.args[0] for call in launch.call_args_list]
            self.assertEqual(
                [cmd[cmd.index("--cpus-per-event") + 1] for cmd in commands], ["4", "2"]
            )

    def test_event_without_acquisition_is_left_for_the_collector(self):
        with (
            TemporaryDirectory() as folder,
            patch.object(queue.subprocess, "Popen") as start,
        ):
            self.assertFalse(
                queue.run_ready_events(
                    [{"event_name": "missing", "mag": "7.8"}],
                    Path(folder),
                    50,
                    1,
                    False,
                )
            )
            start.assert_not_called()
