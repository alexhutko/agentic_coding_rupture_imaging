"""Room to run? Checks this project's programs against USAGE_CAP.txt, and the whole computer against
the 20% that must stay free for other users, before a step starts.

    import resources
    ok, why = resources.room(cpus=8, memory_gb=24)

The cron trigger then leaves the step for the next minute.
"""
import os
import time

import psutil

import settings

FREE_SHARE = 0.20                                   # of the computer, kept free for other users


def caps():
    """{'CPUS': 8.0, 'RAM_GB': 16.0, 'DISK_GB': 100.0}; a blank value means no cap."""
    found = {}
    if settings.USAGE_CAP.is_file():
        for line in settings.USAGE_CAP.read_text().splitlines():
            name, equals, value = line.partition("=")
            if equals and value.strip() and not line.lstrip().startswith("#"):
                found[name.strip()] = float(value)
    return found


def project_cpu_memory(seconds=1.0):
    """(processors busy, memory in GB) of this project's other programs: those started in this folder."""
    here, programs = str(settings.REPO), []
    for p in psutil.process_iter():
        try:
            if p.pid != os.getpid() and p.uids().real == os.getuid() and p.cwd().startswith(here):
                p.cpu_percent(None)
                programs.append(p)
        except (psutil.Error, OSError):
            continue
    time.sleep(seconds)
    cpu = memory = 0.0
    for p in programs:
        try:
            cpu += p.cpu_percent(None) / 100
            memory += p.memory_info().rss / 1e9
        except psutil.Error:
            continue
    return cpu, memory


def project_disk_gb():
    """GB used by the data and results folders (the part that grows)."""
    total = 0
    for top in (settings.DATA_DIR, settings.RESULTS_DIR):
        for folder, _, files in os.walk(top):
            total += sum(os.path.getsize(os.path.join(folder, f)) for f in files)
    return total / 1e9


def room(cpus, memory_gb):
    """(True, '') if a job of this size fits under the caps and leaves 20% of the computer free;
    otherwise (False, the reason). On a small computer a job never counts for more than half of it."""
    cap, cores = caps(), psutil.cpu_count()
    cpus = min(cpus, cores / 2)
    used_cpu, used_memory = project_cpu_memory()
    busy, memory = psutil.cpu_percent(interval=1.0) / 100 * cores, psutil.virtual_memory()
    if "CPUS" in cap and used_cpu + cpus > cap["CPUS"]:
        return False, f"this project uses {used_cpu:.1f} processors; {cpus:g} more would pass the cap of {cap['CPUS']:g}"
    if busy + cpus > (1 - FREE_SHARE) * cores:
        return False, f"the computer is busy ({busy:.0f} of {cores} processors, all users); 20% must stay free"
    if "RAM_GB" in cap and used_memory + memory_gb > cap["RAM_GB"]:
        return False, f"this project uses {used_memory:.0f} GB memory; {memory_gb:g} more would pass the cap of {cap['RAM_GB']:g}"
    if memory.available / 1e9 - memory_gb < FREE_SHARE * memory.total / 1e9:
        return False, f"only {memory.available / 1e9:.0f} GB memory available (all users); 20% must stay free"
    if "DISK_GB" in cap and project_disk_gb() > cap["DISK_GB"]:
        return False, f"data and results use more than the cap of {cap['DISK_GB']:g} GB disk"
    return True, ""
