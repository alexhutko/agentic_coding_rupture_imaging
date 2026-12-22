"""Read local accounting records and publish the agreed public status every ten minutes.

The once-a-minute system timer checks for cap edits locally. Automatic reports
are published at :00, :10, :20, :30, :40 and :50. Only the four fixed reports and their PDFs may
be included in an automatic commit. Repository content changes are reviewed separately.
"""

from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import subprocess
import sys
import time
import textwrap

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import (
    REPO,
    PROJECT,
    STATE,
    LIMITS,
    caps,
    check_totals,
    disk_usage,
    lock,
    store,
    write,
)
from resource_monitoring.print_docs import print_docs, wrap_lines, TEXT_TITLES
from resource_monitoring import claude_usage
from resource_monitoring.resources import account, active_reservations, cpu_allocation_by_nice, headroom, reading

LIVE = ("STATUS.txt", "STATUS_detailed.txt", "README_prompt", "README.md")
LIVE_PATHS = list(LIVE) + [str(Path(n).with_suffix(".md")) for n in TEXT_TITLES] + ["pdfs/" + str(Path(n).with_suffix(".pdf")) for n in (*LIVE, "USAGE_CAP.txt")]
STATUS = STATE / "restart.json"
SCHEDULE = STATE / "restart-schedule.json"


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def utc_and_local(t):
    """The time in UTC and in the host's local time zone (investigator request, 17 December 2026)."""
    return f"{iso(t)} | {datetime.fromtimestamp(t).astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}"


def ai_usage(info):
    """Price project responses once by response ID. Estimate active model time excluding tool waits."""
    home = Path.home()
    with sqlite3.connect(
        (home / ".codex/state_5.sqlite").as_uri() + "?mode=ro", uri=True
    ) as db:
        sessions = db.execute(
            "SELECT id, cwd, rollout_path FROM threads WHERE created_at>=? OR id=?",
            (info["tracking_since"], info["planning_thread"]),
        ).fetchall()
    seen = set()
    hours = defaultdict(float)
    dollars_by_level = defaultdict(float)
    by_day = {}
    responses = Counter()
    tok = Counter()                     # tokens of the priced responses: input, cache read, cache write, output
    total = 0.0
    latest = 0.0
    missing = 0
    for thread, cwd, filename in sessions:
        if thread != info["planning_thread"] and (
            not cwd or not Path(cwd).resolve().is_relative_to(PROJECT)
        ):
            continue
        if not filename or not Path(filename).is_file():
            missing += 1
            continue
        pending = set()
        effort, tier, model = defaults = ("unknown", "standard", "")
        running = False
        elapsed = 0.0
        last = 0.0
        with open(filename, "rb") as f:
            for raw in f:
                if not raw.endswith(b"\n") or not any(
                    k in raw
                    for k in (
                        b"token_usage_record",
                        b"turn_context",
                        b"thread_settings_applied",
                        b"task_started",
                        b"task_complete",
                        b"turn_aborted",
                        b"function_call",
                        b"custom_tool_call",
                    )
                ):
                    continue
                event = json.loads(raw)
                payload = event.get("payload", {})
                kind = payload.get("type", event["type"])
                ts = datetime.fromisoformat(
                    event["timestamp"].replace("Z", "+00:00")
                ).timestamp()
                if running and not pending:
                    elapsed += max(0, ts - last)
                last = ts
                if kind == "turn_context":
                    model = payload.get("model", model)
                    effort = payload.get("effort") or effort
                elif kind == "thread_settings_applied":
                    cfg = payload["thread_settings"]
                    default_tier = {"priority": "fast", "default": "standard"}.get(
                        cfg.get("service_tier"), cfg.get("service_tier") or "standard"
                    )
                    # A mid-turn settings update applies to the next turn. The
                    # active turn retains the model and effort in its turn_context.
                    defaults = (
                        cfg.get("reasoning_effort") or defaults[0],
                        default_tier,
                        cfg.get("model") or defaults[2],
                    )
                    if not running:
                        effort, tier, model = defaults
                elif kind == "task_started":
                    effort, tier, model = defaults
                    running = True
                    elapsed = 0.0
                    pending.clear()
                elif kind in ("task_complete", "turn_aborted"):
                    running = False
                elif kind in ("function_call", "custom_tool_call"):
                    pending.add(payload.get("call_id"))
                elif kind in ("function_call_output", "custom_tool_call_output"):
                    pending.discard(payload.get("call_id"))
                elif (
                    kind == "token_usage_record" and payload.get("thread_id") == thread
                ):
                    rid = payload["response_id"]
                    if rid not in seen:
                        seen.add(rid)
                        hours[effort + "." + tier] += elapsed / 3600
                        if model == "gpt-6.2-astra" and tier in (
                            "standard",
                            "fast",
                            "ultrafast",
                        ):
                            tokens = payload["usage"]
                            read = tokens["cached_input_tokens"]
                            write_cache = tokens.get("cache_write_input_tokens", 0)
                            plain = tokens["input_tokens"] - read - write_cache
                            long = tokens["input_tokens"] > 272000
                            rate = (
                                1
                                if tier == "standard"
                                else 2
                                if tier == "fast"
                                else 3
                                if iso(ts)[:10] < "2027-03-01"
                                else 6
                            )
                            price = (
                                rate
                                * (
                                    (8 * plain + 0.4 * read + 10 * write_cache)
                                    * (2 if long else 1)
                                    + tokens["output_tokens"] * (60 if long else 40)
                                )
                                / 1e6
                            )
                            total += price
                            tok["input"] += plain
                            tok["cache read"] += read
                            tok["cache write"] += write_cache
                            tok["output"] += tokens["output_tokens"]
                            group = effort + "." + tier
                            dollars_by_level[group] += price
                            responses[group] += 1
                            daily = by_day.setdefault(iso(ts)[:10], {}).setdefault(group, {"hours": 0., "dollars": 0., "responses": 0})
                            daily["hours"] += elapsed / 3600
                            daily["dollars"] += price
                            daily["responses"] += 1
                            latest = max(latest, ts)
                        else:
                            missing += 1
                    elapsed = 0.0
    if not latest:
        raise ValueError("No priced local API usage records")
    return dict(
        dollars=total, tokens=dict(tok), hours=dict(hours), dollars_by_level=dict(dollars_by_level),
        priced_responses=dict(responses), daily=by_day, last=latest, unpriced_or_unavailable=missing
    )


def git(*args, env=None):
    # A stalled GitHub connection can close after the server has accepted a
    # push. Repeating the same fast-forward tip is safe under the publisher lock.
    # Readers run between catalog releases. Avoid taking a write lock merely to
    # refresh stat information while a different publisher stages its results.
    env = dict(os.environ if env is None else env, GIT_OPTIONAL_LOCKS="0")
    remote = args[0] in ("ls-remote", "push")
    for attempt in range(4):
        try:
            return subprocess.check_output(
                ["git", *args], cwd=REPO, env=env, text=True, stderr=subprocess.PIPE
            ).strip()
        except subprocess.CalledProcessError as error:
            message = (error.stderr or "").lower()
            temporary = any(reason in message for reason in (
                "connection reset", "connection timed out", "connection closed",
                "could not resolve", "remote end hung up", "unexpected disconnect",
                "stream was not closed cleanly", "http 502", "http 503", "http 504",
            ))
            index_busy = "index.lock" in message and "file exists" in message
            if attempt == 3 or not (index_busy or (remote and temporary)):
                raise
            time.sleep((0.4 if index_busy else 2) * 2**attempt)


def push(tip):
    destination = git("remote", "get-url", "--push", "rupture-reports")
    if (
        destination.split(":")[-1].removesuffix(".git")
        != "alexhutko/agentic_coding_rupture_imaging"
    ):
        raise ValueError("Unexpected deploy-key destination")
    setting = git("config", "--local", "--get", "rupturestatus.sshcommand")
    git(
        "push",
        "rupture-reports",
        tip + ":refs/heads/main",
        env={**os.environ, "GIT_SSH_COMMAND": setting, "GIT_TERMINAL_PROMPT": "0"},
    )
    if git("ls-remote", "origin", "refs/heads/main").split()[0] != tip:
        raise ValueError("Remote revision mismatch")


def publishable_reports(committed_landing, working_landing):
    """Keep the handoff publishing during edits to the scientific landing text."""
    def outside(text):
        text = re.sub(r"(?s)<!-- latest -->.*?<!-- /latest -->", "<!-- latest -->", text)
        start, marker, tail = text.partition("<!-- live -->")
        _, end, after = tail.partition("<!-- /live -->")
        if not marker or not end:
            raise ValueError("Missing live section")
        return start.rstrip(), after.rstrip()

    if outside(committed_landing) != outside(working_landing):
        return [n for n in LIVE_PATHS if n not in {"README.md", "pdfs/README.pdf"}]
    return LIVE_PATHS


def publish():
    if not (STATE / "restart-publish").exists():
        return
    head = git("rev-parse", "HEAD")
    remote = git("ls-remote", "origin", "refs/heads/main").split()[0]
    if git("branch", "--show-current") != "main" or git(
        "diff", "--cached", "--name-only"
    ):
        return
    if head != remote:
        pending = STATE / "restart-pending-tip"
        if pending.exists() and pending.read_text() == head:
            push(head)
        else:
            return

    paths = publishable_reports(git("show", "HEAD:README.md"), (REPO / "README.md").read_text())
    for n in LIVE_PATHS:
        if (REPO / n).resolve() != REPO / n:
            raise ValueError("Unexpected report path")
    for n in (*LIVE, *[str(Path(k).with_suffix(".md")) for k in TEXT_TITLES]):
        if re.search(
            r"-----BEGIN [^-]*PRIVATE KEY|github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]{15,}|sk-[A-Za-z0-9_-]{24,}",
            (REPO / n).read_text(),
        ):
            raise ValueError("Unsafe report content")
    if "README.md" in paths:
        # A picture is new when an earthquake enters the list of the two newest.
        shown = re.findall(r"\]\((latest/[\w-]+\.png)\)", (REPO / "README.md").read_text())
        pictures = [n for n in shown if git("ls-files", "--others", "--modified", "--", n)]
        if pictures:
            git("add", "--", *pictures)
            paths = [*paths, *pictures]
    if git("diff", "HEAD", "--name-only", "--", *paths):
        git(
            "commit",
            "--only",
            "-m",
            "Refresh project operating status",
            "--",
            *paths,
        )
        head = git("rev-parse", "HEAD")
        write(STATE / "restart-pending-tip", head)
        push(head)


def landing_status(summary, limits):
    """Format the two sections at the top of the GitHub project page."""
    labels = {"AI_USD": "AI budget", "CPUS": "CPUs", "RAM_GB": "RAM", "DISK_GB": "Project disk",
              "AI_HOURS": "AI hours", "CPU_HOURS": "CPU hours"}
    values = []
    for key in dict.fromkeys([*labels, *sorted(limits)]):
        if key in limits:
            value = f"{limits[key]:,g}"
            if key == "AI_USD":
                value = "$" + value
            elif key.endswith("_GB"):
                value += " GB"
            values.append(f"{labels.get(key, key)} **{value}**")
    amounts = " · ".join(values) or "See the editable limits file for the current settings."
    lines = summary.splitlines()
    # Leave the full four-level operating report one click from the scientific index.
    selected = lines[:8]
    for label in ("Phase ", "Native BP rebuild ", "BP, MUSIC and CS ", "BP archive on GitHub ", "Current constraint "):
        for i, line in enumerate(lines):
            if line.startswith(label):
                selected.append(line)
                for continuation in lines[i+1:]:
                    if not continuation.startswith("    "):
                        break
                    selected.append(continuation)
                break
    # Investigator decision of 22 December 2026: this project's page opens with the methods; the status follows,
    # under "Resources & Status". A status at the very top is for projects that are just starting.
    return ("## Resources & Status\n\n```text\n" + "\n".join(selected) + "\n```\n\n"
            "[Full status](STATUS.md) · [Detailed status](STATUS_detailed.md)\n\n"
            "### Usage caps\n\n" + amounts + "\n\n"
            "**[USAGE_CAP.txt](USAGE_CAP.txt)** sets the limits for all project jobs combined. "
            "CPU and RAM allocations account for other users and leave at least 20% of the host free. "
            "The monitor reads edits every minute. [Formatted limits](USAGE_CAP.md) · [PDF](pdfs/USAGE_CAP.pdf)")


def latest_section(text):
    """Replace the section on the two newest earthquakes, and draw a missing picture."""
    before, marker, tail = text.partition("<!-- latest -->")
    _, end, after = tail.partition("<!-- /latest -->")
    if not marker or not end:
        return text
    python = REPO.parent / ".status/science-env/bin/python"
    result = subprocess.run([str(python), str(REPO / "codes/latest_earthquakes.py")], cwd=REPO,
                            capture_output=True, text=True, timeout=300)
    section = result.stdout.strip()
    if result.returncode or not section.startswith("## Latest earthquakes"):
        return text
    return before + marker + "\n\n" + section + "\n\n" + end + after


def refresh():
    now = time.time()
    info = json.loads(STATUS.read_text())
    usage = ai_usage(info)
    store(STATE / "ai-account.json", usage)
    local = account()
    disk = disk_usage()
    try:
        limits = caps()
        check = ", ".join(check_totals(limits, local, usage, disk)) or "within limits"
    except (OSError, ValueError):
        limits = {}
        check = "invalid cap file"
    split = " | ".join(
        f"{k.replace('.', '/')} {v:.2f} h" for k, v in sorted(usage["hours"].items())
    )
    before = reading()
    time.sleep(1)
    after = reading()
    busy = (after[2] - before[2]) / 1e6 / (after[3] - before[3])
    allowed, _ = headroom(before, after, limits)
    reservations = active_reservations()
    allocation = cpu_allocation_by_nice(reservations)
    reserved = sum(allocation.values())
    priority = f"{allocation['nice']:g} nice + {allocation['non-nice']:g} non-nice"
    if allocation["unknown"]:
        priority += f" + {allocation['unknown']:g} unknown"
    active = len(reservations)
    with (REPO / "catalog/events.csv").open() as stream:
        catalog = list(csv.DictReader(stream))
    extra_dates = ("2016-11-13T11:02", "2002-11-03T22:12")
    dev = {
        r["event_name"]
        for r in catalog
        if r["reference"] or r["utc"].startswith(extra_dates)
    }
    root = REPO.parent
    development = len(dev)
    production = len(catalog) - development
    records = {}
    rebuild_start = STATE / "native-catalog-rerun"
    since = rebuild_start.stat().st_mtime_ns if rebuild_start.exists() else None
    rebuilt = Counter()
    restored_from_cache = 0
    current_sampling = set()
    spaced_events = set()
    scaled_beams = set()
    for path in (root / "results/backprojection/progress").glob("*.tsv"):
        with path.open() as stream:
            item = dict(
                (r["field"], r["value"]) for r in csv.DictReader(stream, delimiter="\t")
            )
        if "event" in item:
            records[item["event"]] = item.get("state", "unknown")
            if since is not None and path.stat().st_mtime_ns >= since:
                state = item.get("state", "unknown")
                if state == "acquisition failed":
                    cached = root / "data/backprojection" / item["event"] / "waveforms"
                    if next(cached.glob("*.mseed"), None) is not None:
                        state = "awaiting cached selection"
                rebuilt[state] += 1
                restored_from_cache += state == "imaged" and item.get("download_receipt") == "acquisition failed"
            if item.get("waveform_sample_hz") in ("50", "50.0") and item.get("trace_delay_method") == "nearest":
                current_sampling.add(item["event"])
            if item.get("state") == "imaged" and item.get("station_min_spacing_km") in {"10", "10.0"}:
                spaced_events.add(item["event"])
            if item.get("state") == "imaged" and item.get("beam_period_fraction") == "0.26":
                scaled_beams.add(item["event"])
    done = lambda names: sum(records.get(n) == "imaged" for n in names)
    rest = {r["event_name"] for r in catalog} - dev
    acquired = list((root / "data/backprojection").glob("*/acquisition.tsv"))
    searched = list((root / "data/backprojection").glob("*/federated_channels.tsv"))
    counts = Counter(records.values())
    snapshots = {}
    for path in (root / "results/qualification/progress").glob("*.tsv"):
        with path.open() as stream:
            item = {
                r["field"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")
            }
        snapshots[item.get("event", path.stem)] = item.get("state")
    phase = info.get("phase", "Backprojection development")
    constraint = info["hold_reason"]
    if any(n in rest for n in records):
        phase = info.get("catalog_phase", "Backprojection catalog execution")
        constraint = info.get("hold_reason", "Ready events share CPU and RAM. Other events await federated inputs.")
    elif current_sampling:
        phase = "Backprojection reference comparisons at 50 Hz"
    elif done(dev):
        phase = "Backprojection reference comparisons and validation"
    paired_file = STATE / "paired-catalog/progress.json"
    paired = json.loads(paired_file.read_text()) if paired_file.is_file() else None
    if paired and "fast" not in paired:
        paired=None  # Older and full-only catalog receipts use different columns.
    if paired:
        if paired["fast"] < len(catalog):
            phase = "Fast paired BP and MUSIC catalog execution, ordinary P times for every array."
        elif paired["full"] < len(catalog):
            phase = "Full paired BP and MUSIC catalog execution, including array-specific aftershock calibration."
        else:
            phase = "Fast and full paired BP and MUSIC catalog imaging complete."
            constraint = "Inspect the paired catalog index for event outcomes, figures and aftershock assessments."
    phase = info.get("validation_phase") or phase
    triple_progress = STATE / "three-method-catalog/progress.json"
    triple = json.loads(triple_progress.read_text()) if triple_progress.is_file() else None
    if triple:
        stage = "fast" if triple["fast"] < len(catalog) else "full"
        phase = ("BP, MUSIC and CS catalog complete in both presets." if triple["full"] == len(catalog)
                 else f"BP, MUSIC and CS catalog, {stage} preset. Four-method reference study published.")
        constraint = info["hold_reason"]
    if (STATE/"downloads/queue.sqlite3").is_file():
        from codes.download_queue import RequestQueue
        if RequestQueue().control_failures() >= 3:
            constraint = ("EarthScope preflights failed. New downloads wait for one shared known-minute "
                          "service check. Prepared earthquakes can still be imaged.")
    current_release = STATE / "full-comparison-catalog/progress.json"
    count = published_full = 0
    confirmed_edition = False
    if current_release.exists():
        edition = json.loads(current_release.read_text())["edition"]
        # Only final event directories have an outcome. The publisher may still
        # be uploading an earlier group while later events finish locally.
        for outcome in (REPO / "catalog_comparisons").glob("*/*/full/outcome.tsv"):
            with outcome.open() as stream:
                record = dict((row["quantity"], row["value"]) for row in csv.DictReader(stream, delimiter="\t"))
            count += record.get("edition") == edition
        published_file = current_release.with_name(edition+"-published.json")
        if not published_file.exists() and edition == info.get("released_full_edition"):
            published_file = current_release.with_name("published.json")
        if published_file.exists():
            published_full = len(json.loads(published_file.read_text()))
        confirmed_edition = info.get("released_full_edition") == edition
        if confirmed_edition:
            phase = "Full-preset catalog and reference comparisons published and verified."
        elif count == len(catalog):
            phase = "Matched catalog imaging complete. Verifying the BP archive, first-P sections and GitHub release."
        else:
            phase = f"Full catalog with revised station selection and figures, {count}/{len(catalog)} matched event outcomes."
    if info.get("active_review_stage"):
        phase=info["active_review_stage"]
        constraint=info.get("hold_reason", constraint)
    if (STATE / "revision-production-hold").exists():
        phase, constraint = info["phase"], info["hold_reason"]
    claude_top = claude_usage.top_lines()
    lines = [
        f"RUPTURE IMAGING   {utc_and_local(now)}",
        f"Codex dollars, est.    ${usage['dollars']:.2f} cumulative for {sum(usage['tokens'].values()) / 1e6:.1f} M tokens | cap ${limits.get('AI_USD', 0):g} | Astra 6.2",
        f"Codex time, est.       {split}",
        *claude_top,
        f"Local CPU              {local['cpu_usec'] / 3.6e9:.4f} core-h | now {busy:.1f} busy | peak {local['peak_cpus']:.1f} | cap {limits.get('CPUS', 0):g}",
        f"CPU allocation         {reserved:g} reserved ({priority}) | {max(0, allowed):.1f} available incl. reserved",
        f"Local memory peak      {local['peak_memory_bytes'] / 1e9:.2f} GB | cap {limits.get('RAM_GB', 0):g} GB",
        f"Project disk           {disk / 1e9:.2f} GB | cap {limits.get('DISK_GB', 0):g} GB",
        f"Codex use through      {iso(usage['last'])} | unpriced or missing {usage['unpriced_or_unavailable']}",
        f"Active worker groups   {int(active)} | {check} | reasoning floor xhigh; validation and iteration max",
        "",
        "Phase                  " + phase,
        f"Catalog                {len(catalog)} events = 9 original references + 2 additional comparisons + {production} catalog-only",
        f"Backprojection         {done(dev)}/{development} reference images complete | {done(rest)}/{production} catalog-only imaged",
        f"50 Hz nearest sample   {len(dev & current_sampling)}/{development} reference events | {len(rest & current_sampling)}/{production} catalog-only",
        f"10 km station spacing  {len(dev & spaced_events)}/{development} reference events | {len(rest & spaced_events)}/{production} catalog-only",
        f"0.26 of shortest period {len(dev & scaled_beams)}/{development} reference events | {len(rest & scaled_beams)}/{production} catalog-only",
        f"Development subsets    {sum(v == 'imaged' for v in snapshots.values())} frozen event images | {sum(v == 'imaging' for v in snapshots.values())} imaging | separate from final event-wide searches",
        f"Data downloads         {len(searched)} federated inventories | {len(acquired)} event requests finished",
        f"Other event outcomes   {counts['imaging']} imaging | {counts['no usable array']} insufficient data | {counts['provider-limited acquisition'] + counts['acquisition failed']} provider-limited or failed acquisition | {counts['failed']} execution errors",
        "Current constraint     " + constraint,
        "Questions for operator  "
        + info["operator_questions"]
        + " | Current_sticking_points.md",
        info["stage"],
        info["result"],
        "Next milestone         " + info["next"],
        "Forecast               " + info["forecast"],
    ]
    if current_release.exists() or (STATE/"revision-production-hold").exists():
        lines.insert(lines.index(next(v for v in lines if v.startswith("Development subsets"))),
                     f"BP, MUSIC and CS        Full-resolution catalog {count}/{len(catalog)} outcomes | {published_full} verified on GitHub")
    elif triple:
        lines.insert(lines.index(next(v for v in lines if v.startswith("Development subsets"))),
                     f"BP, MUSIC and CS        Fast {triple['fast']}/{len(catalog)} | full {triple['full']}/{len(catalog)} event outcomes")
    if since is not None:
        finished = sum(rebuilt[state] for state in ("imaged", "no usable array", "provider-limited acquisition", "acquisition failed"))
        where = next(i for i, line in enumerate(lines) if line.startswith("Backprojection "))
        lines[where] = (f"Native BP rebuild      {finished}/{len(catalog)} completed | {rebuilt['imaged']} imaged | "
                        f"{finished-rebuilt['imaged']} insufficient recordings | {rebuilt['failed']} execution errors")
        lines = [line for line in lines if not line.startswith(("50 Hz nearest sample", "10 km station spacing", "0.26 of shortest period"))]
        lines[lines.index(next(line for line in lines if line.startswith("Other event outcomes")))] = (
            f"Native BP in progress  {rebuilt['imaging']} imaging | {rebuilt['awaiting cached selection']} failed requests awaiting "
            f"selection from disk | {restored_from_cache} imaged from those cached records")
    review = STATE / "comparison-revision"
    if current_release.exists() and (review / "calibration-audit").is_dir():
        ncal = sum(not file.name.endswith(".work.json") for file in (review / "calibration-audit").glob("*.json"))
        nwin = sum(1 for _ in (review / "catalog-MCCC/small").glob("*/attempts.tsv"))
        lines.insert(lines.index(next(v for v in lines if v.startswith("Development subsets"))),
                     f"Catalog validation     {ncal}/{len(catalog)} travel-time checks | {nwin}/{len(catalog)} first-P window checks")
    gallery = STATE / "catalog-media-published.json"
    if paired and not current_release.exists() and not (STATE/"revision-production-hold").exists():
        lines.insert(lines.index(next(v for v in lines if v.startswith("Development subsets"))),
                     f"Paired BP and MUSIC     Fast {paired['fast']}/{len(catalog)} event outcomes | "
                     f"full {paired['full']}/{len(catalog)} | aftershock calibration only in full")
    revisions = list((STATE / "one-second-catalog").glob("*/*.json"))
    if revisions and not current_release.exists() and since is None:
        sent = sum(json.loads(file.read_text()).get("published", False) for file in revisions)
        where = next(i for i,line in enumerate(lines) if line.startswith("Development subsets"))
        lines.insert(where, f"One-second revisions   {len(revisions)} earlier event/preset runs checked | {sent} pushed")
    if gallery.is_file():
        published = json.loads(gallery.read_text())
        which = "rebuilt edition" if confirmed_edition else "includes earlier pages" if since is not None else "published on GitHub"
        lines.insert(lines.index(next(v for v in lines if v.startswith("Development subsets"))),
                     f"BP archive on GitHub   {published['events']}/{len(catalog)} earthquakes imaged | "
                     f"{published['figures']:,} figures | {published['movies']:,} movies | {which}")
    if info.get("wphase_work"):
        folder=STATE/info["wphase_work"]
        windows=[]
        for receipt in folder.glob("*/magnitudes.tsv"):
            with receipt.open() as stream:
                windows.extend(row for row in csv.DictReader(stream,delimiter="\t")
                               if row.get("source_model")=="two_pass_1")
        if windows:
            assessed=len({row["event"] for row in windows})
            usable=sum(row["minutes"]=="45" and row["status"]=="fit" for row in windows)
            lines.insert(next(i for i,v in enumerate(lines) if v.startswith("Development subsets")),
                         f"W-phase windows        {assessed}/{len(catalog)} earthquakes checked | {usable} accepted at +45 min")
    simple = wrap_lines("\n".join(lines), width=86, continuation="                       ")
    if info.get("bp_roots_catalog"):
        site = REPO / "validation/bp-roots/catalog"
        rendered = sum(1 for _ in site.glob("[0-9][0-9][0-9][0-9]/*/*/*_BP_root_stations.tsv"))
        peak_catalog = REPO / "catalog_comparisons"
        total = sum(1 for _ in peak_catalog.glob("[0-9][0-9][0-9][0-9]/*/full/*/*_peaks.tsv"))
        simple += f"\nBP stacking roots      {rendered:,}/{total:,} arrays compared at N=1, 2 and 3."
    usage_rows = ["WORK BY CODEX (Astra 6.2, OpenAI)", "",
                  "AI effort / service       Active hours       Estimated USD      Priced responses"]
    for group in sorted(usage["hours"]):
        usage_rows.append(f"{group.replace('.', '/'):<26} {usage['hours'][group]:>10.2f} {usage['dollars_by_level'].get(group,0):>19.2f} {usage['priced_responses'].get(group,0):>21,d}")
    usage_rows.append("Time is estimated from response timestamps, excluding tool waits. Dollar estimates use recorded tokens, cached inputs, model and service tier. Unpriced records are omitted from the dollar total.")
    explain = info["detail"]
    simple += "\n\n" + "\n".join(usage_rows[:-1]) + "\n"
    claude = claude_usage.lines()
    if claude:
        simple += "\n" + wrap_lines("\n".join(claude), width=86, continuation=" " * 12) + "\n"
    explain = [*explain, usage_rows[-1]]

    def paragraphs(items):
        return "\n\n".join(textwrap.fill(x, width=86) for x in items)

    # Level one is the complete sysadmin report. Subsequent levels have their
    # own authored accounts, from workflow status through reproducible decisions.
    detailed = "1. High-level status\n\n" + simple
    expanded = simple
    for heading, items in [
        (
            "2. Project progress",
            [info["stage"], info["next"], *info.get("medium", [])],
        ),
        ("3. Detailed status and measurements", info.get("technical", explain[:5])),
        ("4. Very detailed status, decisions and assumptions", explain),
    ]:
        expanded = expanded.rstrip() + "\n\n" + paragraphs(items) + "\n"
        detailed += "\n" + heading + "\n\n" + expanded
    handoff = (
        "Earthquake rupture imaging · next-session handoff\n"
        + simple
        + "\nResume here\n"
        + info["next"] + "\n" + info["scope"] + "\n"
        + "Current_sticking_points.md records open investigator decisions and the evidence "
          "needed to release a result. STATUS_detailed.txt gives the measurements and previous decisions.\n"
        + "\nWorking files\n"
          "On the local host use the canonical agentic_coding_rupture_imaging checkout. Read AGENTS.md, "
          "USAGE_CAP.txt, metaprompt.md, the private original prompt, Project_iteration.md, and "
          ".status/restart-handoff.md. Verify max in the current turn before scientific validation "
          "or iteration. Other project work requires xhigh or higher.\n"
          "catalog/events.csv is the frozen event list. catalog_results/README.md locates the "
          "BP figures, movies and data credits. catalog_comparisons/README.md tracks the BP, MUSIC "
          "and CS catalog. catalog_comparisons/README.md gives full-resolution results and the accepted arrays. reference_results/README.md contains the "
          "separate development comparisons. guides/README.md gives worked commands and all shared "
          "station controls. paper/README.md, paper/supporting-information.md and "
          "paper/comparisons/README.md give the interpretation, six-event measurements and movies. "
          "validation/README.md indexes data selection and BP parameter tuning. Working_Decisions.md gives the investigator the current before-and-after figures and the agreed settings. guides/wphase.md gives the elapsed-time magnitude checks.\n"
          "\nRunning operations\n"
          "The host stores final BP outcomes under results/backprojection/progress in the project "
          "directory. Check existing workers and receipts before launching a job. Use the shared "
          "resource guard for local processing and the shared queue for live FDSN access. "
          "The host reporting job checks for completed event media every ten minutes. "
          "To reconcile a figure-only redraw, run python3 resource_monitoring/publish_catalog.py "
          "sync --force from the canonical checkout.\n"
          "The host reporting job refreshes and pushes this handoff on the UTC :00, :10, :20, "
          ":30, :40 and :50 marks. STATUS_detailed.txt contains the full operating history.\n"
    )
    for n, v in [(LIVE[0], simple), (LIVE[1], detailed), (LIVE[2], handoff)]:
        write(REPO / n, wrap_lines(v, width=92) if n == "README_prompt" else v, 0o644)
    p = REPO / "README.md"
    before, marker, tail = latest_section(p.read_text()).partition("<!-- live -->")
    _, end, after = tail.partition("<!-- /live -->")
    if not marker or not end:
        raise ValueError("Missing README status markers")
    write(
        p, before + marker + "\n\n" + landing_status(simple, limits) + "\n\n" + end + after, 0o644
    )
    print_docs((*LIVE, "USAGE_CAP.txt"))
    store(
        STATE / "reference-report.json",
        dict(stamp=now, caps=hashlib.sha256(LIMITS.read_bytes()).hexdigest()),
    )


def scheduled_report_due(now, previous):
    """Use the wall clock so a manual refresh leaves the next ten-minute mark intact."""
    minute = int(now) // 60
    return minute % 10 == 0 and int(previous) // 60 < minute


def schedule():
    # Only this timer's own job ID is recognized. An old or duplicate invocation exits.
    now = time.time()
    due = (int(now) // 60 + 1) * 60
    when = datetime.fromtimestamp(due, timezone.utc).strftime("%Y%m%d%H%M")
    command = shlex.join(
        ["/usr/bin/python3", str(Path(__file__).resolve()), "tick", str(due)]
    )
    job = subprocess.run(
        ["at", "-M", "-t", when],
        input=command + "\n",
        text=True,
        capture_output=True,
        check=True,
        env={
            "HOME": str(Path.home()),
            "PATH": "/usr/bin:/bin",
            "TZ": "UTC",
            "LC_ALL": "C",
            "SHELL": "/bin/sh",
        },
    )
    job_id = int(re.search(r"job (\d+) at", job.stderr).group(1))
    store(SCHEDULE, dict(id=job_id, due=due))


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "refresh"
    if action not in {"tick", "start", "refresh"}:
        raise SystemExit("Use start or refresh")
    if action in {"tick", "start"}:
        # A large movie push may span a minute mark. Schedule the next tick
        # before waiting on either the report writer or the Git publisher.
        with lock(STATE / "report-schedule.lock"):
            if action == "tick":
                scheduled = int(sys.argv[2])
                if not SCHEDULE.exists() or scheduled != json.loads(SCHEDULE.read_text())["due"]:
                    sys.exit()
            else:
                scheduled = time.time()
                if SCHEDULE.exists():
                    subprocess.run(["atrm", str(json.loads(SCHEDULE.read_text())["id"])],
                                   capture_output=True)
            schedule()
    if action == "tick" and (STATE / "downloads/queue.sqlite3").is_file():
        from codes.download_queue import RequestQueue
        RequestQueue()
    with lock(STATE / "report-write.lock"):
        if action in {"tick", "start"}:
            record = STATE / "reference-report.json"
            prior = json.loads(record.read_text()) if record.exists() else {}
            digest = hashlib.sha256(LIMITS.read_bytes()).hexdigest()
            if digest != prior.get("last_seen_caps", prior.get("caps")):
                store(record, {**prior, "last_seen_caps": digest})
            if not scheduled_report_due(scheduled, prior.get("stamp", 0)):
                sys.exit()
        refresh()
    if action == "tick" and (STATE / "daily-timeout-control").is_file():
        day = datetime.now(timezone.utc).date().isoformat()
        control = STATE / "timeout-control" / day
        if not any((control / name).exists() for name in ("published", "download-failed")):
            with (STATE / "timeout-control.log").open("a") as log:
                subprocess.Popen([sys.executable, str(REPO / "resource_monitoring/update_download_timeouts.py")],
                                 cwd=REPO, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    if action == "tick" and (STATE / "daily-waveform-map").is_file():
        with (STATE/"daily-station-map.log").open("a") as log:
            subprocess.Popen([sys.executable, str(REPO/"resource_monitoring/update_station_map.py")],
                             cwd=REPO, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    with lock(STATE / "lock"):
        publish()
    if action == "tick" and (STATE / "catalog-media-publish").is_file():
        # The next tick is already scheduled. A transfer cannot hold up the
        # handoff on the next clock boundary or compete with a current upload.
        with (STATE / "catalog-publication.log").open("a") as log:
            subprocess.run([sys.executable, str(REPO / "resource_monitoring/publish_catalog.py"),
                            "sync", "--if-idle"], cwd=REPO, stdout=log, stderr=subprocess.STDOUT,
                           check=True)
