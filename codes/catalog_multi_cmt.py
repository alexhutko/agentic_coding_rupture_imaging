"""Multi-CMT for every catalog earthquake of M7.5 and larger: run, then write the pages.

    python catalog_multi_cmt.py run WORK --cpus 8      # solutions in WORK/results/multi-cmt
    python catalog_multi_cmt.py pages WORK             # guides/multi-cmt/events and solutions.tsv
    python catalog_multi_cmt.py link WORK              # one line on each earthquake page

Grade D is left out: it is listed with its reasons, without a page.
"""

import os

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(name, "1")  # one earthquake per process

import argparse
import csv
import pickle
import re
import shutil
import tempfile
from multiprocessing import Pool
from pathlib import Path

import cmt_sources
from cmt_figures import place_name
from cmt_records import prepare
from run_multi_cmt import global_cmt, write_tables

REPO = Path(__file__).resolve().parents[1]
PAGES = REPO / "guides/multi-cmt/events"
REFERENCE = REPO / "validation/multi-cmt/global_cmt.tsv"
NUMBER = {1: "One source", 2: "Two sources", 3: "Three sources", 4: "Four sources", 5: "Five sources"}


def earthquakes():
    with (REPO / "catalog/events.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if float(r["mag"]) >= cmt_sources.LEAST_MAGNITUDE]
    return sorted(rows, key=lambda r: -float(r["mag"]))


def solution_file(work, event):
    return Path(work) / "results/multi-cmt" / (event["event_name"] + ".pkl")


def run_one(job):
    """Solve one earthquake from records on disk. Keep the result, or the reason for having none."""
    event, work = job
    name, file = event["event_name"], solution_file(work, event)
    if file.is_file():
        return name, "done before"
    record_file = Path(work) / "data/multicmt/displacement" / f"{name}_{cmt_sources.MINUTES}min.npz"
    try:
        if not record_file.is_file():
            prepare(event, [Path(work) / "data/wphase-gsn" / name], record_file,
                    record_end_s=60 * cmt_sources.MINUTES, minimum_stations=1)
        records, green, models, best, facts = cmt_sources.solve(event, record_file, Path(work) / "data/multicmt/greens")
        result = dict(records=records, models=models, best=best, facts=facts)
        text = f"{models[best].count} source(s), grade {facts['grade']}"
    except ValueError as exc:
        if not re.match(r"Only \d+ ", str(exc)):
            raise
        text = f"too few stations with clear records ({re.findall(r'[0-9]+', str(exc))[0]})"
        result = dict(reason=text)
    file.parent.mkdir(parents=True, exist_ok=True)
    temporary = file.with_suffix(".part")
    temporary.write_bytes(pickle.dumps(result))
    temporary.replace(file)
    return name, text


def run(work, cpus):
    with Pool(cpus, maxtasksperchild=2) as pool:
        for k, (name, text) in enumerate(pool.imap_unordered(run_one, [(e, work) for e in earthquakes()]), 1):
            print(k, name, text, flush=True)


def name_of(event):
    return f"{event['utc'][:10]}   M{float(event['mag']):.1f} {place_name(event)}"


def page(event, folder, settings, movie):
    """One short page: the sources, how steady they are, and the test at left-out stations."""
    name = event["event_name"]
    stem = name + "_multi_cmt"
    with (folder / "centroids.tsv").open() as f:
        sources = [r for r in csv.DictReader(f, delimiter="\t") if r["model"] == settings["preferred"]]
    lines = ["| Source | Time (s) | East (km) | North (km) | Share of the moment |", "|---|---:|---:|---:|---:|"]
    lines += [f"| {r['source']} | {float(r['centroid_s']):.0f} | {float(r['east_km']):.0f} | {float(r['north_km']):.0f}"
              f" | {100 * float(r['share']):.0f}% |" for r in sources]
    lost = settings["letters_lost_for"]
    reason = "" if lost == "-" else f" Letters lost: {lost}."
    far = settings.get("km_from_Global_CMT")
    other = f" The center is {far} km from the Global CMT, and Mw differs by {settings['Mw_minus_Global_CMT']}." if far else ""
    files = [f"[Figure]({stem}.pdf)", f"[Stations]({stem}_stations.pdf)"]
    files += [f"[Movie]({stem}.mp4)"] if movie else []
    files += ["[Moment tensors](centroids.tsv)", "[All numbers of sources tried](models.tsv)"]
    (folder / "README.md").write_text(f"""# {name_of(event)} · multi-CMT

**{NUMBER[len(sources)]}. Grade {settings['grade']}. Mw {settings['Mw']}.**{reason}{other}

![Sources, moment rate and the test of their number]({stem}.png)

*Beachballs: the sources, colored by time, with the area showing the moment. White circles: the same source found with each half of the stations. Star: hypocenter. Diamond: Global CMT, which is not used in the search. Lower right: how well each half of the stations predicts the other, for each number of sources.*

{chr(10).join(lines)}

## Does it predict stations that were left out?

![Stations, and observed and predicted displacement]({stem}_stations.png)

*Displacement at {settings['period_short_s']}–{settings['period_long_s']} s, predicted from the other half of the stations. 100% is a perfect fit.*

{' · '.join(files)} · [How it works, and the grades](../../../multi-cmt.md)
""")


def write_one(job):
    event, work = job
    name, file = event["event_name"], solution_file(work, event)
    if not file.is_file():
        return None
    result = pickle.loads(file.read_bytes())
    if "reason" in result:
        count = re.findall(r"[0-9]+", result["reason"])[0]
        return event, None, f"too few stations with clear records ({count})", []
    from cmt_figures import render
    from cmt_inversion import Greens

    records, models, best, facts = (result[k] for k in ("records", "models", "best", "facts"))
    known = global_cmt(event, REFERENCE)
    with tempfile.TemporaryDirectory(dir=file.parent) as temporary:
        folder = Path(temporary)
        settings = write_tables(folder, event, records, models, best, facts, known)
        with (folder / "centroids.tsv").open() as f:
            sources = [r for r in csv.DictReader(f, delimiter="\t") if r["model"] == best]
        if facts["grade"] != "D":
            green = Greens(Path(work) / "data/multicmt/greens", facts["periods"])
            render(folder, event, records, green, models, best, facts, settings, known)
            page(event, folder, settings, models[best].count > 1)
            target = PAGES / name
            target.mkdir(parents=True, exist_ok=True)
            for f in folder.iterdir():
                shutil.copy(f, target / f.name)
    return event, settings, "", sources


def pages(work, cpus):
    """Write a page for every solution with grade A, B or C, and one table of all."""
    with Pool(cpus, maxtasksperchild=4) as pool:
        done = [r for r in pool.imap(write_one, [(e, work) for e in earthquakes()]) if r]
    with (PAGES.parent / "solutions.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("event", "magnitude", "grade", "letters_lost_for", "stations", "fit_left_out_percent", "Mw",
                         "km_from_Global_CMT", "source", "latitude", "longitude", "depth_km", "time_s",
                         "half_duration_s", "share", "moment_Nm", "Mrr_Nm", "Mtt_Nm", "Mpp_Nm", "Mrt_Nm", "Mrp_Nm",
                         "Mtp_Nm"))
        for event, settings, reason, sources in done:
            first = [event["event_name"], event["mag"]]
            if settings is None:
                writer.writerow(first + ["-", "no solution: " + reason] + ["-"] * 18)
                continue
            if settings["grade"] == "D":  # left out: no sources are given
                sources = [dict.fromkeys(("source", "latitude"), "-")]
            for r in sources:
                writer.writerow(first + [
                    settings["grade"], settings["letters_lost_for"], settings["stations"],
                    f"{100 * float(settings['fit_left_out_stations']):.0f}", settings["Mw"],
                    settings.get("km_from_Global_CMT", "-"),
                    *[r.get(k, "-") for k in ("source", "latitude", "longitude", "depth_km", "centroid_s",
                                              "half_duration_s", "share", "scalar_moment_Nm", "Mrr_Nm", "Mtt_Nm",
                                              "Mpp_Nm", "Mrt_Nm", "Mrp_Nm", "Mtp_Nm")]])
    index(done)
    grades = [s["grade"] if s else "none" for _, s, _, _ in done]
    print({g: grades.count(g) for g in sorted(set(grades))})


def index(done):
    """One table of all earthquakes, largest first, and what was left out."""
    lines = ["# Multi-CMT solutions, M7.5 and larger", "",
             "Largest first. The shares of the moment are in parentheses. "
             "[Method and grades](../../multi-cmt.md) · [One table with all moment tensors](../solutions.tsv)", "",
             "| Earthquake | Grade | Mw | Sources: time after origin |", "|---|---|---:|---|"]
    out = []
    for event, settings, reason, sources in done:
        if settings is None or settings["grade"] == "D":
            out.append(f"- **{name_of(event)}:** " + (reason or f"grade D ({settings['letters_lost_for']})"))
            continue
        times = ", ".join(f"{float(r['centroid_s']):.0f} s" + (f" ({100 * float(r['share']):.0f}%)" if len(sources) > 1 else "")
                          for r in sources)
        lines.append(f"| [{name_of(event)}]({event['event_name']}/README.md) | {settings['grade']} | {settings['Mw']} | {times} |")
    lines += ["", "## Left out", "", *out]
    (PAGES / "README.md").write_text("\n".join(lines) + "\n")


def event_line(name, table=None):
    """One line for an earthquake page: the number, time and grade of the sources, or why there are none."""
    with (table or PAGES.parent / "solutions.tsv").open() as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["event"] == name]
    if not rows:
        return ""
    if rows[0]["source"] == "-":
        why = rows[0]["letters_lost_for"]
        return f"Multi-CMT: {'left out, grade D: ' if rows[0]['grade'] == 'D' else ''}{why}."
    times = [f"{float(r['time_s']):.0f} s ({100 * float(r['share']):.0f}%)" for r in rows]
    text = "one source at " + times[0].split(" (")[0] if len(times) == 1 else (
        f"{NUMBER[len(times)].lower()}, at " + ", ".join(times[:-1]) + " and " + times[-1] + " of the moment")
    return (f"[Multi-CMT, grade {rows[0]['grade']}: {text}]"
            f"(../../../../guides/multi-cmt/events/{name}/README.md)")


def link_pages():
    """Put the line on the pages of the earthquakes that are already published."""
    changed = []
    for event in earthquakes():
        name = event["event_name"]
        file = REPO / "catalog_comparisons" / name[:4] / name / "full/README.md"
        line = event_line(name)
        if not line or not file.is_file():
            continue
        old = file.read_text()
        text = re.sub(r"\n*(?:\[Multi-CMT[^\n]*|Multi-CMT: [^\n]*)(?=\n|$)", "", old)
        mark = re.search(r"\n\[W-phase magnitude", text)
        text = (text[:mark.start()] + "\n" + line + "\n" + text[mark.start():] if mark
                else text.rstrip() + "\n\n" + line + "\n")
        if text != old:
            file.write_text(text)
            changed.append(str(file.relative_to(REPO)))
    print(len(changed), "earthquake pages linked")
    return changed


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=("run", "pages", "link"))
    p.add_argument("work", type=Path)
    p.add_argument("--cpus", type=int, default=4)
    a = p.parse_args()
    if a.step == "run":
        run(a.work, a.cpus)
    elif a.step == "pages":
        pages(a.work, a.cpus)
    else:
        link_pages()
