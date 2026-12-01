"""Read numeric guidance from the public cap file. Its contents are never executed."""
from decimal import Decimal, InvalidOperation
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import time
import tempfile

REPO = Path(__file__).resolve().parent.parent
HERE = (REPO / ".status").resolve()
ROOT = HERE.parent
CAP_FILE = REPO / "USAGE_CAP.txt"
PER_SETTING = re.compile(r"AI_HOURS\.(low|medium|high|xhigh|max|ultra)\.(standard|fast|ultrafast)$")
KEYS = {"AI_USD", "AI_HOURS", "CPU_HOURS", "CPUS", "DISK_GB", "RAM_GB"}


def save_text(path, text, mode=0o600):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        tmp = f.name
        try:
            f.write(text)
            f.flush()
            os.fchmod(f.fileno(), mode)
        except BaseException:
            os.unlink(tmp)
            raise
    try:
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def allocated_bytes(root):
    """Sample allocated disk blocks while workers atomically replace temporary files."""
    env=dict(os.environ,LC_ALL="C")
    for attempt in range(3):
        proc=subprocess.run(["du","-s","-B1","--",str(root)],capture_output=True,text=True,env=env)
        if proc.returncode==0:
            return int(proc.stdout.split()[0])
        transient=proc.returncode==1 and proc.stdout and proc.stderr and all(
            line.endswith("No such file or directory") for line in proc.stderr.splitlines())
        if not transient:
            proc.check_returncode()
        # A vanished directory entry is no longer occupying a block at that name.
        if attempt==2:
            return int(proc.stdout.split()[0])
        time.sleep(.02)

def read_caps(path=None):
    """Return a fingerprint, numeric caps, and a short diagnostic for invalid edits."""
    try:
        fd = os.open(path or CAP_FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError("expected a regular file")
            raw = f.read(8193)
    except (OSError, ValueError) as err:
        return "unreadable", {}, f"cannot read limits ({type(err).__name__})"
    digest = hashlib.sha256(raw).hexdigest()
    limits, seen = {}, set()
    try:
        if len(raw) > 8192:
            raise ValueError("cap file exceeds 8 KiB")
        for n, line in enumerate(raw.decode().splitlines(), 1):
            line = line.partition("#")[0].strip()
            if not line:
                continue
            key, sep, value = (part.strip() for part in line.partition("="))
            if not sep or (key not in KEYS and not PER_SETTING.fullmatch(key)) or key in seen:
                raise ValueError(f"invalid or duplicate key on line {n}")
            seen.add(key)
            if not value:
                continue
            number = Decimal(value)
            if not number.is_finite() or number < 0 or (number and not -12 <= number.adjusted() <= 15):
                raise ValueError(f"invalid limit on line {n}")
            if key == "CPUS" and number != number.to_integral_value():
                raise ValueError(f"CPUS must be a whole number on line {n}")
            limits[key] = float(number)
        if not seen:
            raise ValueError("no cap entries found")
    except (ValueError, InvalidOperation) as err:
        return digest, {}, str(err) if not isinstance(err, InvalidOperation) else "invalid numeric value"
    return digest, limits, ""
