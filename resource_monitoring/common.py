"""Project paths, private accounting and the numeric resource limits."""

from contextlib import contextmanager
import fcntl
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[1]
STATE = (REPO / ".status").resolve()
PROJECT = STATE.parent
LIMITS = REPO / "USAGE_CAP.txt"

def nice_catalog_work():
    """Run batch work at nice +10, preserving any lower priority inherited from the host."""
    if hasattr(os, "getpriority"):
        current = os.getpriority(os.PRIO_PROCESS, 0)
        if current < 10:
            os.setpriority(os.PRIO_PROCESS, 0, 10)


@contextmanager
def lock(path):
    with path.open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def write(path, data, mode=0o600):
    data = data.encode() if isinstance(data, str) else data
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(data)
            handle.flush()
            os.fchmod(handle.fileno(), mode)
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def store(path, obj):
    write(path, json.dumps(obj, indent=2) + "\n")


def caps():
    """The public cap file is editable by any user. Only fixed numeric keys have meaning."""
    fd = os.open(LIMITS, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd) as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise ValueError("USAGE_CAP must be a regular file")
        raw = handle.read(8193)
    if len(raw) > 8192:
        raise ValueError("USAGE_CAP exceeds 8 KiB")
    values = {}
    seen = set()
    for line in raw.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if (
            not sep
            or key in seen
            or not re.fullmatch(
                r"(AI_USD|CPU_HOURS|AI_HOURS|CPUS|DISK_GB|RAM_GB|AI_HOURS\.(low|medium|high|xhigh|max|ultra)\.(standard|fast|ultrafast))",
                key,
            )
        ):
            raise ValueError("Invalid or duplicate cap key")
        seen.add(key)
        if value:
            amount = float(value)
            if (
                not math.isfinite(amount)
                or amount < 0
                or (key == "CPUS" and not amount.is_integer())
            ):
                raise ValueError("Invalid numeric cap")
            values[key] = amount
    if not seen:
        raise ValueError("Empty cap file")
    return values


def disk_usage():
    """Count allocated bytes, tolerating ordinary deletion during directory scans."""
    # Atomic ledger writes and movie-frame cleanup can unlink files while du
    # is walking. Ignore only ENOENT diagnostics, propagate all other errors.
    result = subprocess.run(
        ["du", "-s", "-B1", "--", str(PROJECT)],
        text=True,
        capture_output=True,
        env={**os.environ, "LC_ALL": "C"},
    )
    if result.returncode and (
        not result.stderr
        or any("No such file or directory" not in msg for msg in result.stderr.splitlines())
    ):
        raise OSError(result.stderr)
    return int(result.stdout.split()[0])


def check_totals(limits, ledger, usage, disk):
    hours = usage["hours"]
    actual = {
        "AI_USD": usage["dollars"],
        "AI_HOURS": sum(hours.values()),
        "CPU_HOURS": ledger["cpu_usec"] / 3.6e9,
        "DISK_GB": disk / 1e9,
    }
    actual.update({"AI_HOURS." + k: v for k, v in hours.items()})
    return [key for key, value in actual.items() if key in limits and value >= limits[key]]
