"""Publish the existing catalog figures and movies without rerunning backprojection.

The input is the final event directory installed by run_catalog.py and its
imaged receipt. Copy the original vector figures and movies, generate one small
map for the event page, and retain the captions, contributing stations and file
digests. Only the event files named by the scientific renderer are eligible.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from functools import lru_cache
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from bp_params import event_filename, event_place
from bp_plots import array_name
from download_statistics import for_page, insert
from network_credits import DATASET_FIELDS, network_datasets, registry_index
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from resource_monitoring.common import STATE, lock, write
from resource_monitoring.print_docs import print_docs

SITE = ROOT / "catalog_results"
PRINT = ROOT / "pdfs/catalog_results"
RESULTS = ROOT.parent / "results/backprojection"
USGS = "https://earthquake.usgs.gov/earthquakes/eventpage/"
PANELS = (
    ("fig1_data", "Stations and P seismograms"),
    ("fig2_summary", "Beam power and source locations"),
    ("fig3_velocity", "Rupture migration"),
    ("fig4_arf", "Source snapshots and array response"),
    ("anim", "Animation"),
)
OUTCOMES = {
    "acquisition failed": "Acquisition failed",
    "provider-limited acquisition": "Provider-limited acquisition",
    "no usable array": "No usable array",
    "awaiting acquisition": "Awaiting acquisition",
    "imaging": "Imaging",
    "failed": "Processing failed",
    "imaged": "Awaiting publication",
}


def receipt(name):
    p = RESULTS / "progress" / (name + ".tsv")
    if not p.is_file():
        return {}
    with p.open() as f:
        return {r["field"]: r["value"] for r in csv.DictReader(f, delimiter="\t")}


def event_path(name):
    if not re.fullmatch(r"\d{4}_\d\d_\d\d_[\w.-]+", name):
        raise ValueError(f"Unexpected catalog event identifier: {name}")
    return SITE / name[:4] / name


def write_table(path, fields, rows):
    with path.open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def copy_media(src, dst, stem, movie, manifest):
    """Copy bytes intact. The published checksum refers to the original media."""
    suffix = ".mp4" if movie else ".pdf"
    path = src / (stem + suffix)
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f"Missing final figure or movie {path.name}")
    data = path.read_bytes()
    if (movie and data[4:8] != b"ftyp") or (
        not movie and not data.startswith(b"%PDF-")
    ):
        raise ValueError(f"Invalid media header: {path.name}")
    dest = dst / path.name
    digest = hashlib.sha256(data).hexdigest()
    if not dest.exists() or hashlib.sha256(dest.read_bytes()).hexdigest() != digest:
        write(dest, data, 0o644)
    manifest.append((path.name, len(data), digest))
    caption = " ".join((src / (stem + ".txt")).read_text().split())
    if not caption or re.search(
        r"/(?:home|data|tmp)/|PRIVATE KEY|github_pat_|://[^ /]+@", caption
    ):
        raise ValueError(f"Missing or unsuitable public caption for {stem}")
    return dest.name, caption


def station_tables(src, dst, arrays, day, registry):
    stations = []
    networks = defaultdict(set)
    for a in arrays:
        with (src / f"stations_{a['name']}.txt").open() as f:
            header = f.readline().lstrip("#").split()
            fields = [
                header.index(key)
                for key in ("NET", "STA", "LOC", "CHA", "LAT", "LON", "USED")
            ]
            selected = 0
            for line in f:
                if not line.strip():
                    continue
                values = line.split()
                net, sta, loc, cha, lat, lon, used = [values[i] for i in fields]
                if used == "1":
                    stations.append((a["name"], net, sta, loc, cha, lat, lon))
                    networks[net].add(sta)
                    selected += 1
            if selected != a["n_used"]:
                raise ValueError(f"Station-count mismatch in {src.name}/{a['name']}")
    write_table(
        dst / "stations.tsv",
        ("array", "network", "station", "location", "channel", "latitude", "longitude"),
        stations,
    )
    write_table(dst / "networks.tsv", DATASET_FIELDS, network_datasets(networks, day, registry))


@lru_cache(maxsize=2)
def wphase_catalog(stamp):
    """Index the three W-phase deadlines by event. Refresh when the catalog changes."""
    events = defaultdict(list)
    with (ROOT / "guides/wphase/catalog.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            events[row["event"]].append(row)
    return events


def fit_quality(variance_reduction):
    """Words for the variance reduction, with the limits of Clinton et al. (2006)."""
    if not variance_reduction:
        return "—"
    v = float(variance_reduction)
    return "good" if v >= 0.6 else "decent" if v >= 0.4 else "poor"


def wphase_section(name):
    """Show the station counts, magnitudes and observed fits on the BP event page."""
    from usgs_wphase_catalog import catalog_value, catalog_credit
    catalog_mw, catalog_url = catalog_value(name)
    base = ROOT / "guides/wphase"
    catalog = base / "catalog.tsv"
    folder = base / "events" / name
    image = name + "_W_phase_station_fits.png"
    if not catalog.is_file() or not (folder / image).is_file():
        return ""
    rows = wphase_catalog(catalog.stat().st_mtime_ns).get(name, [])
    if not rows:
        return ""
    url = "../../../guides/wphase/events/" + name + "/"
    lines = ["## W-phase magnitude", "",
             "| Data through | Stations | Azimuthal gap | Calculated Mw | USGS catalog Mww | Variance reduction | Fit quality |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for r in sorted(rows, key=lambda row: int(row["minutes"])):
        gap = r["azimuth_gap_deg"] + "°" if r["azimuth_gap_deg"] else "—"
        vr = f'{100 * float(r["variance_reduction"]):.1f}%' if r["variance_reduction"] else "—"
        solution = f'{float(r["Mw"]):.2f}' if r.get("Mw") else r["status"]
        if r.get("Mw") and r["status"] != "fit":
            solution += " (poor coverage or fit)"
        lines.append(f'| +{r["minutes"]} min | {r["stations"]} | {gap} | {solution} | {catalog_mw} | {vr} | {fit_quality(r["variance_reduction"])} |')
    if catalog_url:
        link = f"[USGS catalog]({catalog_url})"
        lines.extend(["", (f"The {link} lists no W-phase magnitude for this earthquake." if catalog_mw == "—" else f"{catalog_credit(name)}[Catalog W-phase magnitude]({catalog_url}).")])
    # The station figure uses the latest deadline with an estimated tensor.
    with (folder / "station_fits.tsv").open() as stream:
        fitted = any(row["variance_reduction"] not in ("", "unavailable") for row in csv.DictReader(stream, delimiter="\t"))
    solved = [r for r in rows if r.get("shortest_period_s")]
    last = max(solved, key=lambda r: int(r["minutes"])) if solved else {}
    periods = f'{last.get("shortest_period_s", 100)}–{last.get("longest_period_s", 500)} s'
    description = ("All three stations shown were accepted. Their seismograms show the poorest, median and best "
                   "three-component fits. Observed and calculated displacements are filtered to periods of "
                   f"{periods}. Map colors give the station variance reduction."
                   if fitted else "Station coverage for the W-phase estimate. No waveform fit qualified.")
    if fitted and not any(r["status"] == "fit" for r in rows):
        description += " The event solution failed the azimuthal coverage or overall fit test."
    lines.extend(["", f"![W-phase stations and displacement records]({url}{image})", "",
                  f"{description} [Station fits and full-size figure]({url}README.md) · "
                  "[W-phase method](../../../guides/wphase.md)"])
    return "\n".join(lines)


def prepare(row):
    name = row["event_name"]
    info = receipt(name)
    if info.get("state") in {"no usable array", "provider-limited acquisition", "acquisition failed"}:
        # Keep a citable outcome for every catalog earthquake, including events
        # that lose a formerly accepted array under the current station tests.
        dst = event_path(name)
        dst.mkdir(parents=True, exist_ok=True)
        place = event_place(row["utc"], name.split("_", 4)[4].removesuffix("_" + row["id"]).replace("_", " "))
        text = (f"# M{row['mag']} {place} · {row['utc'][:10]}\n\n{public_outcome(info)}. "
                "No array supplied enough accepted direct P waves for a full-preset image. "
                f"[Earthquake origin]({USGS}{row['id']}) · "
                "[Station selection](../../../guides/station-selection.md) · [Catalog](../../README.md)\n")
        station_tables(None, dst, [], row["utc"][:10], {})
        write_table(dst / "media.tsv", ("filename", "bytes", "sha256"), [])
        page = text + "\n" + wphase_section(name) + "\n"
        if downloads := for_page(name, info, dst):
            page = insert(page, downloads)
        write(dst / "README.md", page, 0o644)
        print_docs([str((dst / "README.md").relative_to(ROOT))])
        if receipt(name) != info:
            raise RuntimeError(f"Event changed during publication: {name}")
        for file in dst.iterdir():
            if file.suffix in {".png", ".pdf", ".mp4"}:
                file.unlink()
        return name
    if info.get("state") != "imaged":
        return
    src = RESULTS / name
    dst = event_path(name)
    dst.mkdir(parents=True, exist_ok=True)
    state = json.loads((src / "render-state.json").read_text())
    ev, arrays = state["ev"], state["arrays"]
    if ev["id"] != name or not arrays:
        raise ValueError(f"Invalid render state for {name}")
    for a in arrays:
        if not re.fullmatch(r"[A-Za-z0-9_]+(?:_az[0-9]{1,3}\.[0-9]+)?", a["name"]):
            raise ValueError("Invalid array name")
    # Only the installed event is read. An event replacement changes its
    # receipt, so a worker cannot mark an older selection as the new release.
    manifest = []
    top = event_filename(ev, "station_arrays")
    station_fig, caption = copy_media(src, dst, top, False, manifest)
    preview = top + ".png"
    with Image.open(src / preview) as img:
        img.thumbnail((900, 650), Image.Resampling.LANCZOS)
        img.convert("RGB").save(dst / preview, optimize=True)
    text = [
        f"# M{ev['mag']:.1f} {event_place(row['utc'], ev['place'])} · {row['utc'][:10]}",
        (
            f"Origin {ev['time']} at {ev['lat']:.3f}°, {ev['lon']:.3f}°, depth {ev['depth']:.1f} km. "
            f"[USGS event]({USGS}{row['id']}) · [Catalog index](../../README.md) · "
            f"[Print page](../../../pdfs/catalog_results/{name[:4]}/{name}/README.pdf)"
        ),
        "![Stations retained by each array](" + preview + ")",
        caption + f" [Full-resolution station map]({station_fig})",
    ]
    if section := wphase_section(name):
        text.append(section)
    matched = f"catalog_comparisons/{name[:4]}/{name}/full/README.md"
    if (ROOT / matched).is_file():
        text.append(f"[BP, MUSIC and CS on the same stations](../../../{matched})")
    if (ROOT / "reference_results" / name / "README.md").is_file():
        text.append(
            f"[Development arrays and independent comparisons](../../../reference_results/{name}/README.md)"
        )
    for study, tag in (("Palu", "palu-indonesia"), ("Tohoku", "tohoku-japan")):
        if ev["place"].split(",")[0] == study:
            report = "../../../validation/music-reference/"
            note = (
                "A 30 s first MCCC window resolved the Palu arrival-time split. "
                f"[Window comparison and 44-station source estimates]({report}palu-mccc/README.md). "
                if study == "Palu"
                else ""
            )
            text.append(
                note + f"[MUSIC reference results]({report}README.md#{tag}) · "
                f"[MUSIC source windows]({report}{study}_MUSIC_source_windows.pdf) · "
                f"[MUSIC station map and P seismograms]({report}{study}_MUSIC_stations_and_P.pdf)"
            )
    if row["id"] in {"us20002926", "official20110311054624120_30"}:
        text.append("[Independent two-array MUSIC results for Gorkha and Tohoku]"
                    "(../../../validation/music-arrays/README.md)")
    if row["id"] == "official20110311054624120_30" and (ROOT / "validation/tohoku-alaska/README.md").is_file():
        study = "../../../validation/tohoku-alaska/"
        text.extend(["## Alaska-centered backprojection",
                     "Public vertical records within 1,500 km of central Alaska give an independent, shorter-distance "
                     "view of Tohoku. The 0.25–1 Hz stack retained 82 stations, the 0.4–1.5 Hz stack 77 and the "
                     "0.4–2 Hz stack 75. The common-station comparison holds 72 station corrections and weights fixed. "
                     "The archived array identifier AK_az000 refers to Greenland and Arctic Canada.",
                     "![Alaska stations, passbands and Tohoku source locations](" + study + "Tohoku_Alaska_frequency_comparison.png)",
                     "The contours give point-source resolution. The lines in the source map join estimates for the same second. "
                     f"[Figures, movies, peak tables and interpretation]({study}README.md) · "
                     f"[Station selection and first-P correlations]({study}Tohoku_Alaska_first_P_stations.tsv)"])
    if row["id"] == "us7000pn9s":
        text.append("[Mandalay European P waves before and after station selection]"
                    "(../../../validation/mandalay-selection/README.md)")
    if len(arrays) > 1:
        fn, cap = copy_media(
            src, dst, event_filename(ev, "fig5_arrays"), False, manifest
        )
        text.append(cap + f" [All-array comparison]({fn})")
    text.append(
        "Each row links the original figure or movie. The station lists and network "
        "datasets identify the recording networks that contributed to these images. "
        "[Stations and channels](stations.tsv) · [Network datasets](networks.tsv) · "
        "[Methods and map sources](../../../REFERENCES.md) · [File checksums](media.tsv)"
    )
    for a in arrays:
        title = a.get("region") or array_name(a["name"])
        section = [
            f"## {title} (N={a['n_used']})",
            f"N stations = {a['n_used']}. P-wave passband {a['fmin']:g}–{a['fmax']:g} Hz.",
        ]
        travel = "Calibrated P times" if a.get("travel_times") == "SEBP" else "Ordinary iasp91 P times"
        if a.get("calibration_assessment"):
            section[1] += f" {travel}. {a['calibration_assessment'].rstrip('.')}."
        for key, label in PANELS:
            stem = event_filename(ev, key + "_" + a["name"])
            fn, cap = copy_media(src, dst, stem, key == "anim", manifest)
            section.append(f"**[{label}]({fn})**\n\n{cap}")
        text.extend(section)
    copied = {m[0] for m in manifest}
    for p in sorted(src.glob("*.png")):
        if p.with_suffix(".pdf").name in copied:
            continue
        prefix = event_filename(ev, "EarthScope_comparison_")
        if not p.stem.startswith(prefix) or not re.fullmatch(r"[A-Za-z0-9_]+", p.stem):
            raise ValueError(f"Unrecognized figure: {p.name}")
        fn, cap = copy_media(src, dst, p.stem, False, manifest)
        text.append(cap + f" [EarthScope comparison]({fn})")
    source_count = len(list(src.glob("*.png"))) + len(list(src.glob("*.mp4")))
    if len(manifest) != source_count:
        raise ValueError(
            f"Media inventory mismatch for {name}: {len(manifest)}/{source_count}"
        )
    station_tables(src, dst, arrays, row["utc"][:10], registry_index())
    write_table(dst / "media.tsv", ("filename", "bytes", "sha256"), sorted(manifest))
    page = "\n\n".join(text) + "\n"
    if downloads := for_page(name, info, dst):
        page = insert(page, downloads)
    write(dst / "README.md", page, 0o644)
    print_docs([str((dst / "README.md").relative_to(ROOT))])
    if receipt(name) != info:
        raise RuntimeError(f"Event changed during publication: {name}")
    # Remove superseded generated panels only after the replacement set exists.
    keep = {m[0] for m in manifest} | {preview}
    for old in dst.iterdir():
        if old.suffix in {".png", ".pdf", ".mp4"} and old.name not in keep:
            old.unlink()
    return name


def input_stamp(row, info):
    src = RESULTS / row["event_name"]
    # A completed catalog result is installed by renaming the whole event
    # directory. Include file stamps to notice a subsequent figure-only redraw.
    digest = hashlib.sha256(repr(sorted(info.items())).encode())
    for p in (ROOT / "guides/wphase/catalog.tsv",
              ROOT / "guides/wphase/events" / row["event_name"] / "station_fits.tsv"):
        if p.is_file():
            digest.update(str(p.stat().st_mtime_ns).encode())
    if info["state"] != "imaged":
        return digest.hexdigest()
    for p in sorted(src.iterdir()):
        if p.suffix in {".txt", ".pdf", ".mp4", ".png", ".json"} and p.is_file():
            st = p.stat()
            digest.update(f"{p.name} {st.st_size} {st.st_mtime_ns}\n".encode())
    return digest.hexdigest()


def public_outcome(info):
    """Summarize the final receipt without publishing host paths or raw HTTP errors."""
    state = info.get("state", "")
    why = info.get("reason", "").lower()
    if state == "provider-limited acquisition":
        return "Too few usable stations for an array"
    if state == "acquisition failed":
        if "503" in why and "preflight" in why:
            return "EarthScope waveform control returned HTTP 503"
        if "timeout" in why and "preflight" in why:
            return "EarthScope waveform control timed out"
        if "60 s" in why:
            return "60 s without data during " + (
                "the waveform control" if "preflight" in why else "routing"
            )
    return OUTCOMES.get(state, "No completed processing receipt")


def catalog_index(rows):
    lines = ["# Catalog backprojection figures and animations"]
    from catalog_tables import sortable_catalog
    entries = []
    counts = Counter()
    for row in rows:
        name = row["event_name"]
        dst = event_path(name)
        link = f"{name[:4]}/{name}/README.md"
        date, mag = row["utc"][:10], row["mag"]
        place = event_place(row["utc"], name.split("_", 4)[4].removesuffix("_" + row["id"]).replace("_", " "))
        if (dst / "README.md").exists() and (dst / "media.tsv").exists():
            with (dst / "media.tsv").open() as f:
                files = [r["filename"] for r in csv.DictReader(f, delimiter="\t")]
            nf = sum(s.endswith(".pdf") for s in files)
            nm = sum(s.endswith(".mp4") for s in files)
            counts.update(events=bool(files), figures=nf, movies=nm)
            latest = receipt(name)
            if not files:
                place += " · " + public_outcome(latest)
            entries.append(((date, place, float(mag), nf, nm), link))
        else:
            place += " · " + public_outcome(receipt(name))
            entries.append(((date, place, float(mag), None, None), USGS + row["id"]))
    lines.extend(
        [
            (
                f"**{counts['events']} of {len(rows)} earthquakes have published images**, with "
                f"{counts['figures']:,} figures and {counts['movies']:,} animations. Each event page "
                "includes the station map, P seismograms, power maps, array response, migration plots and movies for its retained arrays. "
                "The estimates are catalog outputs. Their interpretation requires inspection of the seismograms and array response."
            ),
            (
                "The earthquake parameters come from USGS ComCat. Each event credits the recording networks and identifies "
                "the selected channels. The original PDFs retain the full resolution of the figures. The MP4s retain the original frames. "
                "[ComCat](https://doi.org/10.5066/F7MS3QZH) · [Scientific sources](../REFERENCES.md) · "
                "[Reference comparisons](../reference_results/README.md) · [Handoff](../README_prompt.md) · [Print index](../pdfs/catalog_results/README.pdf)"
            ),
            "Select any column heading to sort the table.",
        ]
    )
    columns = (("date", "Date (UTC)"), ("earthquake", "Earthquake"), ("magnitude", "Mag"), ("figures", "Figures"), ("movies", "Movies"))
    introduction = []
    for paragraph in lines:
        introduction.extend((paragraph, ""))
    sortable_catalog(SITE, introduction, columns, entries)
    print_docs(["catalog_results/README.md"])
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--year")
    parser.add_argument("--event", help="Exact frozen event name")
    parser.add_argument("--index-only", action="store_true")
    args = parser.parse_args()
    with (ROOT / "catalog/events.csv").open() as f:
        rows = list(csv.DictReader(f))
    SITE.mkdir(exist_ok=True)
    with lock(STATE / "catalog-media.lock"):
        ledger_path = STATE / "catalog-media-stamps.json"
        ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {}
        pending = {}
        edition = STATE / "native-catalog-rerun"
        since = edition.stat().st_mtime_ns if edition.exists() else None
        for row in rows:
            name = row["event_name"]
            if (
                args.index_only
                or args.year
                and name[:4] != args.year
                or args.event
                and name != args.event
            ):
                continue
            report = RESULTS / "progress" / (name + ".tsv")
            if since is not None and (not report.exists() or report.stat().st_mtime_ns < since):
                continue
            info = receipt(name)
            if info.get("state") in {"imaged", "no usable array", "provider-limited acquisition", "acquisition failed"}:
                stamp = input_stamp(row, info)
                page = event_path(name) / "README.md"
                if (
                    ledger.get(name) != stamp
                    or not page.exists()
                    or not (PRINT / name[:4] / name / "README.pdf").is_file()
                ):
                    pending[name] = stamp
        if pending:
            with ProcessPoolExecutor(max_workers=args.jobs) as pool:
                for name in pool.map(
                    prepare, (r for r in rows if r["event_name"] in pending)
                ):
                    if name:
                        ledger[name] = pending[name]
            write(ledger_path, json.dumps(ledger))
        counts = catalog_index(rows)
        print(dict(counts), f"{len(pending)} event pages updated", flush=True)


if __name__ == "__main__":
    main()
