"""Render the three live text reports and the marked summary in the repository README."""
from collections import defaultdict
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from git_reports import SENSITIVE
from pdf_docs import write_pdfs
from limits import HERE, REPO, save_text


METHOD_NAMES = {"bp": "Backprojection", "music": "MUSIC", "cs": "Compressive sensing", "cmt": "Multi-CMT"}


def product_counts():
    """Count distinct event/method products on this host, including early development layouts."""
    data = Path(os.environ.get("RUPTURE_DATA", REPO.parent / "data")).resolve()
    results = data.parent / "results"
    lines = []
    for phase in ("development", "catalog"):
        base = results / phase
        found = defaultdict(set)
        plotted = 0
        products = 0
        for pattern in ("*/*/summary.json", "*/*/*/summary.json"):
            for file in base.glob(pattern):
                event = file.relative_to(base).parts[0]
                name = file.parent.name
                if name in METHOD_NAMES and (file.parent/"rupture.png").is_file():
                    found[name].add(event)
                    products += 1
                    if all((file.parent / "figures" / item).is_file() for item in ("stations.png", "waveforms.png", "stations.csv")):
                        plotted += 1
        totals = ", ".join(f"{label} {len(found[key])}" for key,label in METHOD_NAMES.items())
        lines.append(f"  {phase.capitalize()} event IDs with a summary and rupture figure: {totals}.")
        lines.append(f"  {phase.capitalize()} method results with a station map, waveforms and roster: {plotted}/{products}.")
    count = sum(1 for _ in (data/"longperiod").glob("*/observed.npz"))
    lines.append(f"  Long-period observation sets prepared for CMT fitting: {count}.")
    return lines


def attempt_lines():
    """Read bounded public fields from job records. An open log may survive an interrupted job."""
    root = Path(os.environ.get("RUPTURE_DATA", REPO.parent / "data")).resolve().parent / "results"
    catalog = REPO / "catalog" / "events.csv"
    if not catalog.is_file():
        return []
    with catalog.open() as src:
        events = {}
        for row in csv.DictReader(src):
            label = row.get("event_name") or row.get("reference") or row["id"]
            for key in (row["id"], label):
                events[key] = (row["id"], label)
    pending, finished = [], []
    for log in (root / "attempts").glob("*/*.log"):
        event, method = log.parent.name, log.stem
        if event not in events or method not in METHOD_NAMES:
            continue
        identifier, label = events[event]
        name = f"{label} / {METHOD_NAMES[method]}"
        try:
            logged = log.stat().st_mtime
            outcome = log.with_suffix(".json")
            if not outcome.exists() or outcome.stat().st_mtime < logged:
                pending.append((logged, name))
                continue
            item = json.loads(outcome.read_text())
            if item.get("method") != method or item.get("event") != identifier:
                continue
            status = "finished" if item["returncode"] == 0 else "requires review"
            finished.append((logged, name + " — " + status))
        except (OSError, ValueError, KeyError):
            continue
    lines = []
    for heading, entries, count in (("Started with no recorded outcome", pending, 6),
                                    ("Latest recorded method outcomes", finished, 4)):
        if entries:
            lines.append("  " + heading)
            for timestamp, name in sorted(entries, reverse=True)[:count]:
                clock = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
                lines.append(f"    {clock}  {name}")
    return lines


def work_section(state, generated):
    detail = state.get("work_detail", {})
    lines = ["4. Very detailed status", "Snapshot: " + generated,
             "Operator notes last revised: " + detail.get("revised","not recorded"),
             "", "Products present at this snapshot", *product_counts()]
    attempts = attempt_lines()
    if attempts:
        lines.extend(["", "Reference and catalog attempts on this host", *attempts])
    for key, heading in (("current","Current work and next checkpoints"),
                         ("resolved","Ambiguities resolved and why"),
                         ("assumptions","Working assumptions and limitations"),
                         ("decisions","Operator decisions and triggers")):
        lines.extend(["",heading])
        lines.extend("  - "+entry for entry in detail.get(key,[]))
    lines.extend(["", "  DECISIONS.md records decision options and working defaults.",
                  "  validation/ contains measured checks. An image or an attempted run alone does not establish validation."])
    return lines


def publish(*, state, lines, summary_length, limits, generated, next_refresh):
    summary = lines[1:summary_length]
    methods = state["methods"]
    cap_text = ", ".join(f"{key}={value:g}" for key, value in sorted(limits.items())) or "unavailable"
    host = "Host memory sample unavailable."
    try:
        mem = dict(row.split(":", 1) for row in Path("/proc/meminfo").read_text().splitlines())
        total = int(mem["MemTotal"].split()[0]) * 1024 / 1e9
        available = int(mem["MemAvailable"].split()[0]) * 1024 / 1e9
        host = (f"Host RAM at snapshot: {total:.1f} GB total, {available:.1f} GB available; "
                f"{max(0, available - .2*total):.1f} GB of additional headroom to 80%.")
    except (OSError, KeyError, ValueError):
        pass
    goal = ("Compare four methods for imaging earthquake ruptures against published events, then "
            "attempt all methods on every global M7.0+ earthquake since 2000.")
    method_lines = [f"  {m['name']} — {m['status']}. Check: {m['check']}" for m in methods]
    recent = state["last_milestone"]
    medium = [
        "Goal: " + goal, "Completed: " + recent, "Next: " + state["next_milestone"],
        "Elapsed forecast: " + state["remaining_elapsed"], "",
        "Methods, in development order", *method_lines,
    ]
    details = [
        "Catalog and validation",
        "  Planning inventory: 401 events through 2026-12-01. Nine development cases leave 392 other attempts.",
        "  References: Sumatra (2004 and 2012), Wenchuan, Tohoku, Maule, Myanmar, Türkiye, Palu and Illapel.",
        "  Record event ID, stations, time windows, method settings, quality, outcome and output paths.",
        "  Log insufficient coverage and failed attempts. Keep each method's eligible-event denominator.",
        "  Serialize all requests. Wait 0.05 s before each, including metadata. Limit each metadata/waveform bulk POST to 200 rows.",
        "  On suspected silent blocking, probe a known one-minute waveform first. Only an empty control starts the 330 s cooldown.",
        "  Assess F-net with full and thinned North American array results, then test the Japanese array on Chignik.",
        "  Match map bounds and x/y limits across methods. Record the origin, units, bands and station differences.",
        "  Apply SNR and MCCC quality cuts before thinning. Test larger arrays through all eligible stations;",
        "  50 and 100 are comparison points. Prioritize M7.5+ cases. Record resolution gains and wall time.",
        "", "Local resources",
        "  " + host, "  Active limits: " + cap_text + ". GB is decimal.",
        "  Reserve memory for each command and its children. Current free RAM is shared by every job.",
        "  " + state["local_capacity_estimate"],
        "  Typical disk estimate: 265 GiB peak on one volume, 318 GiB with margin; the heavy case can exceed the cap.",
        "", "Compute and spending",
        "  " + state["reasoning_plan"], "  " + state["cluster_status"],
        "  AI dollars use local Astra token records and estimated cache pricing. Elapsed AI excludes logged tool waits.",
        "  Local CPU-hours are kernel CPU time; peak busy CPUs are sampled. The peak RAM counter covers all instrumented workers.",
        "  Tillicum jobs have separate Slurm accounting and UW charges. No cluster usage is inferred from local counters.",
        "", "Evidence and handoff",
        "  metaprompt.md contains the scientific specification and literature. rupture-imaging-estimate.xlsx contains the budget assumptions.",
        "  TILLICUM.md contains the Slurm commands, resource calculations and one-versus-ten GPU comparison.",
        "  Live reports share this snapshot. Next regular refresh: " + next_refresh + ".",
    ]
    detailed = ["1. High-level status", lines[0], state["phase"], state["progress"], *summary,
                "", "2. Medium-level status", *medium, "", "3. Detailed status", *details,
                "", *work_section(state, generated)]
    handoff = [
        "RUPTURE IMAGING — HANDOFF PROMPT", "Snapshot: " + generated,
        "", goal, state["phase"], state["progress"], *summary, "",
        "Resume in the agentic_coding_rupture_imaging checkout. Read AGENTS.md, USAGE_CAP.txt and",
        "metaprompt.md first. Check live status against this timestamp. Continue from verified outputs.",
        "Last milestone: " + recent, "Next milestone: " + state["next_milestone"],
        "Scientific work authorization: " + state["science_authorization"],
        "Tillicum status: " + state["cluster_status"], "",
        "Check local read/write access and retrieve a known waveform through the guarded acquisition path.",
        "Use EarthScope FedCatalog and EIDA routing for station metadata and waveforms at multiple data centers.",
        "Before every request wait 0.05 s. Bulk metadata and waveform POSTs take at most 200 rows; serialize across jobs.",
        "On unexpected empty data, probe a known one-minute waveform first. Only an empty control starts the 330 s cooldown.",
        "Read the measured Chignik and Tohoku subset results in guides/backprojection.md before interpreting Japanese array locations.",
        "For BP cull on SNR and MCCC before selection. Test adaptive counts including all usable sites.",
        "Treat 50 and 100 as comparison points. Extend dense M7.5+ arrays when resolution or stability improves.",
        "Save stations.png, waveforms.png and stations.csv in each method’s figures directory.",
        "Reuse event map bounds, time/distance axes and compatible stations. Read the four illustrated guides in guides/.",
        "Develop in this order and compare to the source papers before expanding to the catalog:",
        *method_lines, "",
        "Benchmark 1 vs 4 CPUs on a few references only. Include linear and default square-root stacks,",
        "array response functions, record sections, shared-scale maps, rupture-speed plots and final animations.",
        "Retain diagnostics, quality flags and a reason for each failed attempt. Package code, docs, figures,",
        "movies and the result index as specified in metaprompt.md. Keep scientific Python readable for a Fortran-trained seismologist.",
        "", "Live resource rules: " + cap_text + ". Reserve aggregate job RAM, including children and concurrent",
        "arrays. Keep 20% of host RAM and CPU available after accounting for other users. Consult AGENTS.md",
        "and TILLICUM.md for local admission and Slurm array limits. Ask before exceeding the AI budget.",
        state["reasoning_plan"], "Estimated remaining calendar time: " + state["remaining_elapsed"],
        "", "Write work to this repository. Update the milestone state and evidence paths as you go.",
        "Read section 4 of STATUS_detailed.txt for current steps, assumptions and evidence. Read DECISIONS.md for operator choices.",
        "This prompt refreshes every ten minutes without model calls. GitHub shows the most recently pushed snapshot.",
    ]
    documents = {}
    for name, content in (("STATUS.txt", lines), ("STATUS_detailed.txt", detailed), ("README_prompt", handoff)):
        documents[name] = "\n".join(content) + "\n"

    readme = REPO / "README.md"
    warning = HERE / "public-report-warning.txt"
    if readme.is_symlink():
        save_text(warning, "README.md is a symlink; publication paused.\n")
        return {}
    original = readme.read_text()
    start, stop = "<!-- status:start -->", "<!-- status:end -->"
    before, marker, rest = original.partition(start)
    _, end, after = rest.partition(stop)
    if marker and end:
        block = [start, "", "## Current status", "", state["phase"] + " " + state["progress"],
                 "", "Snapshot at " + generated + ".", "", "```text", *summary, "```", "",
                 "Next milestone: " + state["next_milestone"], "", stop]
        documents["README.md"] = before + "\n".join(block) + after
    for name, content in documents.items():
        if (REPO / name).is_symlink() or SENSITIVE.search(content):
            # Keep private state and the previous safe snapshot intact.
            save_text(warning, f"Review public fields for {name}; publication paused.\n")
            return {}
    for name, content in documents.items():
        save_text(REPO / name, content, mode=0o644)
    warning.unlink(missing_ok=True)
    return {**documents, **write_pdfs(documents)}
