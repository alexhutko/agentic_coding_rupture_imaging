"""Regression checks for the cut-off station legend, map zoom and first-P window."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from bp_align import p_correlation_window
from comparison_figures import track_bounds
from station_maps import StationMap, compact_key
from rupture_velocity import slope
from review_array_tracks import weighted_median_position


def test_regional_projection_and_wrapped_legend_fit_a_narrow_page():
    fig, ax = plt.subplots(figsize=(5.8, 4.8))
    geo = StationMap(ax, [178.0, -175.0, 175.0], [54.0, 57.0, 52.0])
    xy = geo.xy([178.0, -175.0, 175.0], [54.0, 57.0, 52.0])
    assert ax.get_aspect() == 1 and ax.get_adjustable() == "box"
    assert np.ptp(xy[0]) < 1200
    handles = [
        Line2D([], [], marker="^", label=f"{name} (azimuth 305°) (N=105)")
        for name in ("Europe", "North America", "Australia", "Alaska", "West Asia")
    ]
    compact_key(fig, handles)
    box = fig.legends[0].get_window_extent(fig.canvas.get_renderer())
    assert box.x0 >= 0 and box.x1 <= fig.bbox.width
    plt.close(fig)


def test_movie_zoom_includes_distant_tracks_and_never_expands_original_grid():
    ev = dict(lon=180.0, lat=10.0)
    grid = dict(lon_vec=np.linspace(174, 186, 121), lat_vec=np.linspace(4, 16, 121))
    limits = track_bounds(ev, grid, ([181, 183], [10.0, 10.5]), 0.5)
    assert limits[0][0] < 180 < 183 < limits[0][1] < 185
    assert limits[1][0] < 10 < 10.5 < limits[1][1] < 12
    wrapped = track_bounds(ev, grid, ([-179, -177], [10.0, 10.5]), 0.5)
    assert np.allclose(wrapped, limits)
    full = track_bounds(ev, grid, ([185.9], [4.1]), 0.5)
    assert np.allclose(full[0], (173.95, 186.05))
    assert np.allclose(full[1], (3.95, 16.05))


def test_late_onset_and_noise_in_first_ten_seconds():
    assert p_correlation_window(5)[0] <= 0
    t = np.arange(35)
    d = 2.5 * t + 6.0
    d[:11] = 400
    assert np.isclose(slope(t, d)[0], 2.5)
    assert slope(t[:12], d[:12]) is None


def test_two_equal_array_locations_have_their_midpoint():
    points = np.array([[0.0, 0.0], [20.0, 10.0]])
    assert np.allclose(weighted_median_position(points, [1.0, 1.0]), [10.0, 5.0])


def test_wphase_update_preserves_earlier_windows(tmp_path):
    import csv
    from wphase_magnitude import rows_for_event

    # No raw records is a legitimate historical outcome, including on a later update.
    event = dict(
        event_name="test",
        depth_km=10,
        mag=7,
        mag_type="mww",
        utc="2020-01-01T00:00:00Z",
        lat=10,
        lon=20,
    )
    out = tmp_path / "results"
    for minutes in (45, 20, 30, 20):
        rows_for_event(event, [tmp_path / "raw"], tmp_path / "Greens", out, [minutes])
    with (out / "magnitudes.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert [r["minutes"] for r in rows] == ["20", "30", "45"]
    assert all(r["status"] == "insufficient records" for r in rows)


def test_fixed_roster_restores_p_shifts_for_a_root_comparison(tmp_path):
    from compare_bp_roots import frozen_p_selection

    roster = tmp_path / "catalog.tsv"
    roster.write_text(
        "trial\tstation\taligned_P_shift_s\tfirst_P_CCC\tpolarity\n"
        "common\tAA.A\t-0.1234\t0.73\t-1\n"
    )
    keep, shifts, ccc = frozen_p_selection(
        roster, np.array(["BB.B", "AA.A"]), np.zeros(2), [1, -1], np.zeros(2)
    )
    assert keep.tolist() == [False, True]
    assert shifts[1] == -0.1234 and ccc[1] == 0.73

def test_frozen_selection_reads_its_original_correlation_window(tmp_path):
    from compare_bp_roots import published_correlation_window

    station_table = tmp_path / "Wharton_EU_stations.tsv"
    assert published_correlation_window(station_table) is None
    settings = tmp_path / "Wharton_EU_settings.tsv"
    settings.write_text("quantity\tvalue\nfirst_P_CCC_window_s\t0.9 8.7\n"
                        "record_section_CCC_window_s\t0 8.7\n")
    assert published_correlation_window(station_table) == (0.9, 8.7)

def test_antarctic_array_keeps_distances_from_the_pole():
    from station_maps import StationMap

    fig, ax = plt.subplots()
    lon = np.array([-135, -45, 45, 135], dtype=float)
    lat = np.array([-68, -68, -68, -68], dtype=float)
    geo = StationMap(ax, lon, lat)
    x, y = geo.xy(lon, lat)
    xp, yp = geo.xy(0, -90)
    radii = np.hypot(x - xp, y - yp)
    assert np.ptp(radii) < 0.01 and np.all((2400 < radii) & (radii < 2500))
    assert np.isclose(np.ptp(x), np.ptp(y))
    plt.close(fig)


def test_magnitude_heading_starts_largest_first_and_then_reverses(tmp_path):
    from catalog_tables import sortable_catalog
    catalog = tmp_path / "catalog"
    columns = (("date", "Date"), ("earthquake", "Earthquake"), ("magnitude", "Mag"))
    records = [(("2001", "First", 7.1), "one.md"), (("2002", "Second", 8.8), "two.md")]
    sortable_catalog(catalog, ["# Earthquakes", ""], columns, records)
    assert "[Mag](sort/magnitude-desc.md)" in (catalog/"README.md").read_text()
    page = (catalog/"sort/magnitude-desc.md").read_text()
    assert "[Mag](magnitude-asc.md)" in page
    assert page.index("[Second]") < page.index("[First]")
