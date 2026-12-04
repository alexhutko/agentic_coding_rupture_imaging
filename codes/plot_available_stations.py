"""Map broadband stations that returned vertical waveforms at noon UTC yesterday.

Use the same catalog-wide request queue, EarthScope control and time budget as event downloads.
Read MiniSEED headers to verify each network and station. Keep the map sample separate from
the full roster and from the 10 km minimum spacing used for an earthquake.
"""
import argparse
import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from obspy import UTCDateTime
import requests
from bp_data import spaced_stations
from bp_params import FIXED_ARRAY_CENTERS
from bp_plots import read_lines
from download_queue import center_name
from federated import Cache, Federation, read_mseed


def previous_day():
    return (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()


def station_minutes(cache, day):
    start = UTCDateTime(day + "T12:00:00")
    federation = Federation(cache)
    cache.verify_earthscope()
    catalog = federation.catalog(start, start + 60, 0, 0, 0, 180)
    hosts = defaultdict(dict)
    coords = {}
    center = ""
    for line in catalog.splitlines():
        if line.startswith("#DATACENTER="):
            center = line.split("=",1)[1].split(",")[0]
        elif line and not line.startswith("#") and "|" in line:
            n,s,loc,ch,lat,lon = line.split("|")[:6]
            if ch not in ("BHZ","HHZ"):
                continue
            service = federation.service(None,None,n,s,loc,ch,center)
            if service:
                key = (n,s,loc or "--",ch)
                coords[key] = (float(lat),float(lon))
                host = service.split("/fdsnws/")[0]
                hosts[host][key] = (*key,str(start),str(start+60))
    def read_batch(task):
        host, selections = task
        try:
            body = "".join(" ".join(r)+"\n" for r in selections)
            reply = cache.fetch(host+"/fdsnws/dataselect/1/query",body=body,kind="waveform",optional=True)
            returned = set()
            for tr in read_mseed(BytesIO(reply), headonly=True) if reply else ():
                st=tr.stats
                key=(st.network,st.station,st.location or "--",st.channel)
                if key in coords and st.npts>1 and st.endtime>=start and st.starttime<start+60:
                    returned.add(key)
            return returned
        except (requests.RequestException,ValueError,OSError) as error:
            federation.failures.append(f"{center_name(host)}: {type(error).__name__}")
            return set()
    tasks = []
    # Submit EarthScope first, then interleave other archives so large requests
    # for a single center cannot consume the entire 280 s search budget.
    centers=sorted(hosts,key=lambda h:(center_name(h)!="earthscope",h))
    batches={h:list(hosts[h].values()) for h in centers}
    for i in range(0,max((len(v) for v in batches.values()),default=0),180):
        tasks.extend((h,batches[h][i:i+180]) for h in centers if len(batches[h])>i)
    found=set()
    if tasks:
        found.update(read_batch(tasks[0]))
        with ThreadPoolExecutor(6) as pool:
            for batch in pool.map(read_batch,tasks[1:]):
                found.update(batch)
    sites = {}
    for key in sorted(found,key=lambda k:(k[3]!="HHZ",k)):
        sites.setdefault(key[:2],(*key,*coords[key]))
    return sorted(sites.values()), len({k[:2] for k in coords}), sorted(set(federation.failures))


def draw(out, day, sites, offered):
    """Map the stations that returned waveforms during this UTC minute."""
    lat,lon=np.array([s[-2:] for s in sites]).T
    ids=np.array([".".join(s[:2]) for s in sites])
    keep=spaced_stations(lat,lon,ids,np.ones(len(sites),bool),np.ones(len(sites)),np.ones(len(sites)),50)
    fig,ax=plt.subplots(figsize=(12,6))
    fig.subplots_adjust(left=.045,right=.98,top=.875,bottom=.18)
    x,y=read_lines("coast_110m.txt")
    ax.plot(x,y,color=".53",lw=.5)
    ax.scatter(lon[keep],lat[keep],marker="^",s=9,color="#236793",zorder=3)
    centers = {**FIXED_ARRAY_CENTERS, "Alaska": (63., -150.)}
    for name,(a,b) in centers.items():
        ax.plot(b,a,"+",color="#a73522",mew=1.5,ms=10,zorder=4)
        ax.annotate(name,(b,a),xytext=(6,8),textcoords="offset points",fontsize=8, zorder=5,
                    bbox=dict(fc="white", alpha=.90, ec="none", pad=1.3))
    ax.set(xlim=(-180,180),ylim=(-88,87),xlabel="Longitude (°)",ylabel="Latitude (°)")
    fig.suptitle(f"Broadband stations with returned waveforms  ·  {day} 12:00 UTC",fontsize=16)
    ax.set_title(f"Vertical broadband P channels  ·  N={len(sites):,} stations",fontsize=10)
    fig.text(.055,.04,f"Triangles show {keep.sum():,} sites at least 50 km apart on this map. Plus signs mark the North America, Europe, Australia and Alaska array centers.\n"
             f"The archive search returned waveforms for {len(sites):,} of {offered:,} stations offered for this minute. Earthquake arrays use 10 km spacing after P-wave selection.",fontsize=9)
    for ext in ("png","pdf"):
        fig.savefig(out/("available_stations."+ext),dpi=170)
    plt.close(fig)
    return int(keep.sum())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    day=previous_day()
    cache=Cache(args.cache,event="station-map-"+day)
    sites,offered,failures=station_minutes(cache,day)
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    # A failed control must never replace yesterday's confirmed map with an empty map.
    if not sites:
        raise RuntimeError(f"No waveform minute verified for {day}. Offered {offered} stations. {failures}")
    with (out/"available_stations.tsv").open("w") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(("date_UTC","network","station","location","channel","latitude","longitude"))
        w.writerows((day,*s) for s in sites)
    drawn = draw(out, day, sites, offered)
    print(day, "offered",offered,"returned",len(sites),"drawn",drawn, "archive replies",failures)


if __name__=="__main__":
    main()
