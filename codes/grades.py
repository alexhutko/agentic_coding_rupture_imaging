"""Grades A to D for BP, MUSIC and CS images of one array. Grade D is left out of the catalog.

Every image starts at A and loses letters. The rules and the tests behind them are
described in guides/grades.md. The limits are the investigator's of December 10, 2026.
"""

import csv
from pathlib import Path

import numpy as np

LETTERS = "ABCD"
COMBINE = "A"  # only arrays with this grade take part when several arrays are combined
AGREE_KM = 50.0  # two methods agree when their sources are this close in the same second
CLUTTER = 0.20  # share of the BP map brighter than 20% of its maximum


def letter(lost, left_out=False):
    return "D" if left_out else LETTERS[min(3, lost)]


def array_shape(stations, distance_range, azimuth_range):
    """Letters lost for the number of stations and the size of the array: (lost, left out, reasons).

    Distance matters more than azimuth: stations at one distance cannot tell a change
    of position from a change of time. A narrow range of azimuth alone is never a D.
    """
    lost, left_out, reasons = 0, False, []
    if stations < 20:
        lost += 2 if stations < 12 else 1
        left_out = stations < 10
        reasons.append(f"{stations:.0f} stations")
    if distance_range < 15:
        lost += 2 if distance_range < 10 else 1
        left_out = left_out or distance_range < 8
        reasons.append(f"distance range {distance_range:.0f}°")
    if azimuth_range < 15:
        lost += 2 if azimuth_range < 8 else 1
        reasons.append(f"azimuth range {azimuth_range:.0f}°")
    return lost, left_out, reasons


def agreement(peaks):
    """Seconds in which two methods see one clear source within 50 km of each other.

    peaks: rows of an array's _peaks.tsv. Returns clear seconds for each method and
    agreeing seconds for each pair.
    """
    place = {"BP": {}, "MUSIC": {}, "CS": {}}
    for r in peaks:
        method = "BP" if r["method"].endswith("_BP") else r["method"]
        if (method in place and r["trial"] == "common" and r["isolated"] == "1"
                and float(r["source_time_s"]) >= 0 and float(r["relative_height"]) >= 0.05):
            place[method][float(r["source_time_s"])] = (float(r["latitude"]), float(r["longitude"]))
    result = {method: len(q) for method, q in place.items()}
    for a, b in (("BP", "MUSIC"), ("MUSIC", "CS"), ("BP", "CS")):
        near = 0
        for t in place[a].keys() & place[b].keys():
            (la, lo), (lb, mo) = place[a][t], place[b][t]
            near += np.hypot((la - lb) * 111.2, (lo - mo) * 111.2 * np.cos(np.radians(la))) <= AGREE_KM
        result[a, b] = int(near)
    return result


def bp_grade(stations, distance_range, azimuth_range, clutter, seconds, other=(), one_point_fits=True):
    """Grade of the BP image, with reasons. seconds: output of agreement(). other: reasons of one letter each.

    one_point_fits: the image of a single point source, at half of its peak, lies inside the drawn map.
    """
    lost, left_out, reasons = array_shape(stations, distance_range, azimuth_range)
    if not one_point_fits:
        # Of 188 such arrays, 19% agree with the largest array of the same earthquake (guides/grades.md).
        left_out = True
        reasons.append("the image of one point is larger than the map")
    if clutter > CLUTTER:
        text = f"clutter {100 * clutter:.0f}%"
        together = min(seconds[p] for p in (("BP", "MUSIC"), ("MUSIC", "CS"), ("BP", "CS"))) >= 6
        if together and min(distance_range, azimuth_range) >= 15:
            lost += 1
            text += ", but the three methods agree"
        else:
            left_out = True
        reasons.append(text)
    if seconds["BP", "MUSIC"] == 0:
        left_out = True
        reasons.append("BP and MUSIC never agree")
    elif seconds["BP", "MUSIC"] < 5:
        lost += 1
        reasons.append(f"BP and MUSIC agree for only {seconds['BP', 'MUSIC']} s")
    return letter(lost + len(other), left_out), reasons + list(other)


def steps(value, one, two):
    return int(value < one) + int(value < two)


def music_grade(stations, distance_range, azimuth_range, seconds):
    """A MUSIC image is good when BP, with the same stations, finds the same source."""
    lost = int(stations < 20) + steps(min(distance_range, azimuth_range), 15, 10)
    lost += steps(seconds["MUSIC"], 10, 5) + int(seconds["BP", "MUSIC"] < 5)
    return letter(lost, seconds["BP", "MUSIC"] == 0)


def cs_grade(stations, distance_range, azimuth_range, seconds):
    """A CS image is good when MUSIC, with the same stations, finds the same source."""
    lost = int(stations < 20) + steps(min(distance_range, azimuth_range), 15, 10)
    lost += steps(seconds["CS"], 15, 10) + steps(seconds["MUSIC", "CS"], 8, 3)
    return letter(lost, seconds["MUSIC", "CS"] == 0)


def array_seconds(folder):
    """agreement() for a published array folder."""
    with next(Path(folder).glob("*_peaks.tsv")).open() as stream:
        return agreement(csv.DictReader(stream, delimiter="\t"))


def other_bp_reasons(peaks, record):
    """One letter each: poor P match, weak signal, many bright spots, source at the map edge, failed alignment."""
    from bp_metrics import local_maxima
    from bp_params import LEVEL_MANY_PEAKS, MAX_MANY_PEAKS

    rows = [r for r in peaks if r["method"].endswith("_BP") and r["trial"] == "common"]
    times, height = (np.array([float(r[k]) for r in rows]) for k in ("source_time_s", "relative_height"))
    reasons = []
    if record.get("mean_cc_lo") is not None and record["mean_cc_lo"] < 0.7:
        reasons.append("P waves match poorly")
    before = times <= -8  # well before the first P, so that time averaging adds none of it
    if before.any() and np.median(height[before]) > 0.1:
        reasons.append("weak signal")
    if len(local_maxima(height, LEVEL_MANY_PEAKS)) > MAX_MANY_PEAKS:
        reasons.append("many bright spots")
    if any(r["edge"] == "1" and r["isolated"] == "1" for r, t, h in zip(rows, times, height) if t >= 0 and h >= 0.5):
        reasons.append("source at the map edge")
    if record.get("pass2") == "discarded":
        reasons.append("second alignment failed")
    return reasons


def one_point_fits(folder, event, recorded):
    """True if the half-peak outline of the point-source image lies inside the drawn map."""
    with next(folder.glob("*_point_response.tsv")).open() as stream:
        rows = [r for r in csv.DictReader(stream, delimiter="\t") if r["trial"] == "common"]
    if not rows or any(r["touches_boundary"] == "1" for r in rows):
        return False
    west, east, south, north = map(float, recorded["bounds_lon_lat"].split())
    lat = [event["lat"] + float(r["north_km"]) / 111.195 for r in rows]
    lon = [event["lon"] + float(r["east_km"]) / (111.195 * np.cos(np.radians(event["lat"]))) for r in rows]
    return west < min(lon) and max(lon) < east and south < min(lat) and max(lat) < north


def grade_folder(folder, event, record=None):
    """Grades of the three methods for one finished array folder.

    event: dict with lat and lon. record: the array's entry in alignment.json, if there is one.
    """
    from bp_stack import dist_az
    from plot_integrated_comparison import integrated_map

    folder = Path(folder)
    with next(folder.glob("*_peaks.tsv")).open() as stream:
        peaks = list(csv.DictReader(stream, delimiter="\t"))
    with next(folder.glob("*_stations.tsv")).open() as stream:
        stations = [r for r in csv.DictReader(stream, delimiter="\t") if r["trial"] == "common"]
    distance, azimuth = dist_az(event["lat"], event["lon"], np.array([float(r["latitude"]) for r in stations]),
                                np.array([float(r["longitude"]) for r in stations]))
    azimuth = np.sort(np.asarray(azimuth) % 360)
    # The range of azimuth is the circle without its largest gap.
    azimuth_range = 360 - np.diff(np.r_[azimuth, azimuth[0] + 360]).max() if len(azimuth) > 1 else 0.0
    with next(folder.glob("*_settings.tsv")).open() as stream:
        recorded = {r["quantity"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")}
    # Images made before December 11, 2026 do not record it. Their clutter is read from the picture.
    if recorded.get("clutter_percent"):
        clutter = float(recorded["clutter_percent"]) / 100
    else:
        clutter = float((brightness(integrated_map(folder, "BP")) > 0.2).mean())
    seconds = agreement(peaks)
    shape = (len(stations), float(np.ptp(distance)), float(azimuth_range))
    bp, reasons = bp_grade(*shape, clutter, seconds, other_bp_reasons(peaks, record or {}),
                           one_point_fits(folder, event, recorded))
    return {"array": folder.name, "BP": bp, "MUSIC": music_grade(*shape, seconds), "CS": cs_grade(*shape, seconds),
            "stations": shape[0], "distance_range_deg": round(shape[1], 1), "azimuth_range_deg": round(shape[2], 1),
            "clutter_percent": round(100 * clutter, 1), "BP_MUSIC_agree_s": seconds["BP", "MUSIC"],
            "MUSIC_CS_agree_s": seconds["MUSIC", "CS"], "BP_CS_agree_s": seconds["BP", "CS"],
            "BP_reasons": "; ".join(reasons) or "none"}


SHOWN_WHEN_ALL_FAIL = 1  # arrays that stay on the page of an earthquake without any good one


def keep_arrays(rows):
    """Names of the arrays that are published, from the rows of grade_folder.

    An array is left out when its BP image has grade D. If that would leave nothing, the array
    whose methods agree for the longest time stays, and the page says so.
    """
    good = [r["array"] for r in rows if r["BP"] != "D"]
    if any(not name.startswith("GLOBAL") for name in good):
        return good
    regional = [r for r in rows if not r["array"].startswith("GLOBAL")] or rows
    best = sorted(regional, key=lambda r: (-(r["BP_MUSIC_agree_s"] + r["MUSIC_CS_agree_s"] + r["BP_CS_agree_s"]),
                                           r["clutter_percent"]))
    return good + [r["array"] for r in best[:SHOWN_WHEN_ALL_FAIL]]


def brightness(picture):
    """Read a published map picture back into values between 0 and 1."""
    from bp_plots import POWER_CMAP
    from scipy.spatial import cKDTree

    picture = np.asarray(picture, dtype=float)[..., :3]
    if picture.max() <= 1:
        picture = picture * 255
    colors = (POWER_CMAP(np.arange(256))[:, :3] * 255).round()
    return (cKDTree(colors).query(picture.reshape(-1, 3))[1] / 255.0).reshape(picture.shape[:2])
