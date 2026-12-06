"""Compare N=1, 2 and 3 on the same stations in every published full-preset array.

Run inside the canonical checkout. Each year uses one resource reservation,
reopens the archived P alignment and needs no network data. Commit by year so
completed figures can be read while the rest of the catalog runs.
"""

import argparse
import csv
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


def year_figures(year, publish):
    with (REPO / "catalog/events.csv").open() as stream:
        events = [r for r in csv.DictReader(stream) if r["utc"].startswith(year)]
    dest = OUTPUT / year
    dest.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {year} · Effect of the BP stacking root",
        "",
        "Each row compares N=1, 2 and 3 on identical aligned seismograms. The catalog uses N=2. "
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
            if not all(
                p.is_file() and p.stat().st_size > 0 for p in expected
            ) or not current_root_roster(expected[-1], roster):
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
                subprocess.run(cmd, check=True)
            if not current_root_roster(expected[-1], roster):
                raise ValueError(
                    f"Root comparison stations do not match the published array {name}/{array}"
                )
            with expected[-1].open() as f:
                n = sum(1 for _ in csv.DictReader(f, delimiter="\t"))
            png, pdf, peaks, stations = [p.relative_to(dest) for p in expected]
            lines.append(
                f"| [{label}]({event_url}) | {array_name(array)} | {n} | [Figure]({png}) · [PDF]({pdf}) | [Peak tracks]({peaks}) · [Stations]({stations}) |"
            )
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
    parser.add_argument("--year")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.year == "index":
        catalog_index(args.publish)
        return
    if args.year:
        year_figures(args.year, args.publish)
        return
    with (REPO / "catalog/events.csv").open() as f:
        events = list(csv.DictReader(f))
    years = sorted({row["utc"][:4] for row in events})
    # The largest matrices are formed on great earthquakes; use the same
    # reservation as a published full array for those years.
    from resource_monitoring.paired_catalog import memory_for_event

    memory = {
        y: max(memory_for_event(row) for row in events if row["utc"][:4] == y)
        for y in years
    }
    logs = STATE / "bp-roots-catalog"
    logs.mkdir(parents=True, exist_ok=True)

    def one(year):
        cmd = [
            "nice",
            "-n",
            "10",
            sys.executable,
            str(REPO / "resource_monitoring/resources.py"),
            "--wait",
            "--cpus",
            "1",
            "--ram-gb",
            str(memory[year]),
            "--",
            sys.executable,
            __file__,
            "--year",
            year,
        ]
        if args.publish:
            cmd.append("--publish")
        with (logs / (year + ".log")).open("a") as log:
            rc = subprocess.run(
                cmd,
                cwd=REPO,
                stdout=log,
                stderr=subprocess.STDOUT,
                env=dict(
                    os.environ,
                    OPENBLAS_NUM_THREADS="1",
                    OMP_NUM_THREADS="1",
                    NUMBA_NUM_THREADS="1",
                ),
            ).returncode
        return year, rc

    with ThreadPoolExecutor(
        max_workers=max(1, min(args.jobs, int(caps()["CPUS"])))
    ) as pool:
        results = list(pool.map(one, years))
    failed = [year for year, rc in results if rc]
    if failed:
        raise SystemExit("See year logs for " + ", ".join(failed))


if __name__ == "__main__":
    main()
