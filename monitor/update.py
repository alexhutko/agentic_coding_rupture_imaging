"""Refresh STATUS.txt locally. Use start, stop, or refresh from the command line."""
from collections import defaultdict
from contextlib import closing
import fcntl
import json
from pathlib import Path
import re
import shlex
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from limits import allocated_bytes, HERE, ROOT, REPO, read_caps, save_text
from reports import publish
from git_reports import publish_if_enabled
from local_usage import sample, worker_activity

HOME = Path.home()
QUEUE = HERE / "schedule.json"
LAST_REPORT = HERE / "last_report.json"
PACIFIC = ZoneInfo("America/Los_Angeles")
REPORT_INTERVAL = 10 * 60


def timestamp(epoch):
    return datetime.fromtimestamp(epoch, PACIFIC).strftime("%Y-%m-%d %H:%M:%S %Z")


def next_boundary(now, seconds):
    return (int(now) // seconds + 1) * seconds


def estimate_usage(state, since=None, through=None):
    """Price reported tokens and estimate model time between logged tool waits."""
    roots = (ROOT, HOME / "DATA" / ROOT.name, HOME / ROOT.name, REPO)
    # Include new threads opened in the clone or its subdirectories.
    path_filter = " OR ".join("cwd=? OR instr(cwd, ?)=1" for _ in roots)
    paths = [value for root in roots for value in (str(root), str(root) + "/")]
    db_uri = (HOME / ".codex/state_5.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(db_uri, uri=True, timeout=2)) as db:
        rows = db.execute(
            "SELECT id, rollout_path FROM threads WHERE id=? OR "
            f"(created_at >= ? AND ({path_filter}))",
            (state["planning_thread"], state["tracking_since_epoch"], *paths),
        ).fetchall()
    seen, hours = set(), defaultdict(float)
    cost, skipped, missing = 0.0, 0, 0
    interval_cost, interval_count, latest = 0.0, 0, None
    tags = [b'"type":"' + k + b'"' for k in (
        b'thread_settings_applied', b'turn_context', b'token_usage_record',
        b'task_started', b'task_complete', b'turn_aborted', b'function_call',
        b'function_call_output', b'custom_tool_call', b'custom_tool_call_output')]
    speeds = {"default":"standard", "standard":"standard", "priority":"fast",
              "fast":"fast", "ultrafast":"ultrafast"}
    for thread, filename in rows:
        if not filename or not Path(filename).is_file():
            missing += 1
            continue
        model, tier, effort = None, "default", "unknown"
        active, last, seconds = False, 0.0, 0.0
        waiting = set()
        with open(filename, 'rb') as log:
            for line in log:
                if not line.endswith(b'\n') or not any(tag in line for tag in tags):
                    continue
                event = json.loads(line)
                p = event["payload"]
                kind = p.get("type") if event["type"] in ("event_msg", "response_item") else event["type"]
                dt = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
                now = dt.timestamp()
                if through is not None and now > through:
                    continue
                if active and not waiting:
                    seconds += max(0, now - last)
                last = now
                if kind == "task_started":
                    active, seconds = True, 0.0
                    waiting.clear()
                elif kind in ("task_complete", "turn_aborted"):
                    active = False
                elif kind in ("function_call", "custom_tool_call"):
                    waiting.add(p.get("call_id"))
                elif kind in ("function_call_output", "custom_tool_call_output"):
                    waiting.discard(p.get("call_id"))
                elif kind == "turn_context":
                    model, effort = p.get("model"), p.get("effort") or effort
                elif kind == "thread_settings_applied":
                    settings = p["thread_settings"]
                    model = settings.get("model", model)
                    effort = settings.get("reasoning_effort") or effort
                    tier = settings.get("service_tier") or "default"
                elif kind == "token_usage_record" and p.get("thread_id") == thread:
                    elapsed, seconds = seconds, 0.0
                    if p["response_id"] in seen:
                        continue
                    seen.add(p["response_id"])
                    hours[effort + "." + speeds.get(tier, tier)] += elapsed / 3600
                    if model != "gpt-6.2-astra" or tier not in speeds:
                        skipped += 1
                        continue
                    u = p["usage"]
                    reads, writes = u["cached_input_tokens"], u.get("cache_write_input_tokens", 0)
                    plain = u["input_tokens"] - reads - writes
                    long_context = u["input_tokens"] > 272000
                    input_cost = (8 * plain + 0.4 * reads + 10 * writes) * (2 if long_context else 1)
                    output_cost = u["output_tokens"] * (60 if long_context else 40)
                    multiplier = 1
                    if speeds[tier] == "fast":
                        multiplier = 2
                    elif tier == "ultrafast":
                        multiplier = 3 if dt.astimezone(PACIFIC).date().isoformat() < "2027-03-01" else 6
                    charge = (input_cost + output_cost) * multiplier / 1_000_000
                    cost += charge
                    latest = now if latest is None else max(latest, now)
                    if since is not None and now > since:
                        interval_cost += charge
                        interval_count += 1
    if not seen:
        raise ValueError("no local token records found")
    warnings = []
    if skipped:
        warnings.append(f"{skipped} responses have an unpriced model or tier")
    if missing:
        warnings.append(f"{missing} sessions have missing usage logs")
    return cost if latest is not None else None, dict(hours), warnings, latest, interval_count, interval_cost


def bytes_label(value):
    for unit in ["B", "kB", "MB", "GB", "TB"]:
        if value < 1000 or unit == "TB":
            return f"{value:.3g} {unit}" if value < 100 else f"{value:.0f} {unit}"
        value /= 1000


def time_split(hours):
    def fmt(h):
        return f"{h:.1f} h" if h >= 1 else f"{h * 60:.1f} min"
    return "  |  ".join(f"{key.replace('.', '/')} {fmt(h)}" for key,h in sorted(hours.items())) or "0 h"


def cap_label(caps, key, unit):
    if key not in caps:
        return "unset"
    if unit == "$":
        return f"${caps[key]:,.0f}"
    return f"{caps[key]:g}{unit}"


def update_report(state, job, cap_result, previous):
    digest, caps, error = cap_result
    now = time.time()
    warnings = []
    if error:
        warnings.append("HOLD: invalid USAGE_CAP.txt (" + error + ")")
    try:
        since = previous.get("time")
        cost, used_hours, coverage, latest, new_count, new_cost = estimate_usage(state, since, now)
        warnings.extend(coverage)
        activity = "no priced usage records"
        if latest is not None:
            activity = "last record " + timestamp(latest)
            if since is not None:
                count = f"{new_count} new response" + ("" if new_count == 1 else "s")
                activity += f"  |  {count} (+${new_cost:,.2f}) since previous report"
    except (OSError, ValueError, sqlite3.Error, KeyError) as err:
        cost, used_hours = None, {}
        activity = "usage records unavailable"
        warnings.append(f"AI accounting unavailable ({type(err).__name__})")
    remain = state["remaining_api_usd"]
    plan = state["remaining_ai_hours_by_setting"]
    spend = f"${cost:,.2f} used" if cost is not None else "used amount unavailable"
    budget = caps.get("AI_USD")
    if budget is not None and cost is not None:
        balance = budget - cost
        budget_text = (f"${balance:,.2f} budget left" if balance >= 0 else f"${-balance:,.2f} over budget") + f" of ${budget:,.0f}"
    else:
        budget_text = "cap " + cap_label(caps, "AI_USD", "$")
    forecast_total = f"  |  ~${cost + remain:,.0f} total" if cost is not None else ""
    try:
        cpu = sample()
        cpu_h = cpu["cpu_usec"] / 3_600_000_000
        cores, ram = cpu["peak_cpus"], cpu["peak_memory_bytes"]
        cpu_text = f"{cpu_h:,.4f} core-h total  |  {cores:.1f} busy CPUs peak (sampled)"
        ram_text = bytes_label(ram) + " peak"
    except (OSError, ValueError, KeyError) as err:
        cpu_h = cores = ram = None
        cpu_text = ram_text = "unavailable"
        warnings.append(f"local accounting unavailable ({type(err).__name__})")
    try:
        disk = allocated_bytes(ROOT)
        disk_text = bytes_label(disk) + " allocated"
    except (OSError, subprocess.SubprocessError, ValueError) as err:
        disk = None
        disk_text = "unavailable"
        warnings.append(f"disk accounting unavailable ({type(err).__name__})")

    observed = {"AI_USD":cost, "AI_HOURS":sum(used_hours.values()) if cost is not None else None,
                "CPU_HOURS":cpu_h, "CPUS":cores, "DISK_GB":disk / 1e9 if disk is not None else None,
                "RAM_GB":ram / 1e9 if ram is not None else None}
    forecast = {"AI_USD":cost + remain if cost is not None else None}
    if cost is not None:
        forecast["AI_HOURS"] = sum(used_hours.values()) + sum(plan.values())
        for setting in set(used_hours) | set(plan):
            observed["AI_HOURS." + setting] = used_hours.get(setting, 0)
            forecast["AI_HOURS." + setting] = used_hours.get(setting, 0) + plan.get(setting, 0)
    for key, cap in caps.items():
        used, projected = observed.get(key), forecast.get(key)
        if cap == 0 or (used is not None and used >= cap):
            warnings.append(key + " at or above cap")
        elif projected is not None and projected > cap:
            warnings.append(key + " forecast exceeds cap")

    cap_state = "  |  ".join(warnings) or "within current guidance"
    cols = [
        ("AI cost (est.)", f"{spend}  |  {budget_text}"),
        ("AI usage", activity),
        ("AI time used (est.)", time_split(used_hours) if cost is not None else "unavailable"),
        ("AI time remaining", time_split(plan) + f"  ({sum(plan.values()):g} h total)"),
        ("Local CPU", cpu_text + "  |  cap " + cap_label(caps,"CPUS"," CPUs")),
        ("Local memory", ram_text + "  |  cap " + cap_label(caps,"RAM_GB"," GB")),
        ("Project disk", disk_text + "  |  cap " + cap_label(caps,"DISK_GB"," GB")),
        ("Local seismic jobs", worker_activity()),
        ("AI cost forecast", f"~${remain:,.0f} additional{forecast_total}"),
        ("Cap check", cap_state),
    ]
    lines = ["RUPTURE IMAGING   " + timestamp(now)]
    lines += [f"{label:<21}{value}" for label,value in cols]
    optional = [f"{key}={v:g} h" for key,v in caps.items() if key.startswith("AI_HOURS") or key=="CPU_HOURS"]
    if optional:
        lines.append("Additional caps      " + "  |  ".join(optional))
    lines += ["",state["phase"], state["progress"], "Next: " + state["next_milestone"],
              "Elapsed forecast: " + state["remaining_elapsed"]]
    if state.get("project_started_utc"):
        started = datetime.fromisoformat(state["project_started_utc"].replace("Z","+00:00"))
        lines.append(f"Elapsed since implementation started: {(now-started.timestamp())/3600:.1f} h")
    if state.get("local_capacity_estimate"):
        lines.append(state["local_capacity_estimate"])
    lines += ["", "AI spending is estimated from logged model responses and includes planning and setup.",
              "The ten-minute report refresh and local seismic jobs run without AI calls.",
              "Local CPU/RAM cover seismic jobs and their workers. Disk is allocated space; GB is decimal.",
              "Host CPU/RAM ceiling: 80% including other users.",
              ("Next regular report: " + timestamp(next_boundary(now, REPORT_INTERVAL))
               + "  |  cap changes checked every minute.") if job else "Scheduled updates are off."]
    documents = publish(state=state, lines=lines, summary_length=1+len(cols), limits=caps,
            generated=timestamp(now), next_refresh=timestamp(next_boundary(now, REPORT_INTERVAL)) if job else "off")
    save_text(LAST_REPORT,json.dumps({"time":now,"digest":digest}) + "\n")
    publish_if_enabled(documents)


def schedule_next():
    now = int(datetime.now().timestamp())
    due = next_boundary(now, 60)
    # UTC avoids ambiguous local times when daylight saving time ends.
    when = datetime.fromtimestamp(due, timezone.utc).strftime("%Y%m%d%H%M")
    cmd = shlex.join(["/usr/bin/python3", str(Path(__file__).resolve()), "tick", str(due)])
    # at captures its environment. Supply just what this local task needs.
    env = {"HOME": str(HOME), "PATH": "/usr/bin:/bin", "SHELL": "/bin/sh",
           "LC_ALL": "C", "TZ": "UTC"}
    result = subprocess.run(["/usr/bin/at", "-M", "-t", when], input=cmd + "\n",
                            text=True, capture_output=True, cwd=HOME, env=env, check=True)
    match = re.search(r"\bjob (\d+) at\b", result.stderr)
    if not match:
        raise RuntimeError(f"Could not identify the queued job: {result.stderr.strip()}")
    job = {"id": int(match.group(1)), "due": due}
    save_text(QUEUE, json.dumps(job) + "\n")
    return job


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else "refresh"
    if action not in ("refresh", "start", "tick", "stop"):
        raise SystemExit("Use refresh, start or stop.")
    with (HERE / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        job = json.loads(QUEUE.read_text()) if QUEUE.exists() else None
        if action == "tick" and (not job or job["due"] != int(sys.argv[2])):
            return
        # Queue first so a temporarily unreadable progress file or usage log
        # does not interrupt the schedule.
        if action == "tick":
            job = schedule_next()
        elif action == "start":
            queue = subprocess.check_output(["/usr/bin/atq"], text=True)
            pending = {line.split()[0] for line in queue.splitlines() if line.strip()}
            if not job or str(job["id"]) not in pending or job["due"] > next_boundary(time.time(),60):
                old = job
                job = schedule_next()
                if old and str(old["id"]) in pending:
                    subprocess.run(["/usr/bin/atrm",str(old["id"])],check=False)
        state = json.loads((HERE / "progress.json").read_text())
        if action == "stop" or state.get("finished"):
            if job:
                # A job that just started will exit when it sees an empty schedule.
                result = subprocess.run(["/usr/bin/atrm", str(job["id"])], capture_output=True, text=True)
                if result.returncode and "Cannot find" not in result.stderr:
                    print(result.stderr.strip(), file=sys.stderr)
            QUEUE.unlink(missing_ok=True)
            job = None
        caps = read_caps()
        prior = json.loads(LAST_REPORT.read_text()) if LAST_REPORT.is_file() else {}
        if (action != "tick" or not job or caps[0] != prior.get("digest")
                or time.time() >= next_boundary(prior.get("time", 0), REPORT_INTERVAL)):
            update_report(state, job, caps, prior)


if __name__ == "__main__":
    main()
