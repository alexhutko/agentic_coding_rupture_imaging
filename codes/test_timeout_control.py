"""Check the dates, station denominator and distinct-station counts of the archive test."""

from datetime import date, timedelta

from check_download_timeouts import archives_stopped_after_errors, reference_minutes, report
from survey_broadband import archive_root, write_table


def test_archive_hostname_beginning_with_fdsnws():
    service = "https://fdsnws.example.es/fdsnws/dataselect/1/query"
    assert archive_root(service) == "https://fdsnws.example.es"
    assert archive_root("https://example.org/archive/") == "https://example.org/archive"


def test_count_skipped_requests_after_three_archive_errors(tmp_path):
    trial = {"UTC_minute": "2026-11-28T00:00Z", "timeout_multiplier": "1"}
    directory = tmp_path / "comparison_scaled/2026-11-28_0000UTC_1x"
    directory.mkdir(parents=True)
    host = "https://service.earthscope.org"
    retired = "earthscope: three request errors in this event"
    write_table(directory / "requests.tsv", ("provider", "rows", "outcome"),
                [(host, 12, "waveforms"), (host, 96, retired), (host, 48, retired)])
    assert archives_stopped_after_errors(tmp_path, [trial]) == [
        ("2026-11-28T00:00Z", 1, host, 2, 144)
    ]


def test_daily_reference_minutes():
    today = date(2026, 12, 6)
    picks = reference_minutes(today)
    assert picks == reference_minutes(today)
    assert len(set(picks)) == 4
    assert sorted((today - day).days for day, minute in picks) == [14, 14, 21, 21]
    assert all(0 <= minute < 1440 for day, minute in picks)


def test_station_returning_twice_counts_once(tmp_path):
    today = date(2026, 12, 6)
    trials = [
        (today - timedelta(days=days), minute)
        for days in (9, 8, 7)
        for minute in (0, 720)
    ]
    columns = [
        f"{d}T{m // 60:02d}:00Z_{factor}x" for d, m in trials for factor in (1, 2, 3)
    ]
    # A returns at every setting and time. B adds a return only at double.
    write_table(
        tmp_path / "station_returns.tsv",
        ("network", "station", *columns),
        [("XX", "A", *([1] * 18)), ("XX", "B", *([0, 1, 0] * 6))],
    )
    write_table(
        tmp_path / "test_minutes.tsv",
        (
            "UTC_minute",
            "timeout_multiplier",
            "stations_returned",
            "waveform_requests_started",
            "batches_stopped_by_search_budget",
            "HTTP_429",
            "EarthScope_control_verified",
        ),
        [
            (f"{d}T{m // 60:02d}:00Z", factor, 2 if factor == 2 else 1, 1, 0, 0, 1)
            for d, m in trials
            for factor in (1, 2, 3)
        ],
    )
    report(today, reference_minutes(today), tmp_path, trials)
    text = (tmp_path / "README.md").read_text()
    assert "returned 1 more stations than the standard limits (+100.00%)" in text
    assert "returned the same number of stations as the standard limits" in text
    assert "| Standard | 10 s | 20 s | 40 s | 280 s | 1 of 2 | 50.0% |" in text
    assert "before 18 of 18 searches" in text
    assert "What this test does not show" in text
    assert "more stations than double limits in 0 of 6 minutes" in text
    assert "more than 1% additional stations in 6 of 6 minutes" in text
    assert "tripling them in 0 of 6" in text

    from datetime import datetime, timezone
    from resource_monitoring.update_download_timeouts import update_working_decisions

    decisions = tmp_path / "Working_Decisions.md"
    decisions.write_text("# Working decisions\n\n## Earlier decision\n")
    now = datetime(2026, 12, 6, 22, tzinfo=timezone.utc)
    for _ in range(2):
        update_working_decisions(decisions, tmp_path / "station_returns.tsv", trials[-1][0], now)
    assert decisions.read_text().count("Waveform download limits") == 1
    assert "**1, 2 and 1** of 2 expected" in decisions.read_text()
    assert "over 1% more stations in 6 of 6" in decisions.read_text()
    assert decisions.read_text().endswith("## Earlier decision\n")
    update_working_decisions(
        decisions, tmp_path / "station_returns.tsv", trials[-1][0], now,
        record_id=f"{trials[-1][0]}-corrected-roster",
    )
    markers = [line for line in decisions.read_text().splitlines() if line.startswith("<!-- matched")]
    assert markers == [
        f"<!-- matched-timeouts {trials[-1][0]}-corrected-roster -->",
        f"<!-- matched-timeouts {trials[-1][0]} -->",
    ]
