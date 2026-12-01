"""Stage public reference arrays and retain distinct, resumable method outcomes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import time

from .catalog import event_dir, event_keys, event_name, events, REPO
from .transport import data_root,save_json


def run_references(names,methods,cpus,force=False):
    root=data_root().parent/"results"
    for name in names:
        e=next(row for row in events() if name in event_keys(row))
        for method in methods:
            extra=["--array","JP"] if method!="cmt" and "us6000f02w" in (e["id"],*e.get("aliases","").split("|")) else []
            expected="JP" if extra else None
            location=event_dir(root/("development" if e["reference"] else "catalog"),e)
            if not force and any((existing.parent/"rupture.mp4").exists() and (expected is None or existing.parent.parent.name==expected)
                   for existing in location.glob(f"*/{method}/summary.json")):
                continue
            scripts={"bp":"run_BP.py","music":"run_MUSIC.py","cs":"run_CS.py","cmt":"run_CMT.py"}
            cmd=[sys.executable,str(REPO/scripts[method]),e["id"],"--cpus",str(cpus),*extra]
            out=event_dir(root/"attempts",e);out.mkdir(parents=True,exist_ok=True)
            with (out/(method+".log")).open("a") as log:
                log.write(f"Run started at {time()} UTC epoch\n");log.flush()
                result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
            print(name,method,result.returncode,flush=True)
            save_json(out/(method+".json"),dict(event=e["id"],event_name=event_name(e),method=method,returncode=result.returncode,
                         timestamp=time(),status="complete" if result.returncode==0 else "pending review"))
            if result.returncode and method=='bp':
                break  # Other array methods share these waveforms; preserve the failure for retry.


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+')
    p.add_argument('--methods',nargs='+',default=['bp','music','cs'])
    p.add_argument('--cpus',type=int,default=4)
    p.add_argument('--force',action='store_true',help='repeat previously completed reference fits')
    a=p.parse_args();run_references(a.names,a.methods,a.cpus,a.force)
