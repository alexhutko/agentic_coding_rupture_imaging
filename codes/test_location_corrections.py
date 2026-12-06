"""Check the sign, support, and independence of the map corrections."""

import numpy as np
from compare_location_corrections import local_offsets, training_set
from summarize_location_corrections import width_errors
from compare_location_corrections import geographic


def test_translation_and_local_support():
    apparent = np.array([[0.0, 0.0], [10.0, 0.0], [0.0, 10.0], [10.0, 10.0]])
    offset = np.tile([4.0, -2.0], (4, 1))
    result = local_offsets(apparent, offset, [[5.0, 5.0], [160.0, 0.0]], 50.0)
    np.testing.assert_allclose(result[0], [4.0, -2.0])
    assert np.isnan(result[1]).all()


def test_anomalous_training_earthquake():
    points = np.array(
        [
            [0.0, 0.0],
            [10.0, 0.0],
            [20.0, 0.0],
            [0.0, 10.0],
            [10.0, 10.0],
            [20.0, 10.0],
            [7.0, 7.0],
        ]
    )
    truth = points + [3.0, -3.0]
    truth[-1] += [45.0, -35.0]
    assert training_set(points, truth).tolist() == list(range(6))


def test_withheld_catalog_location_does_not_enter_its_own_prediction():
    center = (35.0, -118.0)
    xy = np.array([[0.0, 0.0], [12.0, 0.0], [-9.0, 0.0], [0.0, 12.0], [0.0, -12.0]])
    app_lat, app_lon = geographic(xy, center)
    true_lat, true_lon = geographic(xy + [4.0, -2.0], center)
    events = [
        dict(event=str(i), apparent_lat=a, apparent_lon=b, catalog_lat=c, catalog_lon=d)
        for i, (a, b, c, d) in enumerate(
            zip(app_lat, app_lon, true_lat, true_lon, strict=True)
        )
    ]
    errors = width_errors(events, center)
    assert errors[0]["error_50_km"] < 0.04
    events[0]["catalog_lat"], events[0]["catalog_lon"] = geographic(
        [44.0, -2.0], center
    )
    rerun = width_errors(events, center)
    assert 39.5 < rerun[0]["error_50_km"] < 40.5
