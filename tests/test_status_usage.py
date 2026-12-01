"""Check reporter accounting on active and quiet intervals without private session data."""
import json
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "monitor"))
import update


class UsageReportTest(unittest.TestCase):
    def test_cost_tracks_unique_project_responses_and_stays_flat_when_idle(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            db_dir = home / ".codex"
            db_dir.mkdir()
            rollout = home / "usage.jsonl"
            with closing(sqlite3.connect(db_dir / "state_5.sqlite")) as db:
                db.execute("CREATE TABLE threads(id, rollout_path, cwd, created_at)")
                db.execute("INSERT INTO threads VALUES(?, ?, ?, ?)", ("project", str(rollout), str(home), 0))
                db.commit()

            def record(sec, kind, **data):
                return json.dumps({"timestamp": f"1970-01-01T00:00:{sec:02d}Z", "type": "event_msg",
                                   "payload": {"type": kind, **data}}, separators=(",", ":"))

            def response(sec, ident, thread="project"):
                return record(sec, "token_usage_record", response_id=ident, thread_id=thread,
                              usage={"input_tokens": 1000, "cached_input_tokens": 0, "output_tokens": 100})

            rollout.write_text("\n".join([
                record(1, "thread_settings_applied", thread_settings={"model": "gpt-6.2-astra"}),
                response(10, "first"), response(10, "first"), response(11, "unrelated", "another"),
                response(30, "second"),
            ]) + "\n")
            state = {"planning_thread": "project", "tracking_since_epoch": 0}
            with patch.object(update, "HOME", home):
                cost, _, warnings, last, count, delta = update.estimate_usage(state, 10, 20)
                self.assertEqual((warnings, last, count, delta), ([], 10, 0, 0))
                self.assertAlmostEqual(cost, .012)
                cost, _, warnings, last, count, delta = update.estimate_usage(state, 20, 30)
                self.assertEqual((warnings, last, count), ([], 30, 1))
                self.assertAlmostEqual(cost, .024)
                self.assertAlmostEqual(delta, .012)
