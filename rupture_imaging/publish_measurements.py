"""Publish diagnostic measurements as two-column, tab-separated UTF-8 text.

The left column is a unique field path. Bracketed indices retain list order.
The right column is the value. Private restart manifests keep their original
format for exact replay.
"""

import argparse
import csv
import json
from pathlib import Path

INTRO = {
    "linear-point-source": "Palu, Australian array. A stationary pulse with the observed station weights was imaged with the linear stack. Half-power widths are full diameters at the listed source time.",
    "point-source": "Palu, Australian array. Half-power widths and sidelobes for the native and independently station-weighted stationary source, using the square-root stack.",
    "comparison": "Palu earthquake. Australian-array earthquake peaks compared at common source times with the archived EarthScope image.",
    "onset-control": "Palu earthquake. The correlation window for aligning P was limited and the image was compared to the historical archive.",
    "frozen-inputs": "Palu Australian array. Exact HTTP reply digests and sizes for reproducing the reference calculation.",
    "movie-check": "Palu Australian array. Decoded movie pixels and frame counts compared to the computed powers.",
    "native-verification": "Palu Australian array. Comparison between the instrumented and independent upstream runs on identical inputs.",
    "paired-images": "Palu Australian array. Map bounds, frame centers and peak positions for the observed earthquake and injected source.",
    "resources": "Palu Australian array. Wall time, CPU time, memory and disk measured by processing stage.",
    "signed-linear": "Palu Australian array. Results from the failed signed-linear control and its independent observed repeat.",
}


def publish(source, destination):
    def fields(path, value):
        if isinstance(value, dict) and value:
            for name, item in value.items():
                yield from fields(f"{path}.{name}" if path else name, item)
        elif isinstance(value, list) and value:
            for i, item in enumerate(value):
                yield from fields(f"{path}[{i}]", item)
        else:
            text = "unmeasured" if value is None else str(value)
            yield path, text

    with destination.open("w") as f:
        f.write("# " + INTRO.get(source.stem, source.stem.replace("-", " ").capitalize()) + "\n")
        if source.stem == "linear-point-source":
            f.write("# Relative power is divided by the strongest cell in this image.\n")
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("field", "value"))
        measurements = json.loads(source.read_text())
        if source.stem == "linear-point-source":
            m = measurements["weighted"]
            secondary = m["strongest_secondary_spatial_maximum"]
            w.writerows(
                [
                    ("Time of maximum power (s)", measurements["weighted_peak_s"]),
                    ("Time of measured map (s)", measurements["comparison_source_time_s"]),
                    ("Peak latitude (deg)", m["peak_lat_lon"][0]),
                    ("Peak longitude (deg)", m["peak_lat_lon"][1]),
                    ("East–west half-power width (km)", m["east_west_half_power_width_km"]),
                    ("North–south half-power width (km)", m["north_south_half_power_width_km"]),
                    ("Reference strike (deg)", m["reference_strike_deg"]),
                    ("Along-strike half-power width (km)", m["along_strike_half_power_width_km"]),
                    ("Across-strike half-power width (km)", m["across_strike_half_power_width_km"]),
                    ("Number of complete diameters (of 180)", m["diameters_measured_of_180"]),
                    ("Widest diameter (km)", m["widest_half_power_cut_deg_km"][1]),
                    ("Azimuth of widest diameter (deg)", m["widest_half_power_cut_deg_km"][0]),
                    ("Narrowest diameter (km)", m["narrowest_half_power_cut_deg_km"][1]),
                    (
                        "Azimuth of narrowest diameter (deg)",
                        m["narrowest_half_power_cut_deg_km"][0],
                    ),
                    ("Secondary maximum / main peak", secondary["relative_power"]),
                    ("Secondary maximum latitude (deg)", secondary["peak_lat_lon"][0]),
                    ("Secondary maximum longitude (deg)", secondary["peak_lat_lon"][1]),
                    ("Distance to secondary maximum (km)", secondary["distance_from_main_peak_km"]),
                    ("Secondary maximum on map boundary", secondary["on_grid_edge"]),
                    (
                        "Beam power calculation",
                        "Square the coherent linear sum, then average in time.",
                    ),
                ]
            )
        else:
            w.writerows(fields("", measurements))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    publish(a.source, a.destination)
