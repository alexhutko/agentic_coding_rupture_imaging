"""Grades of BP, MUSIC and CS images: stations, array size, clutter and agreement."""

import numpy as np

import bp_metrics
import grades

STATIONS = dict(n_used=100, mean_cc_lo=0.9, az_spread=40.0, dist_spread=40.0, pass2="used", n_no_response=0)
EVENT = dict(mag=8.0, mag_source="given")


def seconds(bp_music=20, music_cs=20, bp_cs=20, clear=30):
    return {("BP", "MUSIC"): bp_music, ("MUSIC", "CS"): music_cs, ("BP", "CS"): bp_cs,
            "BP": clear, "MUSIC": clear, "CS": clear}


def from_bp_alone(clutter=0.1, **stations):
    m = dict(noise=0.01, n_many_peaks=1, edge_burst=False, dur10_reliable=True, clutter=clutter)
    return bp_metrics.quality(m, dict(STATIONS, **stations), EVENT)


def test_stations_and_array_size():
    for n, expected in ((20, "A"), (19, "B"), (12, "B"), (11, "C"), (10, "C"), (9, "D")):
        assert from_bp_alone(n_used=n)[0] == expected
        assert grades.bp_grade(n, 40, 40, 0.1, seconds())[0] == expected
    for degrees, expected in ((15, "A"), (14, "B"), (10, "B"), (9, "C"), (8, "C"), (7, "D")):
        assert from_bp_alone(dist_spread=degrees)[0] == expected
    for degrees, expected in ((15, "A"), (14, "B"), (8, "B"), (7, "C"), (1, "C")):
        assert from_bp_alone(az_spread=degrees)[0] == expected
    assert from_bp_alone(n_used=15, dist_spread=12, az_spread=12)[0] == "D"


def test_cluttered_map_needs_three_methods_that_agree():
    assert from_bp_alone(0.20)[0] == "A"
    assert from_bp_alone(0.21)[0] == "D"
    assert "cluttered map (25%" in from_bp_alone(0.25)[1][0]
    assert grades.bp_grade(50, 40, 40, 0.40, seconds())[0] == "B"
    assert grades.bp_grade(50, 40, 40, 0.40, seconds(bp_cs=5))[0] == "D"
    assert grades.bp_grade(50, 14, 40, 0.40, seconds())[0] == "D"
    assert grades.bp_grade(50, 40, 40, 0.10, seconds(), one_point_fits=False)[0] == "D"


def test_agreement_between_methods():
    assert grades.bp_grade(50, 40, 40, 0.1, seconds(bp_music=4))[0] == "B"
    assert grades.bp_grade(50, 40, 40, 0.1, seconds(bp_music=0))[0] == "D"
    assert grades.music_grade(50, 40, 40, seconds()) == "A"
    assert grades.music_grade(50, 40, 40, seconds(clear=4)) == "C"
    assert grades.cs_grade(50, 40, 40, seconds(music_cs=0)) == "D"
    row = dict(trial="common", isolated="1", source_time_s="3", relative_height="0.5", longitude="0")
    peaks = [dict(row, method="third_root_BP", latitude="0"), dict(row, method="MUSIC", latitude="0.4"),
             dict(row, method="CS", latitude="1.0")]
    found = grades.agreement(peaks)
    assert (found["BP", "MUSIC"], found["BP", "CS"], found["BP"]) == (1, 0, 1)


def test_clutter_is_the_bright_share_of_the_map():
    power = np.zeros((100, 3))
    power[0] = 1.0  # one bright point
    power[1:30] = 0.25  # 29 points above 20% of the maximum
    power[30:] = 0.1
    assert bp_metrics.map_clutter(power) == 0.30
    covered = np.arange(100) < 50
    assert bp_metrics.map_clutter(power, covered) == 0.60
