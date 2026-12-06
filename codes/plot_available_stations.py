"""Map broadband stations that returned vertical waveforms at 00:00 UTC yesterday.

Use the same catalog-wide request queue, EarthScope control and time budget as event downloads.
Read MiniSEED headers to verify each network and station. Keep the map sample separate from
the full roster and from the 10 km minimum spacing used for an earthquake.
"""

from figure_titles import heading as figure_heading
import argparse
import csv
import os
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from io import BytesIO
from itertools import zip_longest
from threading import Event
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
from download_queue import DownloadStopped, center_name
from federated import Cache, Federation, read_mseed


def previous_day():
    return (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()


def geographically_distributed_requests(channels, coordinates):
    """Visit different parts of an archive early, with one channel per station first."""
    cells = defaultdict(list)
    another_channel = []
    seen = set()
    for channel in sorted(channels, key=lambda key: (key[3] != "HHZ", key)):
        if channel[:2] in seen:
            another_channel.append(channels[channel])
            continue
        seen.add(channel[:2])
        lat, lon = coordinates[channel]
        cells[(int((lat+90)//15), int((lon+180)//15))].append(channels[channel])
    order = (batch for layer in zip_longest(*cells.values()) for batch in layer if batch is not None)
    return [*order, *another_channel]


def permanent_network(code):
    """Exclude the FDSN temporary code ranges and year-suffixed project codes."""
    return not re.fullmatch(r"[0-9XYZ][A-Z0-9]|[A-Z0-9]{1,4}(?:19|20)\d{2}", code)


def station_minutes(cache, day, prior=(), skip_centers=()):
    """Count only returned MiniSEED. A follow-up requests missing sites in smaller groups."""
    prior_sites = {row[:2]: row for row in prior if permanent_network(row[0])}
    start = UTCDateTime(day + "T00:00:00")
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
            if ch not in ("BHZ","HHZ") or not permanent_network(n):
                continue
            service = federation.service(None,None,n,s,loc,ch,center)
            if service:
                key = (n,s,loc or "--",ch)
                coords[key] = (float(lat),float(lon))
                host = service.split("/fdsnws/")[0]
                if key[:2] not in prior_sites and center_name(host) not in skip_centers:
                    hosts[host][key] = (*key,str(start),str(start+60))
    # A catalog spanning several continents has often already found stations at an
    # archive whose federated metadata is unavailable today. Reuse only a channel
    # and its last working route. It still must return today's requested minute.
    recent=Path(__file__).resolve().parents[2]/"data/backprojection"
    year=int(day[:4])
    previous=[]
    for y in range(year-2,year+1):
        files=sorted(recent.glob(f"{y}*/selected_channels.tsv"))
        previous.extend(files[i] for i in np.unique(np.linspace(0,len(files)-1,min(8,len(files)),dtype=int)))
    for table in reversed(previous):
        with table.open() as history:
            for row in csv.DictReader(history,delimiter="\t"):
                n,s,loc,ch=(row[k] for k in ("net","sta","loc","cha"))
                if not permanent_network(n) or ch not in ("HHZ","BHZ") or (n,s) in prior_sites:continue
                key=(n,s,loc or "--",ch)
                host=(row.get("waveform_source") or row["provider"]).split("/fdsnws/")[0].rstrip("/")
                if not host.startswith("https://") or center_name(host) in skip_centers:continue
                # Do not replace current coordinates when a channel or vault moved.
                coords.setdefault(key,(float(row["lat"]),float(row["lon"])))
                hosts[host].setdefault(key,(*key,str(start),str(start+60)))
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
    batches={h:geographically_distributed_requests(hosts[h], coords) for h in centers}
    size = 55 if prior else 150
    for i in range(0,max((len(v) for v in batches.values()),default=0),size):
        tasks.extend((h,batches[h][i:i+size]) for h in centers if len(batches[h])>i)
    found=set()
    if tasks:
        with ThreadPoolExecutor(12) as pool:
            # Admit EarthScope first. Other archives can send data while its first
            # waveform request is in progress. The global queue bounds every start.
            first_started = Event()
            cache.run._first_earthscope = first_started
            first = pool.submit(read_batch, tasks[0])
            try:
                if center_name(tasks[0][0]) == "earthscope":
                    while not first.done() and not first_started.wait(.1):
                        try:
                            cache.run.check("earthscope")
                        except DownloadStopped:
                            break
            finally:
                cache.run._first_earthscope = None
            for batch in pool.map(read_batch,tasks[1:]):
                found.update(batch)
            found.update(first.result())
    sites = dict(prior_sites)
    for key in sorted(found,key=lambda k:(k[3]!="HHZ",k)):
        sites.setdefault(key[:2],(*key,*coords[key]))
    exhausted = {center for center, errors in cache.run.errors.items() if errors >= 3}
    exhausted.update(skip_centers)
    failures = set(federation.failures) | {f"{c}: error limit" for c in exhausted}
    return sorted(sites.values()), len(set(prior_sites) | {k[:2] for k in coords}), sorted(failures), sorted(exhausted)


def draw(out, day, sites, offered, failures=()):
    """Map the stations that returned waveforms during this UTC minute."""
    lat,lon=np.asarray([s[-2:] for s in sites],dtype=float).reshape(-1,2).T
    ids=np.array([".".join(s[:2]) for s in sites])
    keep=(spaced_stations(lat,lon,ids,np.ones(len(sites),bool),np.ones(len(sites)),np.ones(len(sites)),50)
          if sites else np.zeros(0,dtype=bool))
    from station_maps import StationMap, REGIONS, OTHER, region_for
    fig,ax=plt.subplots(figsize=(9.0,6.0))
    fig.subplots_adjust(left=.025,right=.975,top=.86,bottom=.19)
    geo=StationMap(ax,lon,lat,world=True)
    groups=np.asarray([region_for(a,b) or "Other" for a,b in zip(lat,lon)])
    for name,color in [("Other",OTHER), *((name,v[1]) for name,v in REGIONS.items())]:
        chosen=keep & (groups==name)
        geo.stations(lon[chosen],lat[chosen],marker="^",s=10,color=color,zorder=3)
    for name,((a,b),color,_) in REGIONS.items():
        x,y=geo.xy(b,a)
        ax.plot(x,y,"+",ms=19,mew=5,color="white",zorder=4)
        ax.plot(x,y,"+",ms=17,mew=3,color=color,zorder=5)
        ax.annotate(name,(x,y),xytext=(6,8),textcoords="offset points",fontsize=8,zorder=6,
                    bbox=dict(fc="white",ec="none",alpha=.86,pad=1))
    figure_heading(fig, f"Broadband stations with returned waveforms  ·  {day} 00:00 UTC",fontsize=14,y=.95)
    fig.text(.5,.865,("Incomplete archive coverage" if failures else "Waveform search complete")+
             f"  ·  N={len(sites):,} verified stations",ha="center",fontsize=10)
    fig.text(.5,.105,f"Triangles show {int(keep.sum()):,} verified stations at least 50 km apart. Colors match the regional centers (+).",
             ha="center",fontsize=8)
    fig.text(.5,.072,f"One minute of HHZ or BHZ was returned from {len(sites):,} stations. Gray denotes stations outside these regions.",
             ha="center",fontsize=8)
    fig.text(.5,.039,"Equal Earth projection. Empty regions can include stations at archives that did not respond.",
             ha="center",fontsize=8)
    for ext in ("png","pdf"):
        fig.savefig(out/("available_stations."+ext),dpi=180,facecolor="white")
    plt.close(fig)
    return int(keep.sum())


def search_summary(out, day, offered, returned, failures, exhausted):
    """Distinguish a confirmed station from a data center that could not complete the search."""
    with (out / "available_stations_search.tsv").open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("date_UTC", "offered_stations", "waveform_confirmed_stations", "search", "incomplete_archives", "archives_at_error_limit", "minute_UTC"))
        centers = sorted({reason.split(": ", 1)[0] for reason in failures})
        writer.writerow((day, offered, returned, "partial" if failures else "completed", ", ".join(centers), ", ".join(exhausted), "00:00"))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--continue-from", type=Path, help="Earlier verified results for this same UTC minute")
    parser.add_argument("--skip-archive", action="append", default=[], help="Honor an archive stop recorded in a prior search")
    args=parser.parse_args()
    day=previous_day()
    cache=Cache(args.cache,event="station-map-"+day)
    cache.run.campaign = os.environ.get("RUPTURE_DOWNLOAD_RUN") or "open-broadband-map-" + day
    prior, skip = [], []
    if args.continue_from:
        with (args.continue_from / "available_stations.tsv").open() as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if row["date_UTC"] != day or row.get("minute_UTC") != "00:00":
                    raise ValueError("The earlier waveform minute is for another date")
                prior.append((row["network"],row["station"],row["location"],row["channel"],
                              float(row["latitude"]),float(row["longitude"])))
        with (args.continue_from / "available_stations_search.tsv").open() as stream:
            previous = next(csv.DictReader(stream, delimiter="\t"))
        skip = [v for v in previous.get("archives_at_error_limit","").split(", ") if v]
    sites,offered,failures,exhausted=station_minutes(cache,day,prior,[*skip, *args.skip_archive])
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    # An empty, but completed, survey records today's dated uncertainty. A
    # failed EarthScope preflight has already stopped station_minutes above.
    if not sites and not offered:
        raise RuntimeError(f"No station inventory or waveforms returned for {day}. {failures}")
    with (out/"available_stations.tsv").open("w") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(("date_UTC","network","station","location","channel","latitude","longitude","minute_UTC"))
        w.writerows((day,*s,"00:00") for s in sites)
    search_summary(out, day, offered, len(sites), failures, exhausted)
    drawn = draw(out, day, sites, offered, failures)
    print(day, "offered",offered,"returned",len(sites),"drawn",drawn, "archive replies",failures)


if __name__=="__main__":
    main()
