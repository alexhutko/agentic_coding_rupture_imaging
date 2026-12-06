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
