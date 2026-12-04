"""Prepare an earthquake's public result pages, figures, movies and source tables.

The raw waveform files and the private processing log stay in the event cache.
Each public table can be read as plain text. This program writes the reviewed
files into the checkout. Git publication is a separate operation.
"""

import argparse
import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from bp_plots import array_name, event_filename
from bp_metrics import peak_filename
from network_credits import write_credits


def copy_figure(src, dst, ev, basename):
    """Copy the original vector artwork, raster preview and stand-alone caption."""
    stem = event_filename(ev, basename)
    for ext in (".png", ".pdf", ".txt"):
        p = src / (stem + ext)
        shutil.copy2(p, dst / p.name)
    return stem


def caption(src, stem):
    text = " ".join((src / (stem + ".txt")).read_text().split())
    # The figure number belongs to the original panel, independent of page order.
    return text


def figure(src, dst, ev, key, label):
    stem = copy_figure(src, dst, ev, key)
    return f"![{label}]({stem}.png)\n\n{caption(src, stem)} [Vector figure]({stem}.pdf)"


ARRAY_CREDITS = (
    "The station table identifies the vertical channels used in these figures. "
    "The event credits list the recording networks and dataset identifiers. "
    "[Network credits](../Network_credits.md) · [Backprojection method and map sources](../../../guides/backprojection.md)"
)


def event_sources(event_name):
    with (ROOT / "catalog/events.csv").open() as file:
        event = next((row for row in csv.DictReader(file) if row["event_name"] == event_name), None)
    sources = ("[Recording networks and data citations](Network_credits.md) · "
               "[Backprojection methods and map sources](../../REFERENCES.md)")
    if event:
        sources += f" · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/{event['id']})"
    return sources


def publish(src, target, archive, input_dir):
    state = json.loads((src / "render-state.json").read_text())
    ev, par, arrays = state["ev"], state["par"], state["arrays"]
    dst = target / ev["id"]
    dst.mkdir(exist_ok=True, parents=True)
    archive_url = (archive / "archive-url.txt").read_text().strip() if (archive / "archive-url.txt").is_file() else ""
    rows = []
    if (src / "EarthScope-comparison.tsv").is_file():
        with (src / "EarthScope-comparison.tsv").open() as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        if rows:
            shutil.copy2(
                src / "EarthScope-comparison.tsv", dst / "EarthScope-comparison.tsv"
            )
    snapshot = input_dir / "snapshot.tsv"
    if snapshot.is_file():
        fields = dict(
            line.split("\t") for line in snapshot.read_text().splitlines()[1:]
        )
        provenance = f"This development comparison used the {fields['channels']} channel files and responses available at {fields['utc'].split('.')[0].replace('T', ' ')} UTC. The wider federated search is continuing."
    else:
        counts = dict(
            line.split("\t", 1)
            for line in (input_dir / "acquisition.tsv").read_text().splitlines()[1:]
        )
        provenance = f"The all-network federated search identified {counts['wanted']} stations. A continuous vertical P record and response were available at {counts['usable_stations']} stations. Stations still affected by provider errors numbered {counts['unresolved_stations']}."
    top = [
        f"# {ev['place']} · M{ev['mag']:.1f} · {ev['time'][:10]}",
        provenance,
        event_sources(ev["id"]),
        f"The catalog origin is {ev['time'][11:23]} UTC at {ev['lat']:.3f}°, {ev['lon']:.3f}°, depth {ev['depth']:.1f} km. The trial-source spacing is {par['grid_step'] * 111.195:.1f} km with 1 s between images. The point-source tests below measure the spatial response of each array.",
        figure(src, dst, ev, "station_arrays", "Stations used by each array"),
        "## Regional arrays and the global stack",
        "| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |\n|---|---:|---:|---|---:|---|",
    ]
    for r in arrays:
        name = r["name"]
        area = r.get("region", array_name(name))
        folder = dst / name
        folder.mkdir(exist_ok=True)
        power, response = r["m_root"], r["arf_root"]
        majors = f"{response['major_km']:.0f} × {response['minor_km']:.0f}"
        top[-1] += (
            f"\n| [{area}]({name}/README.md) | {r['n_assigned']} | {r['n_used']} | {r['fmin']:g}–{r['fmax']:g} | {power['t_max']:.0f} | {majors} |"
        )
        page = [
            f"# {str(ev['time'])[:10]} M{ev['mag']:.1f} {ev['place']} · {area} (N={r['n_used']})",
            f"N stations = {r['n_used']} from {r['n_assigned']} candidates. Retained stations span {r['dist_range'][0]:.1f}°–{r['dist_range'][1]:.1f}°. The source time of the largest signed second-root beam is {power['t_max']:.0f} s after origin. {power['n_track']} one-second samples passed the peak and half-power footprint tests. The point-source response measures {majors} km. Its peak-power history spans {response['dur25']:.0f} s above 25% of maximum.",
            "[All arrays for this earthquake](../README.md)",
            ARRAY_CREDITS,
        ]
        filename = peak_filename(ev, name, "root")
        shutil.copy2(src / filename, folder / filename)
        page.extend(["## Peak power at every source time", f"[Second-root BP (N = 2)]({filename})",
                     "Each text file has one row per second, including weak arrivals and the pre-origin noise. "
                     "`Time` is seconds from catalog origin. `Lat` and `Lon` give the strongest observed grid cell in degrees north and east. "
                     "`DataPeak` and `DataMedian` are the maximum and median observed beam power over grid cells with direct P coverage. "
                     "`ARFPeak` is the maximum point-source beam power at the same time. These three columns retain their calculated scale after trace normalization. "
                     "Divide each observed column by the largest DataPeak to reproduce relative observed power. Divide ARFPeak by its own maximum for the point-source curve."])
        for key, label in [
            ("fig1_data", "Station geometry and recorded seismograms"),
            ("fig2_summary", "Time-integrated beam and rupture migration"),
            ("fig4_arf", "Point-source response"),
            ("fig3_velocity", "Rupture migration along the fitted axis"),
        ]:
            page.append(figure(src, folder, ev, key + "_" + name, label))
        movie = event_filename(ev, "anim_" + name)
        for ext in (".mp4", ".txt"):
            shutil.copy2(src / (movie + ext), folder / (movie + ext))
        page.append(f"{caption(src, movie)} [Second-root BP rupture migration, {area} (N={r['n_used']})]({movie}.mp4)")
        tables = []
        for base, desc in [
            (f"stations_{name}.txt", "Station decisions and shifts"),
            (f"onsets_{name}.tsv", "Broadband onset measurements"),
            (f"peaks_{name}.txt", "Relative beam power and point-source locations"),
            (event_filename(ev, "fig4_snapshot_times_" + name + ".tsv"), "Figure 4 snapshot times and relative powers"),
            (
                f"peak-shape_{name}_root.tsv",
                "Half-power footprint and location quality",
            ),
        ]:
            (folder / base).write_text(
                "\n".join(
                    line.rstrip() for line in (src / base).read_text().splitlines()
                )
                + "\n"
            )
            if base.startswith("stations_"):
                # The station roster is wide. Supply a wrapped copy beside its
                # machine-readable original when publishing in the checkout.
                if (folder / base).resolve().is_relative_to(ROOT):
                    import sys
                    if str(ROOT) not in sys.path:
                        sys.path.insert(0, str(ROOT))
                    from resource_monitoring.print_docs import wrapped_markdown
                    wrapped_markdown((folder / base).resolve())
                tables.append(f"[{desc}, wrapped]({Path(base).stem}.md) · [Plain text]({base})")
            else:
                tables.append(f"[{desc}]({base})")
        page.append(" · ".join(tables))
        # A revised pairing can withdraw an earlier comparison. Remove only the
        # generated comparisons for this array that are absent from this release.
        active = {event_filename(ev, "EarthScope_comparison_" + c["earthscope_array"] + "_" + name)
                  for c in rows if c["array"] == name}
        for old in folder.glob("*_EarthScope_comparison_*"):
            if old.stem not in active and old.suffix in (".png", ".pdf", ".txt"):
                old.unlink()
        for comp in rows:
            if comp["array"] == name:
                code = comp["earthscope_array"]
                membership = comp["station_membership_file"]
                shutil.copy2(src / membership, folder / membership)
                page.extend(
                    [
                        "## EarthScope comparison",
                        f"EarthScope supplied the archived comparison series. [IRIS DMC BackProjection dataset](https://doi.org/10.17611/dp/bp.1) · [Station membership]({membership}) · [EarthScope peak-amplitude file]({archive_url.rstrip('/')}/{comp['earthscope_peak_file']})",
                        figure(
                            src,
                            folder,
                            ev,
                            "EarthScope_comparison_" + code + "_" + name,
                            "Comparison with EarthScope station coverage, beam power and maximum locations",
                        ),
                    ]
                )
        (folder / "README.md").write_text("\n\n".join(page) + "\n")
    write_credits(dst, ev["place"], ev["time"][:10], [r["name"] for r in arrays])
    if len(arrays) > 1:
        top.append(
            figure(
                src, dst, ev, "fig5_arrays", "Independent source images from each array"
            )
        )
    peak_table = ["| Array | Second-root BP (N = 2) |", "|---|---|"]
    for r in arrays:
        name = r["name"]
        peak_table.append(f"| {array_name(name)} (N={r['n_used']}) | [Peak beam power]({name}/{peak_filename(ev, name, 'root')}) |")
    if state.get("combined"):
        filename = peak_filename(ev, "COMBINED", "root")
        shutil.copy2(src / filename, dst / filename)
        peak_table.append(f"| Combined regional image | [Peak beam power]({filename}) |")
    top.extend(["## Peak amplitudes", "One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.", "\n".join(peak_table)])
    if rows:
        top.extend(
            [
                "## Comparison with EarthScope",
                "Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.",
                "| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |\n|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for v in rows:
            top[-1] += (
                f"\n| [{array_name(v['array'])}]({v['array']}/README.md) | {v['earthscope_array']} | {v['stations_this_study']} | {v['stations_earthscope']} | {float(v['this_peak_s']):.1f} | {float(v['earthscope_peak_s']):.1f} | {float(v['separation_of_strongest_peaks_km']):.0f} | {float(v['curve_cc']):.2f} |"
            )
        addr = (
            (archive / "archive-url.txt").read_text().strip()
            if (archive / "archive-url.txt").exists()
            else ""
        )
        top.append(
            "[Numerical comparison](EarthScope-comparison.tsv)"
            + (
                f" · [EarthScope archive]({addr})"
                if addr.startswith("https://")
                else ""
            )
        )
    if (src / "array-results.csv").exists():
        shutil.copy2(src / "array-results.csv", dst / "array-results.csv")
        top.append(
            "[Second-root BP measurements](array-results.csv)"
        )
    notes = dst / "Interpretation.md"
    if notes.exists():
        top.append(notes.read_text().strip())
    (dst / "README.md").write_text("\n\n".join(top) + "\n")
    return dst


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("event_directory", "archive_directory", "input_directory"):
        p.add_argument(name, type=Path)
    p.add_argument("--destination", type=Path, default=ROOT / "reference_results")
    a = p.parse_args()
    print(
        publish(
            a.event_directory, a.destination, a.archive_directory, a.input_directory
        )
    )
