"""Which finished searches go back in the queue for another download pass."""

from run_catalog import forget_auspass_no_data, needs_acquisition


def receipt(folder, **fields):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "acquisition.tsv").write_text(
        "field\tvalue\n" + "".join(f"{k}\t{v}\n" for k, v in fields.items())
    )
    return folder


def test_repeat_searches_that_failed_or_left_stations_unanswered(tmp_path):
    assert needs_acquisition(tmp_path / "new")
    for version in (2, 4, 5):
        for coverage in ("time budget reached", "provider failures outstanding"):
            assert needs_acquisition(receipt(tmp_path / f"{version}{coverage[:4]}",
                                             search_version=version, coverage=coverage))
        assert not needs_acquisition(receipt(tmp_path / f"{version}done",
                                             search_version=version, coverage="search complete"))
    # The current rules already repeated passes until they stopped helping.
    assert not needs_acquisition(receipt(tmp_path / "c", search_version=6,
                                         coverage="provider failures outstanding"))
    # EarthScope did not answer the check, so no station was requested.
    assert needs_acquisition(receipt(tmp_path / "f", search_version=6, coverage="acquisition failed"))
    # A data center reached its download limit (HTTP 429): ask it again in a later run.
    assert needs_acquisition(receipt(tmp_path / "l", search_version=6, limit_reached_at="earthscope",
                                     coverage="provider failures outstanding"))
    assert not needs_acquisition(receipt(tmp_path / "d", search_version=6, limit_reached_at="earthscope",
                                         coverage="search complete"))


def test_only_auspass_no_data_is_forgotten(tmp_path):
    (tmp_path / "waveforms").mkdir()
    index = tmp_path / "waveforms/index.txt"
    keep = ("X.A..BHZ 1 2 nodata https://service.earthscope.org\n"
            "X.B..BHZ 1 2 ok https://auspass.edu.au continuous-P\n")
    index.write_text(keep + "X.C..BHZ 1 2 nodata https://auspass.edu.au\n")
    assert forget_auspass_no_data(tmp_path) == 1
    assert index.read_text() == keep
