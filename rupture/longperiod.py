"""Fetch epoch-correct long-period displacement records for moment-tensor inversion."""
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from obspy import read,read_inventory,UTCDateTime
from obspy.signal.rotate import rotate2zne,rotate_ne_rt
import requests

from .acquire import FED,EIDA,atomic_bytes,parse_routes,partition,selection_key
from .catalog import event_dir
from .geometry import SPHERE,dimensions
from .greens import DT,filter_displacement
from .transport import Downloader,MissingStage,RetryLater,data_root,is_empty,offline,save_json


def site_order(sites):
    """Preserve a spread of source azimuths and distances in a limited global array."""
    coords=np.array([[np.cos(np.radians(s["az"])),np.sin(np.radians(s["az"])),s['dist']/65.] for s in sites])
    picked=[];distance=np.full(len(sites),np.inf)
    while len(picked)<min(24,len(sites)):
        idx=int(np.argmax(distance));picked.append(idx)
        distance=np.minimum(distance,np.linalg.norm(coords-coords[idx],axis=1))
        distance[picked]=-1
    return [sites[i] for i in picked]


def station_sites(event, client, folder):
    site_file=folder/"sites.json"
    if site_file.exists():return json.loads(site_file.read_text())
    origin=UTCDateTime(event['utc']);p=dict(starttime=str(origin),endtime=str(origin+3700),
                                         net="IU,II,G,GE,IC",sta="*",loc="*",cha="LHZ")
    routes=[]; issues=[]
    for name,url,opts in [('fed',FED,dict(format='request',includeoverlaps='true')),('eida',EIDA,dict(format='post',service='dataselect'))]:
        output=folder/(name+'.routes')
        if not output.exists():
            try:
                r=client.request(url,{**p,**opts},kind='routes',expect_data=name=='fed')
                if is_empty(r,'routes'):continue
                atomic_bytes(output,r.content)
            except (requests.RequestException,RetryLater) as err:
                issues.append(str(err)[:180]);continue
        routes+=parse_routes(output.read_text(),name=='eida')
    provider_rows=defaultdict(set)
    for st,ds,row in routes:provider_rows[st,ds].add(row)
    sites={}
    for (st,ds),rows in sorted(provider_rows.items(),key=lambda kv:-len(kv[1])):
        for batch in partition(sorted(rows)):
            key=selection_key(st,batch)
            listing=folder/(key+".stations")
            try:
                if not listing.exists():
                    body="level=station\nformat=text\n"+"\n".join(" ".join(row) for row in batch)+"\n"
                    r=client.request(st,body=body.encode(),kind='stationtext',expect_data=True)
                    if is_empty(r,'stationtext'):continue
                    atomic_bytes(listing,r.content)
                for line in listing.read_text().splitlines():
                    if not line or line[0]=='#':continue
                    cols=line.split('|');net,sta=cols[:2];lat,lon=map(float,cols[2:4])
                    az,baz,metres=SPHERE.inv(event['lon'],event['lat'],lon,lat);dist=metres/111194.9266
                    if not 28<=dist<=80:continue
                    ident=(net,sta)
                    if ident not in sites:
                        sites[ident]=dict(net=net,sta=sta,lat=lat,lon=lon,dist=dist,az=az%360,baz=baz%360,providers=[])
                    if [st,ds] not in sites[ident]['providers']:sites[ident]['providers'].append([st,ds])
            except (requests.RequestException,ValueError,RetryLater) as exc:issues.append(str(exc)[:200])
    ordered=site_order(list(sites.values())) if sites else []
    if len(ordered)<8:raise RuntimeError(f"Only {len(ordered)} routed long-period sites. {issues[:2]}")
    save_json(site_file,ordered);return ordered


def one_site(site,stream,inv,origin,t,duration):
    wave=stream.select(network=site['net'],station=site['sta'])
    for loc in sorted({tr.stats.location for tr in wave}):
        channels=wave.select(location=loc).copy()
        # Some archives encode nominal 1 Hz as 0.999996 Hz. The maximum drift
        # over this hour is less than one sample. Preserve larger clock changes.
        for tr in channels:
            sr=tr.stats.sampling_rate
            if abs(sr-1.)<.00002:tr.stats.sampling_rate=1.
            tr.data=tr.data.astype(np.float64)
        rates={(tr.id,tr.stats.sampling_rate) for tr in channels}
        if len(rates)>len({tr.id for tr in channels}):continue
        channels.merge(method=0,fill_value=None)
        for suffix in [('Z','N','E'),('Z','1','2')]:
            selected=[channels.select(channel='LH'+c) for c in suffix]
            if not all(len(x)==1 for x in selected):continue
            data=[];orient=[]
            for seq in selected:
                tr=seq[0].copy()
                if np.ma.is_masked(tr.data):break
                try:
                    ori=inv.get_orientation(tr.id,tr.stats.starttime)
                    tr.remove_response(inv,output='DISP',pre_filt=(.001,.002,.03,.045),water_level=None)
                except (ValueError,LookupError,KeyError):break
                dt=tr.stats.delta;x=np.asarray(tr.data,float)
                if min(len(x)*dt, tr.stats.endtime-origin)< t[-1]-12:break
                x=filter_displacement(x,dt)
                data.append(np.interp(t,np.arange(len(x))*dt+float(tr.stats.starttime-origin),x,left=np.nan,right=np.nan))
                orient.extend([data[-1],ori['azimuth'],ori['dip']])
            if len(data)!=3:continue
            z,n,e=rotate2zne(*orient)
            r,transverse=rotate_ne_rt(n,e,site['baz'])
            obs=np.array([z,r,transverse],np.float32)
            dist=site['dist']*111.195
            fit=(t>=dist/5.-90)&(t<=min(t[-1]-30,dist/3.1+duration*.7+90))
            noise=(t>=-80)&(t<=120)
            if not np.isfinite(obs[:,fit]).all() or not np.isfinite(obs[:,noise]).all():continue
            signal=np.sqrt(np.mean(obs[:,fit]**2));quiet=np.sqrt(np.mean(obs[:,noise]**2))
            if signal<=1.e-12 or signal/max(quiet,1.e-15)<2.5:continue
            return obs,fit,float(signal/max(quiet,1.e-15))
    return None


def observed(event):
    folder=event_dir(data_root()/'longperiod',event)
    saved=folder/'observed.npz'
    if saved.exists():
        with np.load(saved) as f:return dict(f)
    if offline():raise MissingStage(f"Stage long-period observations for {event['id']} first")
    folder.mkdir(parents=True,exist_ok=True)
    client=Downloader();sites=station_sites(event,client,folder)
    origin=UTCDateTime(event['utc']);duration=dimensions(event['mag'])[1]
    t=np.arange(-120.,min(3660.,max(s['dist'] for s in sites)*111.195/3.1+duration*.7+150),DT)
    start=str(origin-240);end=str(origin+t[-1]+240)
    got={};problems=[]
    retries=max(len(s['providers']) for s in sites)
    for mirror in range(retries):
        providers=defaultdict(list)
        for s in sites:
            ident=s['net']+'.'+s['sta']
            if ident not in got and len(s['providers'])>mirror:providers[tuple(s['providers'][mirror])].append(s)
        for (station_url,data_url),group in providers.items():
            selections=[(s['net'],s['sta'],'*','LH?',start,end) for s in group]
            key=selection_key(station_url,selections);xml=folder/(key+'.xml')
            try:
                if not xml.exists():
                    body='level=response\nformat=xml\n'+'\n'.join(' '.join(r) for r in selections)+'\n'
                    r=client.request(station_url,body=body.encode(),kind='stationxml')
                    if is_empty(r,'stationxml'):continue
                    atomic_bytes(xml,r.content)
                inv=read_inventory(str(xml));rows=set()
                for net in inv:
                    for sta in net:
                        for ch in sta:
                            if ch.code in ('LHZ','LHN','LHE','LH1','LH2') and ch.is_active(time=origin):
                                rows.add((net.code,sta.code,ch.location_code or '--',ch.code,start,end))
                stream=None
                for batch in partition(sorted(rows)):
                    path=folder/(selection_key(data_url,batch)+'.mseed')
                    if not path.exists():
                        _,resp=next(client.bulk(data_url,batch,kind='waveform'))
                        if is_empty(resp,'waveform'):continue
                        atomic_bytes(path,resp.content)
                    part=read(str(path))
                    if stream is None:stream=part
                    else:stream+=part
                if stream is None:continue
                for s in group:
                    match=one_site(s,stream,inv,origin,t,duration)
                    if match:got[s['net']+'.'+s['sta']]=(s,*match)
            except (requests.RequestException,ValueError,LookupError,RetryLater) as exc:problems.append(str(exc)[:220])
    save_json(folder/'acquisition.json',dict(selected=len(sites),accepted=len(got),errors=problems))
    if len(got)<8:raise ValueError(f"Only {len(got)} global three-component long-period sites passed QC")
    vals=list(got.values())
    obj=dict(ids=np.array(list(got)),lat=np.array([v[0]['lat'] for v in vals]),lon=np.array([v[0]['lon'] for v in vals]),
             az=np.array([v[0]['az'] for v in vals]),baz=np.array([v[0]['baz'] for v in vals]),
             obs=np.array([v[1] for v in vals]),windows=np.array([v[2] for v in vals]),snr=np.array([v[3] for v in vals]),time=t)
    with BytesIO() as out:np.savez_compressed(out,**obj);atomic_bytes(saved,out.getvalue())
    return obj
