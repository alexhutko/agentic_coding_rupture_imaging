"""Compare N=1, 2 and 3 on the same stations in every published full-preset array.

Each earthquake reuses the archived P alignment and reserves one CPU. Once
its figures and movies are complete, the annual index links every array.
"""

import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import PROJECT, REPO, STATE, caps, write, lock
from resource_monitoring.print_docs import print_docs
from resource_monitoring.publish_catalog import git_release

sys.path.insert(0, str(REPO / "codes"))
from comparison_figures import calculated_magnitude
from bp_params import event_place
from bp_plots import array_name

OUTPUT = REPO / "validation/bp-roots/catalog"


def catalog_index(publish):
    """Link completed years and count the station groups on each page."""
    with lock(STATE / "bp-root-index.lock"):
        with (REPO / "catalog/events.csv").open() as stream:
            years = sorted({r["utc"][:4] for r in csv.DictReader(stream)})
        lines = [
            "# Catalog comparison of BP stacking roots",
            "",
            "Signed N=1, N=2 and N=3 stacks use the same accepted stations, P shifts, weights, grid and time slices. "
            "Each panel uses its own peak power scale. [Method and reference examples](../README.md)",
            "",
            "| Year | Earthquakes with images | Arrays |",
            "|---|---:|---:|",
        ]
        for year in years:
            page = OUTPUT / year / "README.md"
            if not page.exists():
                lines.append(f"| {year} | In progress | — |")
                continue
            folders = list((OUTPUT / year).glob("*/*/*_BP_root_stations.tsv"))
            lines.append(
                f"| [{year}]({year}/README.md) | {len({p.parent.parent for p in folders})} | {len(folders)} |"
            )
        dest = OUTPUT / "README.md"
        write(dest, "\n".join(lines) + "\n", 0o644)
        rel = str(dest.relative_to(REPO))
        print_docs([rel])
        if publish:
            git_release(
                [rel, str(Path("pdfs") / Path(rel).with_suffix(".pdf"))],
                "Index published BP stacking-root comparisons by year",
            )


def current_root_roster(output, reference):
    """Redo an existing comparison if its stations, P shifts or weights changed."""
    if not output.is_file():
        return False
    with reference.open() as stream:
        catalog = {
            r["station"]: r
            for r in csv.DictReader(stream, delimiter="\t")
            if r["trial"] == "common"
        }
    with output.open() as stream:
        used = list(csv.DictReader(stream, delimiter="\t"))
    if {r["station"] for r in used} != catalog.keys():
        return False
    if any(
        abs(float(r["P_shift_s"]) - float(catalog[r["station"]]["aligned_P_shift_s"]))
        > 1e-8
        or abs(float(r["weight"]) - float(catalog[r["station"]]["weight"])) > 1e-8
        for r in used
    ):
        return False
    # CCC is printed in the station table. When only the printed value changed,
    # the stack does not have to be repeated for these already fixed weights.
    if any(r["first_P_CCC"] != catalog[r["station"]]["first_P_CCC"] for r in used):
        import io

        buffer = io.StringIO()
        writer = csv.DictWriter(
            buffer, used[0].keys(), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(
            dict(r, first_P_CCC=catalog[r["station"]]["first_P_CCC"]) for r in used
        )
        write(output, buffer.getvalue(), 0o644)
    return True


def has_peak_amplitude_panel(figure):
    """Older root comparisons plotted migration alone on the lower axes."""
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError

    try:
        with figure.open("rb") as stream:
            page = PdfReader(stream).pages[0]
            return "Relative peak amplitude" in " ".join(page.extract_text().split())
    except (OSError, ValueError, IndexError, PdfReadError):
        return False


def current_movie(movie, magnitude):
    if not movie.is_file():
        return False
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format_tags=title",
            "-of",
            "json",
            str(movie),
        ],
        capture_output=True,
        text=True,
    )
    if probe.returncode:
        return False
    title = json.loads(probe.stdout)["format"].get("tags", {}).get("title", "")
    return title.endswith("Calculated W-phase Mw = " + magnitude)


def year_figures(year, publish, only_event=None, page_only=False):
    with (REPO / "catalog/events.csv").open() as stream:
        events = [
            r
            for r in csv.DictReader(stream)
            if r["utc"].startswith(year)
            and (only_event is None or r["event_name"] == only_event)
        ]
    if only_event is not None and not events:
        raise ValueError(f"Unknown catalog event {only_event}")
    dest = OUTPUT / year
    dest.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {year} · Effect of the BP stacking root",
        "",
        "Each row compares N=1, 2 and 3 on identical aligned seismograms. The catalog uses N=3. "
        "[Method and examples](../../README.md) · [All years](../README.md)",
        "",
        "| Earthquake | Array | N | Maps and radial migration | Measurements |",
        "|---|---|---:|---|---|",
    ]
    for row in events:
        name = row["event_name"]
        aligned = STATE / "full-comparison-catalog/align" / name
        published = REPO / "catalog_comparisons" / year / name / "full"
        official = event_place(
            row["utc"],
            name.split("_", 4)[4].removesuffix("_" + row["id"]).replace("_", " "),
        )
        label = f"{row['utc'][:10]} M{row['mag']} {official}"
        event_url = (
            "../../../.." + "/" + str((published / "README.md").relative_to(REPO))
        )
        local_w = PROJECT / "results/wphase" / name / "magnitudes.tsv"
        ev = {"id": name, "wphase_table": str(local_w)}
        magnitude = calculated_magnitude(ev)
        arrays = sorted(published.glob("*/*_stations.tsv"))
        if not arrays:
            lines.append(f"| [{label}]({event_url}) | No usable array | — | — | — |")
        for roster in arrays:
            array = roster.parent.name
            out = dest / name / array
            prefix = name + "_" + array + "_BP_"
            expected = [
                out / (prefix + item)
                for item in ("roots.png", "roots.pdf", "roots.tsv", "root_stations.tsv")
            ]
            movie = out / (prefix + "roots.mp4")
            if (
                not all(p.is_file() and p.stat().st_size > 0 for p in expected)
                or not current_root_roster(expected[-1], roster)
                or not has_peak_amplitude_panel(out / (prefix + "roots.pdf"))
                or not current_movie(movie, magnitude)
            ):
                if page_only:
                    raise ValueError(
                        f"Missing or outdated BP comparison: {name}/{array}"
                    )
                cmd = [
                    sys.executable,
                    str(REPO / "codes/compare_imaging.py"),
                    name,
                    array,
                    "--event-dir",
                    str(aligned),
                    "--data-dir",
                    str(PROJECT / "data/backprojection" / name),
                    "--out",
                    str(out),
                    "--station-list",
                    str(roster),
                    "--trace-policy",
                    "bp",
                    "--auto-sebp-dir",
                    str(PROJECT / "data/calibrations"),
                    "--bp-root-comparison",
                    "--spacing-km",
                    "2",
                    "--ref-step",
                    "1",
                    "--step",
                    "1",
                ]
                if local_w.is_file():
                    cmd.extend(["--wphase-table", str(local_w)])
                subprocess.run(cmd, check=True)
            if not current_root_roster(expected[-1], roster):
                raise ValueError(
                    f"Root comparison stations do not match the published array {name}/{array}"
                )
            with expected[-1].open() as f:
                n = sum(1 for _ in csv.DictReader(f, delimiter="\t"))
            png, pdf, peaks, stations = [p.relative_to(dest) for p in expected]
            lines.append(
                f"| [{label}]({event_url}) | {array_name(array)} | {n} | [Figure]({png}) · [PDF]({pdf}) · [Movie]({movie.relative_to(dest)}) | [Peak tracks]({peaks}) · [Stations]({stations}) |"
            )
    if only_event is not None:
        return
    page = dest / "README.md"
    write(page, "\n".join(lines) + "\n", 0o644)
    page_path = str(page.relative_to(REPO))
    print_docs([page_path])
    if publish:
        git_release(
            [
                str(dest.relative_to(REPO)),
                str(Path("pdfs") / Path(page_path).with_suffix(".pdf")),
            ],
            f"Publish {year} comparison of BP stacking roots on matched stations",
        )

    catalog_index(publish)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--year")
    scope.add_argument(
        "--event", help="Compute one earthquake named in catalog/events.csv"
    )
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument(
        "--page-only",
        action="store_true",
        help="Check existing figures and link all arrays for this year",
    )
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.page_only and not args.year:
        parser.error("--page-only requires --year")
    if args.event:
        directory = STATE / "bp-roots-catalog/events"
        directory.mkdir(parents=True, exist_ok=True)
        with lock(directory / (args.event + ".lock")):
            year_figures(args.event[:4], False, only_event=args.event)
        return
    if args.year == "index":
        catalog_index(args.publish)
        return
    if args.year:
        year_figures(args.year, args.publish, page_only=args.page_only)
        return

    from resource_monitoring.paired_catalog import memory_for_event

    with (REPO / "catalog/events.csv").open() as stream:
        events = sorted(csv.DictReader(stream), key=lambda r: -float(r["mag"]))
    years = sorted({row["utc"][:4] for row in events})
    logs = STATE / "bp-roots-catalog"
    (logs / "events").mkdir(parents=True, exist_ok=True)
    workers = max(1, min(args.jobs, int(caps()["CPUS"])))

    def guarded(arguments, memory, logfile):
        command = [
            "nice",
            "-n",
            "10",
            sys.executable,
            str(REPO / "resource_monitoring/resources.py"),
            "--wait",
            "--cpus",
            "1",
            "--ram-gb",
            str(memory),
            "--",
            sys.executable,
            __file__,
            *arguments,
        ]
        with logfile.open("a") as log:
            subprocess.run(
                command,
                cwd=REPO,
                check=True,
                stdout=log,
                stderr=subprocess.STDOUT,
                env=dict(
                    os.environ,
                    OPENBLAS_NUM_THREADS="1",
                    OMP_NUM_THREADS="1",
                    NUMBA_NUM_THREADS="1",
                ),
            )

    def one_event(row):
        name = row["event_name"]
        guarded(
            ["--event", name], memory_for_event(row), logs / "events" / (name + ".log")
        )

    def one_page(year):
        arguments = ["--year", year, "--page-only"]
        if args.publish:
            arguments.append("--publish")
        guarded(arguments, 3, logs / (year + ".log"))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(one_event, events))
    with ThreadPoolExecutor(max_workers=min(workers, 4)) as pool:
        list(pool.map(one_page, years))


if __name__ == "__main__":
    main()
