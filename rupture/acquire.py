"""Discover provider routes and stage event epochs, responses and direct-P waveforms."""
from collections import defaultdict
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit

import numpy as np
from obspy import read, read_inventory, UTCDateTime
import requests

from .catalog import event_dir, event_name
from .geometry import dimensions, distance_deg, p_time
from .quality import clipped,sac_records
from .transport import Downloader, RetryLater, data_root, is_empty, save_json

REGIONS={"NA":(24,62,-127,-65), "EU":(36,67,-11,32), "AU":(-45,-12,112,155),
         "JP":(23,46,122,147), "AK":(52,71,-169,-130), "SA":(-49,10,-79,-36),
         "AF":(-36,-19,15,34)}
FED="https://service.earthscope.org/irisws/fedcatalog/1/query"
EIDA="https://www.orfeus-eu.org/eidaws/routing/1/query"


def atomic_bytes(path, content):
    path.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(content);f.flush();os.replace(tmp,path)
        finally:tmp.unlink(missing_ok=True)


def select_regions(event):
    scores=[]
    for name,(a,b,c,d) in REGIONS.items():
        dist=float(distance_deg(event['lat'],event['lon'],.5*(a+b),.5*(c+d)))
        if 27<=dist<=88:
            # Favor mature broadband arrays with useful teleseismic distances.
            bonus={"NA":12,"EU":10,"AU":5,"JP":2}.get(name,0)
            scores.append((abs(dist-62)-bonus,name))
    return [name for _,name in sorted(scores)]


def service(url,method):
    value=url.replace("http://","https://").rstrip("/")
    if "/fdsnws/" in value:value=value.split("/fdsnws/")[0]+f"/fdsnws/{method}/1/query"
    return value


def parse_routes(text,eida=False):
    """EIDA may specify a wildcard location. Station metadata resolves the channel epoch."""
    output=[];ds=st=None
    for line in text.splitlines():
        line=line.strip()
        if not line:continue
        if line.startswith("DATACENTER="):ds=st=None
        elif line.startswith("DATASELECTSERVICE="):ds=service(line.split("=",1)[1],"dataselect")
        elif line.startswith("STATIONSERVICE="):st=service(line.split("=",1)[1],"station")
        elif eida and line.startswith(("http://","https://")):
            ds=service(line,"dataselect");st=service(line,"station")
        elif ds and st:
            fields=line.split()
            if len(fields)==6 and "T" in fields[4]:output.append((st,ds,tuple(fields)))
    return output


def cached_routes(client,store,event,region):
    if region=="GSN" or region.startswith("AZ"):
        from .bp_inventory import survey_routes
        return survey_routes(client,event,region,store)
    lat1,lat2,lon1,lon2=REGIONS[region]
    origin=UTCDateTime(event["utc"]); stop=origin+1300+dimensions(event["mag"])[1]
    p=dict(starttime=str(origin).split(".")[0],endtime=str(stop).split(".")[0],net="*",sta="*",
           loc="*",cha="BHZ,HHZ",minlat=lat1,maxlat=lat2,minlon=lon1,maxlon=lon2)
    routes=[]; errors=[]
    for name,url,extra in [("fed",FED,dict(format="request",includeoverlaps="true")),
                           ("eida",EIDA,dict(format="post",service="dataselect"))]:
        target=store/(name+".routes")
        if not target.exists():
            try:response=client.request(url,{**p,**extra},kind="routes",expect_data=(name=="fed"))
            except requests.RequestException as err:
                errors.append((name,str(err)[:300]));continue
            if is_empty(response,"routes"):
                # Optional EIDA coverage can be absent for non-European arrays.
                continue
            atomic_bytes(target,response.content)
        routes.extend(parse_routes(target.read_text(),name=="eida"))
    if errors:save_json(store/"routing-errors.json",errors)
    if not routes:raise RuntimeError(f"No available provider routes for {region}: {errors}")
    return routes


def partition(rows,n=200):
    for i in range(0,len(rows),n):yield rows[i:i+n]


def selection_key(url,rows):
    return hashlib.sha256((url+repr(rows)).encode()).hexdigest()[:20]


def stage(event,region,client=None):
    """Cache successful responses; mirrors can supply channels absent from the primary."""
    client=client or Downloader()
    store=event_dir(data_root()/"fdsn",event)/region/"vertical-30-90"
    store.mkdir(parents=True,exist_ok=True)
    routes=cached_routes(client,store,event,region)
    providers=defaultdict(set)
    for st,ds,row in routes:providers[(st,ds)].add(row)
    origin=UTCDateTime(event["utc"]);duration=dimensions(event["mag"])[1]
    acquired=set();files=[];problems=[];deferred=[]
    # Try the largest inventory first, then every routed mirror for outstanding records.
    for (st,ds),offered in sorted(providers.items(),key=lambda x:-len(x[1])):
        queries=sorted(r for r in offered if tuple(r[:4]) not in acquired)
        for selection in partition(queries):
            key=selection_key(st,selection);xml=store/(key+".xml")
            try:
                if not xml.exists():
                    options=["level=response","format=xml"]
                    # A routing service can advertise wildcard locations or stations.
                    # Resolve these in a bounded directory request before fetching traces.
                    if region in REGIONS:
                        a,b,c,d=REGIONS[region]
                        options.extend([f"minlatitude={a}",f"maxlatitude={b}",f"minlongitude={c}",f"maxlongitude={d}"])
                    payload="\n".join(options+[" ".join(r) for r in selection])+"\n"
                    response=client.request(st,body=payload.encode(),kind="stationxml",expect_data=True)
                    if is_empty(response,"stationxml"):continue
                    atomic_bytes(xml,response.content)
                inv=read_inventory(str(xml),format='STATIONXML')
                windows={}
                for network in inv:
                    for site in network:
                        if region=="JP":
                            site_description=" ".join(str(v or "") for v in (site.site.name,site.site.country))
                            if network.code not in ("JP","BO") and "japan" not in site_description.lower():
                                continue
                        for channel in site:
                            if channel.code not in ("BHZ","HHZ") or channel.sample_rate<4:continue
                            ident=(network.code,site.code,channel.location_code or "--",channel.code)
                            if ident in acquired:continue
                            deg=float(distance_deg(event["lat"],event["lon"],channel.latitude,channel.longitude))
                            if not 30.<=deg<=90.:continue
                            pt=float(p_time(event["depth_km"],deg))
                            if not np.isfinite(pt):continue
                            start=origin+pt-65;end=origin+pt+duration+52
                            if (channel.start_date and channel.start_date>start) or (channel.end_date and channel.end_date<end):continue
                            windows[ident]=(*ident,str(start),str(end))
                for batch in partition(sorted(windows.values())):
                    key=selection_key(ds,batch);wave=store/(key+".mseed")
                    if not wave.exists():
                        _,resp=next(client.bulk(ds,batch,kind="waveform"))
                        if is_empty(resp,"waveform"):continue
                        atomic_bytes(wave,resp.content)
                    stream=read(str(wave),format="MSEED",headonly=True)
                    got={(tr.stats.network,tr.stats.station,tr.stats.location or "--",tr.stats.channel) for tr in stream}
                    acquired.update(got)
                    files.append(dict(wave=wave.name,xml=xml.name,provider=ds,stations=len(got),
                                      sha256=hashlib.sha256(wave.read_bytes()).hexdigest()))
            except RetryLater as err:
                deferred.append(dict(provider=urlsplit(ds).hostname,reason=str(err)))
                break
            except (requests.RequestException,ValueError,OSError) as err:
                problems.append(dict(provider=urlsplit(ds).hostname,rows=len(selection),error=str(err)[:240]))
    manifest=dict(event=event["id"],event_name=event_name(event),region=region,files=files,errors=problems,deferred=deferred,
                  routed_rows=len(routes),channels_returned=len(acquired))
    save_json(store/"manifest.json",manifest)
    if not files and deferred:raise RetryLater(deferred[0]["reason"])
    if not files:raise RuntimeError(f"No waveforms acquired for {event['id']}/{region}; see provider diagnostics")
    return store


def records(store, *, low_frequency=False):
    """Any time gap that splits a P/noise window must survive to the QC log."""
    manifest=json.loads((store/"manifest.json").read_text())
    for obj in manifest["files"]:
        inv=read_inventory(str(store/obj["xml"]),format="STATIONXML")
        streams=read(str(store/obj["wave"]),format="MSEED")
        yield from corrected_records(streams,inv,low_frequency=low_frequency)


def corrected_records(streams,inv,*,low_frequency=False):
    """Preserve physical gaps and check instrument rails before deconvolution."""
    streams.merge(method=0,fill_value=None)
    for tr in streams.split():
        try:
            coordinates=inv.get_coordinates(tr.id,tr.stats.starttime)
            if tr.stats.npts<tr.stats.sampling_rate*25:continue
            tr.stats.rupture_clipped=clipped(tr)
            nyq=tr.stats.sampling_rate/2.
            low1,low2=(.012,.032) if low_frequency else (.04,.08)
            tr.remove_response(inventory=inv,output="VEL",pre_filt=(low1,low2,min(2.,.75*nyq),min(3.,.95*nyq)),
                               water_level=60,zero_mean=True,taper=True)
        except (ValueError,LookupError,KeyError):
            continue
        yield tr,float(coordinates["latitude"]),float(coordinates["longitude"])


def local_records(directory):
    """Read local SAC or miniSEED with time-matched response StationXML in the same directory."""
    directory=Path(directory)
    yield from sac_records(directory)
    files=sorted(directory.iterdir())
    waves=[p for p in files if p.suffix.lower() in ('.mseed','.miniseed','.seed')]
    if not waves:return
    inventory=None
    for file in files:
        if file.suffix.lower() not in ('.xml','.stationxml'):continue
        piece=read_inventory(str(file),format='STATIONXML')
        inventory=piece if inventory is None else inventory+piece
    if inventory is None:raise ValueError('Local miniSEED input requires epoch-matched StationXML in the same directory')
    for file in waves:
        streams=read(str(file),format='MSEED').select(component='Z')
        yield from corrected_records(streams,inventory)
