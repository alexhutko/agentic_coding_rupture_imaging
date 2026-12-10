"""Download statistics come from the receipts, with waits and missing logs stated."""

from download_statistics import covered, insert, section

REQUESTS = "acquisition_pass started_utc finished_utc center service channels bytes".split()


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join("\t".join(map(str, r)) for r in rows) + "\n")


def event(root, version=5, usable=3, requests=True, **extra):
    folder = root / "quake"
    receipt = dict(search_version=version, utc="2026-12-09T10:00:00+00:00", wanted=10, usable_stations=usable,
                   coverage="search complete", **extra)
    if version >= 5:
        receipt |= dict(passes=2, received=2, in_cache=1, no_data=5, provider_error=1, not_requested_center_closed=1,
                        not_requested_time_budget=0, cut_off_at_time_limit=0, event_elapsed_s=100)
    write(folder / "acquisition.tsv", [("field", "value"), *receipt.items()])
    write(folder / "selected_channels.tsv", [
        "net sta loc cha lat lon provider".split(),
        ("IU", "AAA", "00", "BHZ", 0, 0, "https://service.earthscope.org"),
        ("IV", "BBB", "--", "HHZ", 0, 0, "https://service.earthscope.org"),
        ("XX", "CCC", "--", "HHZ", 0, 0, "https://service.earthscope.org")])
    (folder / "waveforms").mkdir(exist_ok=True)
    # BBB has a blank location code and arrived from INGV, not from the center first listed.
    (folder / "waveforms/index.txt").write_text(
        "IU.AAA.00.BHZ t1 t2 ok https://service.earthscope.org\n"
        "IV.BBB..HHZ t1 t2 error https://service.earthscope.org\n"
        "IV.BBB..HHZ t1 t2 ok https://webservices.ingv.it\n")
    if requests:
        t = "2026-12-09T09:%s+00:00"
        write(folder / "download_requests.tsv", [
            REQUESTS,
            (1, t % "00:00", t % "00:10", "earthscope", "waveform", 2, 2_000_000),
            (1, t % "00:05", t % "00:35", "webservices.ingv.it", "waveform", 1, 1_000_000),
            (1, t % "01:00", t % "01:02", "earthscope", "control", 1, 500)])
    return section("quake", 2, "2026-12-06T00:00:00+00:00", root)


def test_overlapping_requests_are_counted_once():
    assert covered([(0, 10), (5, 35), (60, 62)]) == 37


def test_counts_sources_and_times(tmp_path):
    text = event(tmp_path)
    assert "| From EarthScope | 1 (50.0%) |" in text
    assert "| From other data centers | 1 (50.0%), 1 center |" in text
    assert "| Data center not recorded | 1 |" in text
    assert "37 s while data centers were working on requests; 1 min 40 s including time spent waiting for other earthquakes" in text
    assert "| Data center that took longest | INGV, 30 s |" in text
    assert "| INGV | 1 | 50.0% | 1 | 30 s | 1 MB |" in text
    assert "| Data received | 3 MB |" in text


def test_page_says_when_images_predate_the_download(tmp_path):
    assert "made on December 6, 2026, before this download" in event(tmp_path)


def test_searches_without_request_logs_report_no_time(tmp_path):
    text = event(tmp_path, version=3, requests=False)
    assert "| Download time | Not recorded for this search |" in text
    assert "Data center that took longest" not in text
    assert "Never requested" not in text


def test_failed_later_search_does_not_lend_its_times_to_older_records(tmp_path):
    text = event(tmp_path, version=4, usable=0)
    assert "did not replace these records" in text
    assert "| Download time | Not recorded for this search |" in text


def test_section_is_replaced_in_place():
    page = "# Title\n\nOrigin\n\n![Stations retained by each array](a.png)\n\nCaption\n\n## Europe\n"
    first = insert(page, "<!-- download statistics -->\none\n<!-- end download statistics -->")
    assert first.index("Caption") < first.index("one") < first.index("## Europe")
    second = insert(first, "<!-- download statistics -->\ntwo\n<!-- end download statistics -->")
    assert second == first.replace("one", "two")
