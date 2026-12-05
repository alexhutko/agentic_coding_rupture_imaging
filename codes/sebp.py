"""Apply station slowness corrections to a differential P travel-time table.

The table follows the UCLA SEBP workshop. Its north and east coordinates
are measured from each candidate source toward the calibration center in km.
The fitted residual is subtracted from the 1-D travel time. Only differential
times across the array are observed; retain the 1-D array mean as the clock.
"""

import csv
from importlib.resources import files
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


EUROPEAN_TRANSFERS = {
    ("2015_04_25_M7.8_Bharatpur_Nepal_us20002926", "EU_az315"): "Gorkha",
    ("2024_01_01_M7.5_Noto_Peninsula_Japan_us6000m0xl", "EU_az325"): "Noto",
}


def tested_table(event, array, stations, band, directory, model="iasp91", *, allow_transfer=True):
    """Choose a calibration checked against withheld epicenters for this array.

    Use nearby earthquakes recorded on the mainshock stations. Two European studies
    also provide apparent BP locations for a transfer test. Every accepted mainshock
    channel must have coefficients. An array without coverage retains its full
    station roster and the original travel times.
    """
    if model != "iasp91":
        return None, f"No travel-time calibration for {model}"
    folder = Path(directory) / event / array
    candidates = []
    if (folder / "sebp.tsv").is_file():
        measured_band = tuple(map(float, (folder / "band.tsv").read_text().split()))
        if np.allclose(band, measured_band):
            candidates.append((folder / "sebp.tsv", folder / "withheld.tsv", "Calibration earthquakes"))
    study = EUROPEAN_TRANSFERS.get((event, array))
    if allow_transfer and study and np.allclose(band, (0.25, 1.0)):
        root = Path(__file__).resolve().parents[1] / "validation/sebp"
        if not root.is_dir():
            root = Path(str(files("rupture_imaging_calibrations")))
        candidates.append((root / f"{study}_Europe_transfer_SEBP.tsv",
                           root / f"{study}_Europe_withheld.tsv", "Published European BP picks"))
    reason = "No tested correction for this event, array and band"
    assessment = folder.parent / "assessment.tsv"
    if assessment.is_file():
        with assessment.open() as stream:
            previous = next((r["assessment"] for r in csv.DictReader(stream, delimiter="\t")
                             if r["array_or_aftershock"] == array), "")
        if previous and not previous.startswith(("Published European BP picks,", "Aftershock waveforms,", "Calibration earthquakes,")):
            reason = previous
    # A location test in the catalog passband cannot validate a different band.
    tested_band = folder / "measurement_band.tsv"
    if tested_band.is_file():
        with tested_band.open() as stream:
            measured = next(csv.DictReader(stream, delimiter="\t"))
        measured_band = (float(measured["low_Hz"]), float(measured["high_Hz"]))
        if not np.allclose(band, measured_band):
            reason = (f"Nearby earthquakes were evaluated at {measured_band[0]:g}–{measured_band[1]:g} Hz. "
                      f"No tested correction at {band[0]:g}–{band[1]:g} Hz")
    for table, holdouts, source in candidates:
        with holdouts.open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        before = np.array([float(r["uncorrected_offset_km"]) for r in rows])
        after = np.array([float(r["withheld_corrected_offset_km"]) for r in rows])
        if (len(rows) < 4 or len({r["withheld_event"] for r in rows}) != len(rows)
                or not np.all(np.isfinite([before, after])) or min(before.min(), after.min()) < 0
                or any(int(r["search_boundary"]) for r in rows)
                or np.median(after) >= np.median(before) or sum(after < before) <= len(rows)/2):
            reason = "Withheld locations do not establish an improvement"
            continue
        with table.open() as stream:
            coverage = {r["station"] for r in csv.DictReader(stream, delimiter="\t")
                        if r["event_id"] == event and r["array"] == array}
        if not set(stations) <= coverage:
            reason = f"Aftershock coefficients cover {len(set(stations) & coverage)} of {len(stations)} stations"
            continue
        coefficients(table, event, array, stations)
        return str(table.resolve()), (f"{source}, {len(rows)} withheld locations, median error "
                                      f"{np.median(before):.1f} to {np.median(after):.1f} km")
    return None, reason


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
