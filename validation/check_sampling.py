"""Compare P-arrival delays measured on the same native-rate observations at 25, 40 and 50 Hz."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from obspy import read, read_inventory, UTCDateTime
from obspy.taup import TauPyModel
from scipy.signal import correlate, butter, sosfiltfilt, resample_poly
from bp_stack import dist_az


def peak_lag(x, y, rate):
    x = (x - x.mean()) * np.hanning(len(x))
    y = (y - y.mean()) * np.hanning(len(y))
    c = correlate(x, y, mode="full", method="fft") / (
        np.linalg.norm(x) * np.linalg.norm(y)
    )
    n = 2 * rate
    middle = len(x) - 1
    peak = np.argmax(c[middle - n : middle + n + 1]) + middle - n
    if abs(peak - middle) >= n:
        return np.nan, 0.0, np.nan
    a, b, d = c[peak - 1 : peak + 2]
    offset = 0.5 * (a - d) / (a - 2 * b + d)
    return (peak - middle + offset) / rate, b, (peak - middle) / rate


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    model = TauPyModel("iasp91")
    table = []
    for depth in (10, 30):
        for delta in (89.9, 90.0):
            arr = model.get_travel_times(depth, delta, phase_list=["P"])[0]
            table.append(
                (
                    depth,
                    delta,
                    arr.ray_param_sec_degree,
                    arr.ray_param_sec_degree / 111.195,
                )
            )
    np.savetxt(
        args.out / "direct-P-slowness.tsv",
        table,
        fmt="%.6f",
        delimiter="\t",
        header="depth_km\tdistance_deg\tP_s_per_deg\tP_s_per_km",
    )
    rows = []
    data = args.data
    traces = []
    for fname in sorted((data / "waveforms").glob("*.mseed")):
        sid = fname.stem
        try:
            st = read(str(fname))
            st.merge()
            st = st.split()
            tr = max(st, key=lambda t: t.stats.npts)
            fs = tr.stats.sampling_rate
            if fs < 50:
                continue
            inv = read_inventory(str(data / "stations" / (sid + ".xml")))
            loc = inv.get_coordinates(sid, tr.stats.starttime)
            station_lat, station_lon = loc["latitude"], loc["longitude"]
            delta, _ = dist_az(-42.7373, 173.054, station_lat, station_lon)
            if not 30 <= delta <= 90:
                continue
            phase = model.get_travel_times(15.11, delta, phase_list=["P"])[0]
            tP = UTCDateTime("2016-11-13T11:02:56.34") + phase.time
            tr.trim(tP - 45, tP + 40)
            if tr.stats.endtime < tP + 34 or tr.stats.starttime > tP - 35:
                continue
            tr.detrend("linear")
            tr.taper(0.05)
            tr.remove_response(
                inventory=inv,
                output="VEL",
                pre_filt=(0.04, 0.08, 3, 5),
                water_level=None,
            )
            x = sosfiltfilt(
                butter(4, [0.25, 1.0], btype="bandpass", fs=fs, output="sos"), tr.data
            )
            start = tr.stats.starttime - tP
            waves = {}
            for rate in (25, 40, 50):
                ratio = (Fraction(rate) / Fraction(str(fs))).limit_denominator(1000)
                v = resample_poly(x, ratio.numerator, ratio.denominator)
                waves[rate] = np.interp(
                    np.arange(-3 * rate, 12 * rate + 1) / rate,
                    start + np.arange(len(v)) / rate,
                    v,
                )
            traces.append((sid, station_lat, station_lon, waves))
        except Exception as e:
            print(sid, type(e).__name__, str(e)[:100], flush=True)
    for (s, lat, lon, w), (t, la, lo, v) in combinations(traces, 2):
        distance, _ = dist_az(lat, lon, la, lo)
        if distance > 15:
            continue
        results = [peak_lag(w[r], v[r], r) for r in (25, 40, 50)]
        if min(a[1] for a in results) < 0.65:
            continue
        rows.append(
            (s, t, *[a[0] for a in results], results[-1][1], *[a[2] for a in results])
        )
    with (args.out / "station-pair-lags.tsv").open("w") as f:
        print(
            "station_a\tstation_b\tlag25_s\tlag40_s\tlag50_s\tcc50\tinteger25_s\tinteger40_s\tinteger50_s",
            file=f,
        )
        for r in rows:
            print(*r[:2], *["%.6f" % v for v in r[2:]], sep="\t", file=f)
    print(
        "Kaikōura: native >=50 Hz",
        len(traces),
        "stations;",
        len(rows),
        "pairs with CC >=0.65; positive lag = station A later.",
    )
    if rows:
        a = np.array([r[2:] for r in rows])
        print("absolute differences from 50 Hz, median, 95th percentile, max (s)")
        for i, r in enumerate((25, 40)):
            print(r, *np.percentile(abs(a[:, i] - a[:, 2]), [50, 95, 100]))


if __name__ == "__main__":
    main()
