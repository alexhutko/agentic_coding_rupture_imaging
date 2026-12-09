"""Which finished searches go back in the queue for another download pass."""

from run_catalog import needs_acquisition


def receipt(folder, **fields):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "acquisition.tsv").write_text(
        "field\tvalue\n" + "".join(f"{k}\t{v}\n" for k, v in fields.items())
    )
    return folder


def test_resume_only_old_searches_that_ran_out_of_time(tmp_path):
    assert needs_acquisition(tmp_path / "new")
    assert needs_acquisition(receipt(tmp_path / "a", search_version=4,
                                     download_stop="event acquisition budget reached"))
    # The earlier 60 s no-data clock also ran while waiting behind other earthquakes.
    assert needs_acquisition(receipt(tmp_path / "s", search_version=4,
                                     download_stop="no data from any center for 60 s"))
    assert not needs_acquisition(receipt(tmp_path / "b", search_version=4,
                                         download_stop="available routes exhausted"))
    # The current rules already repeated passes until they stopped adding stations.
    assert not needs_acquisition(receipt(tmp_path / "c", search_version=5,
                                         download_stop="event acquisition budget reached",
                                         coverage="time budget reached"))
