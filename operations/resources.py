"""Run one reference job in an accounted Linux cgroup with live host headroom.

Usage: python3 operations/resources.py --cpus 1 --ram-gb 3 -- COMMAND ...
All workers use the same project lock and systemd slice. During this restart
reference jobs run one at a time, including child processes such as FFmpeg.
"""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from common import STATE, caps, check_totals, disk_usage, lock, store

SLICE="ruptureimaging.slice"
GROUP=Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service")/SLICE
LEDGER=STATE/"local_usage.json"


def stat_value(path,name):
    return int(dict(line.split() for line in path.read_text().splitlines())[name])


def account():
    """Continue the project totals across restarts of the Linux cgroup or host."""
    with lock(STATE/"local_usage.lock"):
        history=json.loads(LEDGER.read_text()) if LEDGER.exists() else dict(cpu_usec=0,peak_cpus=0.,peak_memory_bytes=0)
        try:
            cpu=stat_value(GROUP/"cpu.stat","usage_usec")
            memory=int((GROUP/"memory.peak").read_text())
            generation=Path("/proc/sys/kernel/random/boot_id").read_text().strip()+":"+str(GROUP.stat().st_ino)
        except FileNotFoundError:
            return history
        now=time.monotonic()
        same=history.get("generation")==generation and cpu>=history.get("last_cpu",0)
        history["cpu_usec"]+=cpu-history.get("last_cpu",0) if same else cpu
        dt=now-history.get("sample_time",now)
        if same and dt>=.10:
            history["peak_cpus"]=max(history["peak_cpus"],(cpu-history["sample_cpu"])/1.e6/dt)
        if dt>=.10 or not same:
            history.update(sample_time=now,sample_cpu=cpu)
        history.update(last_cpu=cpu,generation=generation,peak_memory_bytes=max(memory,history["peak_memory_bytes"]))
        store(LEDGER,history)
        return history


def reading():
    ticks=list(map(int,Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    own=stat_value(GROUP/"cpu.stat","usage_usec") if GROUP.exists() else 0
    return sum(ticks),ticks[3]+ticks[4],own,time.monotonic()


def headroom(before,after,limits):
    total,idle,own,seconds=[b-a for a,b in zip(before,after)]
    busy=(os.cpu_count() or 1)*(1-idle/max(1,total))
    other=max(0.,busy-own/(max(.001,seconds)*1.e6))
    cpu=min(limits.get("CPUS",math_inf()),.78*(os.cpu_count() or 1)-other)
    mem={k:int(v.split()[0])*1024 for k,v in [line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines()]}
    own_mem=stat_value(GROUP/"memory.stat","anon") if GROUP.exists() else 0
    ram=min(limits.get("RAM_GB",math_inf())*1e9,mem["MemAvailable"]-.22*mem["MemTotal"]+own_mem)
    return cpu,ram


def math_inf():
    return float("inf")


def run(args):
    if not args.command or args.cpus<=0 or args.ram_gb<=0:raise ValueError("Supply a command and positive resources")
    with lock(STATE/"reference-run.lock"):
        usage_file=STATE/"ai-account.json"
        if not usage_file.exists():raise ValueError("Refresh project status before starting a reference job")
        limits=caps()
        if check_totals(limits,account(),json.loads(usage_file.read_text()),disk_usage()):
            raise ValueError("Project budget reached")
        before=reading()
        time.sleep(.3)
        after=reading()
        cpu,ram=headroom(before,after,limits)
        reserve=int(args.ram_gb*1e9)
        if cpu<.05 or ram<reserve:raise ValueError("Insufficient shared host headroom")
        quota=max(1,int(100*min(cpu,args.cpus)))
        unit=f"rupture-reference-{os.getpid()}.scope"
        command=args.command[1:] if args.command[0]=="--" else args.command
        child=subprocess.Popen(["systemd-run","--user","--quiet","--scope","--unit",unit,"--slice",SLICE,
            "-p",f"CPUQuota={quota}%","-p",f"MemoryMax={reserve}","-p","MemorySwapMax=0","--",*command])
        active=STATE/"reference-job.json"
        store(active,dict(unit=unit,cpus=args.cpus,reserved_memory=reserve,started=time.time()))
        try:
            next_check=0
            while child.poll() is None:
                time.sleep(1)
                if child.poll() is not None:break
                before,after=after,reading()
                usage=account()
                limits=caps()
                cpu,ram=headroom(before,after,limits)
                if cpu<.01 or ram<reserve:
                    raise RuntimeError("Reference job stopped because other workloads consumed the reserved headroom")
                target=max(1,int(100*min(cpu,args.cpus)))
                if target!=quota:
                    subprocess.run(["systemctl","--user","set-property","--runtime",unit,f"CPUQuota={target}%"],check=True)
                    quota=target
                if time.monotonic()>=next_check:
                    if check_totals(limits,usage,json.loads(usage_file.read_text()),disk_usage()):
                        raise RuntimeError("Project budget reached")
                    next_check=time.monotonic()+60
            return child.wait()
        finally:
            if child.poll() is None:
                subprocess.run(["systemctl","--user","stop",unit],check=False)
                child.wait()
            active.unlink(missing_ok=True)
            account()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpus",type=int,required=True)
    parser.add_argument("--ram-gb",type=float,required=True)
    parser.add_argument("command",nargs=argparse.REMAINDER)
    sys.exit(run(parser.parse_args()))
