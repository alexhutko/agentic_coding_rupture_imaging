"""Apply station slowness corrections to a differential P travel-time table.

The table follows the UCLA SEBP workshop. Its north and east coordinates
are measured from each candidate source toward the calibration center in km.
The fitted residual is subtracted from the 1-D travel time. Only differential
times across the array are observed; retain the 1-D array mean as the clock.
"""

import csv
from pathlib import Path

import numpy as np

COLUMNS = (
    "event_id",
    "array",
    "station",
    "center_lat_deg",
    "center_lon_deg",
    "offset_s",
    "north_s_per_km",
    "east_s_per_km",
)


def offsets(lat, lon, center_lat, center_lon):
    north = 111.195 * (center_lat - np.asarray(lat))
    dlon = (center_lon - np.asarray(lon) + 180.0) % 360.0 - 180.0
    east = 111.195 * dlon * np.cos(np.radians((center_lat + np.asarray(lat)) / 2))
    return north, east


def coefficients(path, event_id, array, stations):
    """Match by event, array and channel ID, independent of the file's row order."""
    with Path(path).open() as f:
        reader = csv.DictReader(f, delimiter="\t")
        if not set(COLUMNS).issubset(reader.fieldnames or []):
            raise ValueError("Missing SEBP columns: " + ", ".join(COLUMNS))
        rows = [r for r in reader if r["event_id"] == event_id and r["array"] == array]
    available = {r["station"]: r for r in rows}
    if len(rows) != len(available):
        raise ValueError("Duplicate station in SEBP table")
    missing = set(stations).difference(available)
    if missing:
        raise ValueError(
            f"SEBP table for {event_id}/{array} misses " + ", ".join(sorted(missing)[:6])
        )
    table = np.array([[float(available[s][k]) for k in COLUMNS[3:]] for s in stations])
    if not np.isfinite(table).all() or not np.all(table[:, :2] == table[0, :2]):
        raise ValueError("SEBP coefficients must be finite and share one calibration center")
    return table[0, :2], table[:, 2:]


def correct(delays, lat, lon, center, coeff):
    """Return corrected times in place. Row means are preserved on the retained array."""
    north, east = offsets(lat, lon, *center)
    for first in range(0, len(delays), 512):
        block = slice(first, first + 512)
        residual = coeff[:, 0] + north[block, None] * coeff[:, 1] + east[block, None] * coeff[:, 2]
        delays[block] -= residual - residual.mean(axis=1, keepdims=True)
    return delays


def apply_table(delays, lat, lon, ev, array, ids, path):
    """Correct the grid and report the modeled station delays at the hypocenter for the ARF."""
    if not path:
        return np.zeros(len(ids))
    center, coeff = coefficients(path, ev["id"], array, ids)
    return apply_coefficients(delays, lat, lon, ev, center, coeff)


def apply_coefficients(delays, lat, lon, ev, center, coeff):
    """Apply the same station corrections to the observed scan and point source."""
    correct(delays, lat, lon, center, coeff)
    return correct(
        np.zeros((1, len(coeff))), np.array([ev["lat"]]), np.array([ev["lon"]]), center, coeff
    )[0]
