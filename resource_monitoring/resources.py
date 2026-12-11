"""Run one reference job in an accounted Linux cgroup with live host headroom.

Usage: python3 resource_monitoring/resources.py --cpus 1 --ram-gb 3 -- COMMAND ...

CPU rule (investigator decision, December 11, 2026):
- All jobs together never use more than CPUS in USAGE_CAP.txt. The Linux slice enforces
  this on actual CPU time, including child processes such as FFmpeg. Idle CPUs do not count.
- A new job may start when the measured use of the running jobs leaves room for it.
  What a job asked for does not count, except in its first minute.
Memory is still reserved in full, because it cannot be shared later.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import STATE, caps, check_totals, disk_usage, lock, nice_catalog_work, store

SLICE = "ruptureimaging.slice"
GROUP = (
    Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service") / SLICE
)
LEDGER = STATE / "local_usage.json"


def stat_value(path, name):
    return int(dict(line.split() for line in path.read_text().splitlines())[name])


def account():
    """Continue the project totals across restarts of the Linux cgroup or host."""
    with lock(STATE / "local_usage.lock"):
        history = (
            json.loads(LEDGER.read_text())
            if LEDGER.exists()
            else dict(cpu_usec=0, peak_cpus=0.0, peak_memory_bytes=0)
        )
        try:
            cpu = stat_value(GROUP / "cpu.stat", "usage_usec")
            memory = int((GROUP / "memory.peak").read_text())
            generation = (
                Path("/proc/sys/kernel/random/boot_id").read_text().strip()
                + ":"
                + str(GROUP.stat().st_ino)
            )
        except FileNotFoundError:
            return history
        now = time.monotonic()
        same = history.get("generation") == generation and cpu >= history.get("last_cpu", 0)
        history["cpu_usec"] += cpu - history.get("last_cpu", 0) if same else cpu
        dt = now - history.get("sample_time", now)
        if same and dt >= 0.10:
            history["peak_cpus"] = max(
                history["peak_cpus"], (cpu - history["sample_cpu"]) / 1.0e6 / dt
            )
        if dt >= 0.10 or not same:
            history.update(sample_time=now, sample_cpu=cpu)
        history.update(
            last_cpu=cpu,
            generation=generation,
            peak_memory_bytes=max(memory, history["peak_memory_bytes"]),
        )
        store(LEDGER, history)
        return history


def reading():
    ticks = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    own = stat_value(GROUP / "cpu.stat", "usage_usec") if GROUP.exists() else 0
    return sum(ticks), ticks[3] + ticks[4], own, time.monotonic()


def headroom(before, after, limits):
    total, idle, own, seconds = [b - a for a, b in zip(before, after)]
    busy = (os.cpu_count() or 1) * (1 - idle / max(1, total))
    other = max(0.0, busy - own / (max(0.001, seconds) * 1.0e6))
    cpu = min(limits.get("CPUS", float("inf")), 0.78 * (os.cpu_count() or 1) - other)
    mem = {
        k: int(v.split()[0]) * 1024
        for k, v in [line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines()]
    }
    own_mem = stat_value(GROUP / "memory.stat", "anon") if GROUP.exists() else 0
    ram = min(
        limits.get("RAM_GB", float("inf")) * 1e9,
        mem["MemAvailable"] - 0.22 * mem["MemTotal"] + own_mem,
    )
    return cpu, ram


def active_reservations():
    paths = list((STATE / "reference-jobs").glob("*.json"))
    # A single-job record from the initial baseline may still be active while
    # the new admissions use per-job records. Both share the same Linux slice.
    legacy = STATE / "reference-job.json"
    if legacy.exists():
        paths.append(legacy)
    reservations = []
    for path in paths:
        try:
            info = json.loads(path.read_text())
            if (GROUP / info["unit"]).exists() or time.time() - info["started"] < 5:
                reservations.append(info)
        except FileNotFoundError:
            pass
    return reservations


SETTLED = 60  # seconds after which the measured use of a job replaces the number it asked for


def expected_cpus(jobs):
    """CPUs that the running jobs use now, averaged over the last minute or two.

    A job that has just started, or has no measurement yet, counts with what it asked for.
    Call this under the admission lock. It also stores the measurement for the next call.
    """
    path, now = STATE / "job-cpu.json", time.time()
    try:
        history = json.loads(path.read_text())
    except (FileNotFoundError, ValueError):
        history = {}
    kept, total = {}, 0.0
    for job in jobs:
        unit = job["unit"]
        samples = [s for s in history.get(unit, []) if 0 <= now - s[0] <= 150]
        try:
            usage = stat_value(GROUP / unit / "cpu.stat", "usage_usec")
        except (FileNotFoundError, KeyError):
            usage = None
        used = job["cpus"]
        if usage is not None:
            old = [s for s in samples if now - s[0] >= 20]
            if old and now - job["started"] >= SETTLED:
                used = min(job["cpus"], (usage - old[0][1]) / 1.0e6 / (now - old[0][0]))
            if not samples or now - samples[-1][0] >= 10:
                samples.append([now, usage])
        kept[unit] = samples
        total += max(0.0, used)
    store(path, kept)
    return total


def cpu_allocation_by_nice(reservations):
    """Classify whole scope quotas. A scope with any normal-priority thread is non-nice."""
    totals = {"nice": 0, "non-nice": 0, "unknown": 0}
    for job in reservations:
        priorities = set()
        try:
            tids = (GROUP / job["unit"] / "cgroup.threads").read_text().split()
        except FileNotFoundError:
            tids = []
        for tid in tids:
            try:
                priorities.add(os.getpriority(os.PRIO_PROCESS, int(tid)))
            except ProcessLookupError:
                continue  # A worker can finish during the sample.
        if not priorities and job.get("launch_nice") is not None:
            priorities.add(job["launch_nice"])
        if not priorities:
            status = "unknown"  # Older reservation between scope creation and exit.
        else:
            status = "nice" if min(priorities) > 0 else "non-nice"
        totals[status] += job["cpus"]
    return totals


def constrain_slice(cpu, ram):
    """Bound all reference process trees together, leaving 22% for other users."""
    if cpu < 0.01 or ram <= 0:
        raise CapacityUnavailable("No shared reference capacity. Retry when other users release CPU or RAM.")
    subprocess.run(
        [
            "systemctl",
            "--user",
            "set-property",
            "--runtime",
            SLICE,
            f"CPUQuota={max(1, int(cpu * 100))}%",
            f"MemoryMax={int(ram)}",
            "MemorySwapMax=0",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )


class CapacityUnavailable(Exception):
    """The next event can retry after another job releases CPU or RAM."""


def freeze_for_cpu_pressure(unit, frozen, available_cpu):
    """Keep an in-progress calculation in memory while other users need every CPU."""
    should_freeze = available_cpu < 0.01
    if frozen == should_freeze:
        return frozen
    action = "freeze" if should_freeze else "thaw"
    try:
        result = subprocess.run(["systemctl", "--user", action, unit], capture_output=True, timeout=4)
    except subprocess.TimeoutExpired as exc:
        raise CapacityUnavailable(f"Could not {action} the job promptly. Release its resources and retry.") from exc
    if result.returncode and (GROUP / unit).exists():
        raise CapacityUnavailable(f"Could not {action} the job. Release its resources and retry.")
    return should_freeze


def periodic_disk_usage():
    """Share one recent directory scan among simultaneous launches and running jobs."""
    report = STATE / "accounted-disk.json"
    with lock(STATE / "accounted-disk.lock"):
        now = time.time()
        if report.exists():
            previous = json.loads(report.read_text())
            if 0 <= now - previous["timestamp"] < 10:
                return previous["bytes"]
        used = disk_usage()
        store(report, {"timestamp": now, "bytes": used})
        return used


def run(args):
    if args.cpus > 1:
        nice_catalog_work()
    if not args.command or args.cpus <= 0 or args.ram_gb <= 0:
        raise ValueError("Supply a command and positive resources")
    usage_file = STATE / "ai-account.json"
    if not usage_file.exists():
        raise ValueError("Refresh project status before starting a reference job")
    reserve = int(args.ram_gb * 1e9)
    unit = f"rupture-reference-{os.getpid()}.scope"
    active = STATE / "reference-jobs" / (unit + ".json")
    command = args.command[1:] if args.command[0] == "--" else args.command
    # A directory walk and the CPU sampling interval do not require exclusive
    # access. Keeping them outside the reservation lock lets running jobs check
    # the host while other events wait. Read current RAM and count reservations
    # under the lock so simultaneous admissions cannot book the same capacity.
    disk = periodic_disk_usage()
    before = reading()
    time.sleep(0.3)
    with lock(STATE / "reference-admission.lock"):
        limits = caps()
        if check_totals(limits, account(), json.loads(usage_file.read_text()), disk):
            raise ValueError("Project budget reached")
        after = reading()
        cpu, ram = headroom(before, after, limits)
        booked = active_reservations()
        if (
            cpu - expected_cpus(booked) < args.cpus
            or ram - sum(j["reserved_memory"] for j in booked) < reserve
        ):
            raise CapacityUnavailable("Insufficient shared host headroom for the requested reservation")
        constrain_slice(cpu, ram)
        child = subprocess.Popen(
            [
                "systemd-run",
                "--user",
                "--quiet",
                "--scope",
                "--unit",
                unit,
                "--slice",
                SLICE,
                "-p",
                f"CPUQuota={100 * args.cpus}%",
                "-p",
                f"MemoryMax={reserve}",
                "-p",
                "MemorySwapMax=0",
                "--",
                *command,
            ],
            umask=0o022,
        )
        store(active, dict(unit=unit, cpus=args.cpus, reserved_memory=reserve, started=time.time(),
                           launch_nice=os.getpriority(os.PRIO_PROCESS, 0)))
    try:
        next_check = 0
        frozen = False
        while child.poll() is None:
            time.sleep(1)
            if child.poll() is not None:
                break
            before, after = after, reading()
            usage = account()
            with lock(STATE / "reference-admission.lock"):
                limits = caps()
                cpu, ram = headroom(before, after, limits)
                # Every scope shares the same parent. Update its quota once per
                # second across the whole catalog as other users start or finish.
                stamp = STATE / "slice-checked"
                if ram <= 0:
                    raise CapacityUnavailable("Others need the available RAM. Release this job and retry.")
                if not stamp.exists() or time.time() - stamp.stat().st_mtime >= 0.9:
                    # Linux accepts a minimum quota of 1%. Freeze each scientific
                    # scope while its CPU allowance is zero. The guards stay outside.
                    constrain_slice(max(cpu, 0.01), ram)
                    stamp.touch()
                frozen = freeze_for_cpu_pressure(unit, frozen, cpu)
                # Retire the most recently admitted jobs first if another user
                # needs memory. Older jobs can continue inside the reduced slice.
                booked = active_reservations()
                reserved = sum(job["reserved_memory"] for job in booked)
                if reserved > ram:
                    for job in sorted(booked, key=lambda item: (item["started"], item["unit"]), reverse=True):
                        if job["unit"] == unit:
                            raise CapacityUnavailable("Shared host memory fell below the reservation. Retry when capacity returns.")
                        reserved -= job["reserved_memory"]
                        if reserved <= ram:
                            break
            if time.monotonic() >= next_check:
                if check_totals(limits, usage, json.loads(usage_file.read_text()), periodic_disk_usage()):
                    raise RuntimeError("Project budget reached")
                next_check = time.monotonic() + 60
        return child.wait()
    finally:
        if child.poll() is None:
            # A paused job cannot be stopped. Wake it first.
            subprocess.run(["systemctl", "--user", "thaw", unit], check=False, capture_output=True)
            subprocess.run(["systemctl", "--user", "stop", unit], check=False)
            child.wait()
        active.unlink(missing_ok=True)
        account()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpus", type=int, required=True)
    parser.add_argument("--ram-gb", type=float, required=True)
    parser.add_argument("--wait", action="store_true", help="wait for shared CPU and RAM headroom")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    while True:
        try:
            sys.exit(run(options))
        except CapacityUnavailable as error:
            if not options.wait:
                print(error, file=sys.stderr)
                sys.exit(os.EX_TEMPFAIL)
            time.sleep(12)
