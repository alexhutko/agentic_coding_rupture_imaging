#!/usr/bin/env python3
"""Run earthquake methods offline on previously staged arrays, displacement and model data."""
import argparse
import os
from pathlib import Path
import sys

from rupture.transport import MissingStage,save_json
from rupture.workflow import parser as method_parser,run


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
    attempts={}
    for method in args.methods:
        dest=output/method
        options=method_parser(method).parse_args([args.event,'--cpus',str(args.cpus),'--output',str(dest)])
        try:
            run(method,options)
            attempts[method]=dict(status='finished',result=f'{method}/summary.json')
        except MissingStage as exc:
            attempts[method]=dict(status='needs staging',reason=str(exc))
        except (ValueError,RuntimeError) as exc:
            attempts[method]=dict(status='requires review',reason=str(exc))
        save_json(output/'attempts.json',attempts)
    if any(row['status']=='needs staging' for row in attempts.values()):return 75
    if any(row['status']!='finished' for row in attempts.values()):return 1
    return 0


if __name__=='__main__':sys.exit(main())
