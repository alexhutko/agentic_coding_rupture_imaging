"""Linux cgroup accounting for local seismic jobs and all their worker processes.

Invoke: python3 monitor/local_usage.py [--ram-gb N] -- COMMAND [args...]
"""
import fcntl
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

from limits import allocated_bytes, HERE, ROOT, read_caps, save_text

SLICE = "ruptureimaging.slice"
USER_UNIT = f"user@{os.getuid()}.service"
CGROUP = Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice") / USER_UNIT / SLICE
LEDGER = HERE / "local_usage.json"


def worker_activity(group=CGROUP):
    """Count populated project scopes. The reporting timer runs outside this slice."""
    try:
        events = dict(line.split() for line in (group / "cgroup.events").read_text().splitlines())
        if events["populated"] == "0":
            return "0 running"
        count = 0
        for scope in group.glob("*.scope"):
            try:
                flags = dict(line.split() for line in (scope / "cgroup.events").read_text().splitlines())
            except FileNotFoundError:
                continue  # The worker exited between listing and reading this scope.
            count += int(flags["populated"])
        if events.get("frozen") == "1":
            return f"{count} paused by resource limits"
        return f"{count} running"
    except FileNotFoundError:
        return "0 running" if Path("/sys/fs/cgroup/cgroup.controllers").exists() else "unavailable"
    except (OSError, KeyError, ValueError):
        return "unavailable"


def sample(group=CGROUP, ledger=LEDGER, final=False):
    """Save aggregate CPU time and peaks across jobs, cgroup restarts and reboots."""
    with ledger.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.loads(ledger.read_text()) if ledger.exists() else {
            "cpu_usec": 0, "peak_cpus": 0.0, "peak_memory_bytes": 0,
        }
        try:
            generation = Path("/proc/sys/kernel/random/boot_id").read_text().strip() + f":{group.stat().st_ino}"
            cpu = int(dict(line.split() for line in (group / "cpu.stat").read_text().splitlines())["usage_usec"])
            peak_memory = int((group / "memory.peak").read_text())
        except FileNotFoundError:
            return data  # No workload cgroup in the current user session.
        now = time.monotonic()
        same = data.get("generation") == generation and cpu >= data.get("last_cpu", 0)
        data["cpu_usec"] += cpu - data["last_cpu"] if same else cpu
        data["peak_memory_bytes"] = max(data["peak_memory_bytes"], peak_memory)
        dt = now - data.get("sample_time", now)
        take_sample = dt >= 0.1 or (final and dt > 0.001)
        if same and take_sample:
            busy_cpus = (cpu - data["sample_cpu"]) / (1_000_000 * dt)
            data["peak_cpus"] = max(data["peak_cpus"], busy_cpus)
        if not same or take_sample:
            data.update(sample_time=now, sample_cpu=cpu)
        data.update(generation=generation, last_cpu=cpu)
        save_text(ledger, json.dumps(data) + "\n")
        return data


def cpu_budget(caps):
    """Budget for the whole project slice after subtracting unrelated host load."""
    def cpu_reading():
        ticks = [int(n) for n in Path("/proc/stat").read_text().splitlines()[0].split()[1:9]]
        project_us = int(dict(line.split() for line in (CGROUP / "cpu.stat").read_text().splitlines())["usage_usec"])
        return sum(ticks), ticks[3] + ticks[4], project_us, time.monotonic()

    total, idle, own, start = cpu_reading()
    time.sleep(0.25)
    total2, idle2, own2, end = cpu_reading()
    host_cpus = os.cpu_count() or 1
    busy = host_cpus * (1 - (idle2 - idle) / max(1, total2 - total))
    others = max(0, busy - (own2 - own) / (1e6 * (end - start)))
    # A one-percent margin cushions changes between samples.
    return min(caps.get("CPUS", host_cpus), len(os.sched_getaffinity(0)), .79 * host_cpus - others)


def admission_limits(caps):
    cpu_limit = cpu_budget(caps)

    ram_limit = memory_budget(caps)
    if cpu_limit < .01 or ram_limit <= int((CGROUP / "memory.current").read_text()):
        raise SystemExit("Insufficient CPU or memory headroom to admit another project job.")
    return max(1, int(100 * cpu_limit)), ram_limit


def memory_budget(caps):
    mem = dict(row.split(":", 1) for row in Path("/proc/meminfo").read_text().splitlines())
    available = int(mem["MemAvailable"].split()[0]) * 1024
    total = int(mem["MemTotal"].split()[0]) * 1024
    anon = int(dict(row.split() for row in (CGROUP / "memory.stat").read_text().splitlines())["anon"])
    # Reserve a further 1% for changes between samples. Only credit resident
    # project anonymous memory already counted as used by the host.
    return min(int(caps.get("RAM_GB", total / 1e9) * 1e9), int(available - .21 * total) + anon)


def reserved_ram(group):
    """Count each live scope's promised peak and any memory outside the scopes."""
    current = int((group / "memory.current").read_text())
    used_by_scopes, promised = 0, 0
    for scope in group.glob("*.scope"):
        try:
            limit = (scope / "memory.max").read_text().strip()
            usage = int((scope / "memory.current").read_text())
        except FileNotFoundError:
            continue  # This scope completed during the scan.
        if limit == "max":
            raise SystemExit("An existing job has no individual RAM reservation; wait for it to finish.")
        promised += max(int(limit), usage)
        used_by_scopes += usage
    return promised + max(0, current - used_by_scopes)


def launch(command, reservation):
    # Serialize inspection with scope creation so two launches cannot both
    # reserve the same available RAM before either scope becomes visible.
    with (HERE / "admission.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        _, caps, error = read_caps()
        if error:
            raise SystemExit(f"Check USAGE_CAP.txt before starting work: {error}")
        cpu_percent, ram_limit = admission_limits(caps)
        available = ram_limit - reserved_ram(CGROUP)
        # systemd/kernel memory limits are page-granular.
        page = os.sysconf("SC_PAGE_SIZE")
        available = (available // page) * page
        requested = available if reservation is None else math.ceil(reservation / page) * page
        if requested <= 0 or requested > available:
            raise SystemExit(f"Available RAM for a new concurrent job: {max(0, available)/1e9:.2f} GB.")
        subprocess.run(["systemctl", "--user", "set-property", "--runtime", SLICE,
                        f"CPUQuota={cpu_percent}%", f"MemoryMax={ram_limit}"], check=True)
        scope = f"rupturejob{os.getpid()}x{time.monotonic_ns()}.scope"
        child = subprocess.Popen(["systemd-run", "--user", "--scope", "--quiet", "--slice=" + SLICE,
                                  "--unit=" + scope, f"--property=MemoryMax={requested}", "--", *command])
        while child.poll() is None:
            try:
                installed = (CGROUP / scope / "memory.max").read_text().strip()
                if installed != "max" and int(installed) <= requested:
                    break
            except FileNotFoundError:
                pass
            time.sleep(.02)
        return child


def watch_resources():
    # A single watcher can update the shared slice for every concurrent worker.
    with (HERE / "admission.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        _, caps, error = read_caps()
        cpu = 0 if error else int(100 * cpu_budget(caps))
        frozen = (CGROUP / "cgroup.freeze").read_text().strip() == "1"
        may_run = cpu >= 1
        if not may_run and not frozen:
            subprocess.run(["systemctl", "--user", "freeze", SLICE], check=True)
        current_cpu, period = (CGROUP / "cpu.max").read_text().split()
        properties = []
        if may_run:
            applied = float("inf") if current_cpu == "max" else 100 * int(current_cpu) / int(period)
            if cpu < applied or cpu > applied + 100:
                properties.append(f"CPUQuota={cpu}%")
        safe = max(os.sysconf("SC_PAGE_SIZE"), memory_budget(caps))
        current = (CGROUP / "memory.max").read_text().strip()
        if current == "max" or safe + os.sysconf("SC_PAGE_SIZE") < int(current):
            properties.append(f"MemoryMax={safe}")
        if properties:
            subprocess.run(["systemctl", "--user", "set-property", "--runtime", SLICE, *properties], check=True)
        if may_run and frozen:
            subprocess.run(["systemctl", "--user", "thaw", SLICE], check=True)


def run(command):
    reservation = None
    if command[:1] == ["--ram-gb"]:
        try:
            gb = float(command[1])
            if not math.isfinite(gb) or gb <= 0:
                raise ValueError()
            reservation = math.ceil(gb * 1e9)
        except (IndexError, ValueError, OverflowError):
            raise SystemExit("--ram-gb requires a positive finite number")
        command = command[2:]
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        raise SystemExit("Usage: python3 monitor/local_usage.py [--ram-gb N] -- COMMAND [ARGS...]")
    _, caps, error = read_caps()
    if error:
        raise SystemExit(f"Check USAGE_CAP.txt before starting work: {error}")
    if any(caps.get(key) == 0 for key in ("CPUS", "RAM_GB", "CPU_HOURS", "DISK_GB")):
        raise SystemExit("Local work has a zero limit in USAGE_CAP.txt.")
    if "DISK_GB" in caps:
        disk = allocated_bytes(ROOT)
        if disk >= caps["DISK_GB"] * 1e9:
            raise SystemExit("Project disk use meets or exceeds DISK_GB.")
    subprocess.run(["systemctl", "--user", "start", SLICE], check=True)
    previous = sample()
    if previous["cpu_usec"] / 3_600_000_000 >= caps.get("CPU_HOURS", float("inf")):
        raise SystemExit("Local CPU-hour limit reached.")
    child = launch(command, reservation)
    try:
        while child.poll() is None:
            try:
                child.wait(timeout=1)
            except subprocess.TimeoutExpired:
                watch_resources()
                sample()
    finally:
        sample(final=True)
    return child.returncode


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
