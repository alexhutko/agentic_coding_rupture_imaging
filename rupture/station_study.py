"""Nested array sensitivity and core-count timings, always using identical grid and band."""
import argparse
import csv
from pathlib import Path
from time import monotonic

import numpy as np
from .backprojection import bp
from .catalog import event_keys, event_name, events
from .workflow import load_array
from .diagnostics import summarize, tracks
from .transport import data_root


def compare(event, data, counts, cpus, output):
    output.mkdir(parents=True,exist_ok=True)
    n=len(data["ids"])
    results=[]
    start=monotonic()
    full=bp(event,data,cpus=cpus,thin_clusters=False)
    wall=monotonic()-start
    t,x,y,power=tracks(full)
    useful=power>=.15*max(power)
    for k in sorted({min(size,n) for size in [*counts,n]}):
        tic=monotonic()
        trial=full if k==n else bp(event,data,stations=k,cpus=cpus,thin_clusters=False)
        elapsed=wall if k==n else monotonic()-tic
        tt,xt,yt,pt=tracks(trial)
        _,full_idx,sub_idx=np.intersect1d(t,tt,return_indices=True)
        use=useful[full_idx]
        err=np.hypot(xt[sub_idx]-x[full_idx],yt[sub_idx]-y[full_idx])[use]
        info=summarize(trial);arf=info["arf"]
        results.append(dict(event=event["id"],event_name=event_name(event),sites=k,cpus=cpus,imaging_s=round(elapsed,3),
                            east_width_km=arf["east_width_km"],north_width_km=arf["north_width_km"],
                            bright_frames_compared=len(err),median_offset_km=round(float(np.median(err)),2),
                            p90_offset_km=round(float(np.percentile(err,90)),2),
                            peak_time_change_s=float(tt[np.argmax(pt)]-t[np.argmax(power)])))
    path=output/f'{event_name(event)}-{cpus}cpu.csv'
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=results[0],lineterminator="\n")
        writer.writeheader();writer.writerows(results)
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference");parser.add_argument("--cpus",type=int,default=1)
    parser.add_argument("--counts",type=int,nargs="+",default=[25,50,75,100])
    args=parser.parse_args()
    event=next(e for e in events() if args.reference in event_keys(e))
    data,_,_=load_array(event)
    rows=compare(event,data,args.counts,args.cpus,data_root().parent/"results"/"station-study")
    for row in rows:print(row,flush=True)
