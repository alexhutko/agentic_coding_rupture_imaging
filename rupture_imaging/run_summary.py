"""Record per-run resource use and the scientific quantities a run can support."""

import json
from pathlib import Path
import resource
import subprocess
import sys

from .fdsn import atomic


def process_usage():
    """Prefer the dedicated Linux job scope; a host-wide cgroup would overcount."""
    parent = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    stats = dict(
        cpu_seconds=parent.ru_utime + parent.ru_stime + children.ru_utime + children.ru_stime,
        memory_note="largest single process",
        peak_memory_bytes=max(parent.ru_maxrss, children.ru_maxrss)
        * (1 if sys.platform == "darwin" else 1024),
    )
    if not Path("/proc/self/cgroup").is_file():
        return stats
    for line in Path("/proc/self/cgroup").read_text().splitlines():
        if not line.startswith("0::"):
            continue
        group = Path("/sys/fs/cgroup") / line.split("::", 1)[1].lstrip("/")
        if not group.name.startswith("rupture-reference-"):
            continue
        peak = group / "memory.peak"
        if peak.is_file():
            stats.update(peak_memory_bytes=int(peak.read_text()), memory_note="whole job cgroup")
        quota, period = (group / "cpu.max").read_text().split()
        if quota != "max":
            stats["reserved_cpus"] = float(quota) / float(period)
    return stats


def summary(output, manifest, usage):
    """For historical runs, pass only measurements actually recorded at the time."""
    products = manifest.get("products", {})
    size = int(
        subprocess.check_output(["du", "-s", "-B1", "--", str(output)], text=True).split()[0]
    )

    def number(key, factor=1, unit=""):
        return f"{usage[key] * factor:.3f}{unit}" if key in usage else "unmeasured"

    rows = [
        f"EarthScope reference    {manifest['event']['Time']} UTC  |  {manifest['array']}  |  root {manifest['root']}",
        f"Run status             {manifest['status']}",
        f"Waveform input         {manifest.get('input_type', 'observed')}",
        f"Stations in stack      {products.get('accepted_stations', 'see native final station file')}",
        f"Wall time              {manifest['seconds']:.1f} s",
        f"Reserved CPUs          {number('reserved_cpus')}",
        f"Local CPU              {number('cpu_seconds', 1 / 3600, ' core-h')}",
        f"Peak memory            {number('peak_memory_bytes', 1e-9, ' GB')}  {usage.get('memory_note', '')}",
        f"Retained run files     {size / 1e6:.2f} MB before this summary; shared raw cache separate",
        f"Peak working files     {number('peak_working_bytes_sampled', 1e-6, ' MB')} (sampled)",
        f"Native frames          {products.get('peak_frames', 'unavailable')}",
        f"Event magnitude/depth  {manifest['event']['Magnitude']} / {manifest['event']['Depth']} km (archived origin)",
        "Rupture speed, duration and unilateral fraction require independent scientific review.",
        "Per-frame locations and powers are in data/. Receiver evidence is in figures/ when collected.",
    ]
    if manifest.get("error"):
        rows.append("Failure                " + manifest["error"])
    atomic(output / "summary.txt", ("\n".join(rows) + "\n").encode())


if __name__ == "__main__":
    run = Path(sys.argv[1])
    summary(
        run,
        json.loads((run / "manifest.json").read_text()),
        json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {},
    )
