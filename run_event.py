#!/usr/bin/env python3
"""Run earthquake methods offline on previously staged arrays, displacement and model data."""
import argparse
import os
from pathlib import Path
import sys
import json
import subprocess
from time import monotonic

from rupture.transport import save_json

SCRIPTS={"bp":"run_BP.py","music":"run_MUSIC.py","cs":"run_CS.py","cmt":"run_CMT.py"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("event")
    p.add_argument("cache",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("device",choices=["cpu","gpu"])
    p.add_argument("--cpus",type=int,default=int(os.environ.get("SLURM_CPUS_PER_TASK",1)))
    p.add_argument("--methods",choices=['bp','music','cs','cmt'],nargs='+',default=['bp','music','cs','cmt'])
    args=p.parse_args()
    if args.device!='cpu':p.error('Only the CPU backend has been implemented')
    if not args.cache.is_dir() or args.cpus<1:p.error('Supply a staged cache directory and positive CPU count')
    os.environ['RUPTURE_DATA']=str(args.cache.resolve())
    os.environ['RUPTURE_OFFLINE']='1'
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=True)
    ledger=output/'attempts.json'
    attempts=json.loads(ledger.read_text()) if ledger.is_file() else {}
    for method in args.methods:
        dest=output/method
        command=[sys.executable,str(Path(__file__).resolve().parent/SCRIPTS[method]),args.event,
                 '--cpus',str(args.cpus),'--output',str(dest)]
        tic=monotonic()
        last_line=''
        with (output/(method+'.log')).open('a') as log:
            with subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as child:
                for line in child.stdout:
                    print(line,end='',flush=True);log.write(line)
                    if line.strip():last_line=line.strip()
                code=child.wait()
        if code==0:
            attempts[method]=dict(status='finished',result=f'{method}/summary.json')
        else:
            status='needs staging' if code==75 else 'requires review'
            attempts[method]=dict(status=status,exit_code=code,reason=last_line,log=method+'.log')
        attempts[method]['process_elapsed_s']=round(monotonic()-tic,3)
        save_json(ledger,attempts)
    if any(row['status']=='needs staging' for row in attempts.values()):return 75
    if any(row['status']!='finished' for row in attempts.values()):return 1
    return 0


if __name__=='__main__':sys.exit(main())
