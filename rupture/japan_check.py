"""Contrast the 2021 Japanese array with F-net geometry and North American observed subsets."""
from datetime import date
import csv
from pathlib import Path
import re
from urllib.parse import urljoin

from lxml import html
import numpy as np
from scipy.optimize import linear_sum_assignment

from .acquire import atomic_bytes
from .backprojection import bp
from .catalog import event_dir, events
from .diagnostics import footprint,tracks
from .geometry import SPHERE,distance_deg,p_time
from .transport import Downloader,data_root


def fnet_sites(epoch):
    folder=data_root()/'fnet';client=Downloader()
    base='https://www.fnet.bosai.go.jp/st_info/'
    def page(path,url):
        if not path.is_file():atomic_bytes(path,client.request(url).content)
        return html.fromstring(path.read_bytes())
    index=page(folder/'stations.html',base+'?LANG=en')
    sites=[]
    for tr in index.xpath('//tr'):
        col=tr.xpath('./td');link=tr.xpath('./td//a[@href]')
        if len(col)!=10 or not link:continue
        name=col[1].text_content().strip()
        began=date.fromisoformat(col[8].text_content().strip().replace('/','-'))
        if began>epoch:continue
        if tr.get('class')=='st_info_bg4':
            doc=page(folder/(name+'.html'),urljoin(base,link[0].get('href')))
            match=re.search(r'End Date\s+(\d{4}/\d\d/\d\d)',' '.join(doc.text_content().split()))
            if not match:continue
            if date.fromisoformat(match[1].replace('/','-'))<epoch:continue
        sites.append((name,float(col[2].text_content().strip().rstrip('N')),float(col[3].text_content().strip().rstrip('E'))))
    return sites


def coordinates(data,event):
    lon,lat=data['lon'],data['lat']
    az,_,m=SPHERE.inv(np.full(len(lon),event['lon']),np.full(len(lon),event['lat']),lon,lat)
    d=m/111194.9266
    p=(p_time(event['depth_km'],d+.05)-p_time(event['depth_km'],d-.05))/.1/111.195
    a=np.radians(az);ref=np.angle(np.mean(np.exp(1j*a)))
    xy=np.c_[p*np.cos(a-ref),p*np.sin(a-ref)]
    return xy-xy.mean(axis=0)


def response_metrics(struct):
    i=int(np.argmin(abs(struct['arf_time'])))
    img=struct['arf'][i];img=img/np.nanmax(img);axis=struct['axis']
    fx=footprint(img,axis);east,north=np.meshgrid(axis,axis)
    # Use a fixed exclusion disk for both geometries so a lobe cannot change the mask.
    mask=np.hypot(east,north)>75
    return dict(width_east_km=fx['east_width_km'],width_north_km=fx['north_width_km'],
                strongest_lobe_beyond_75km=float(np.nanmax(img[mask])))


def run():
    es=events()
    ch=next(x for x in es if 'us6000f02w' in x['aliases'].split('|'))
    toh=next(x for x in es if x['reference']=='tohoku')
    root=data_root();res=root.parent/'results';out=res/'station-study';out.mkdir(exist_ok=True)
    with np.load(event_dir(root/'prepared',ch)/'JP/array.npz') as f:japan=dict(f)
    with np.load(event_dir(root/'prepared',toh)/'array.npz') as f:na=dict(f)
    with np.load(event_dir(res/'catalog',ch)/'JP/bp/image.npz') as f:jimage=dict(f)
    with np.load(event_dir(res/'development',toh)/'bp/image.npz') as f:full=dict(f)
    coords=list(zip(japan['lat'],japan['lon']));all_fnet=fnet_sites(date(2021,7,29))
    for name,lat,lon in all_fnet:
        if all(distance_deg(lat,lon,a,b)>=.009 for a,b in coords):coords.append((lat,lon))
    yy,xx=np.array(coords).T
    synth=dict(lat=yy,lon=xx,ids=np.arange(len(yy)),cc=np.ones(len(yy)),time=japan['time'],
               aligned=np.tile(np.exp(-.5*(japan['time']/.5)**2),(len(yy),1)).astype(np.float32))
    combined=bp(ch,synth,cpus=4)
    summary=[]
    for label,number,img in [('observed geometry',len(japan['ids']),jimage),('with F-net geometry',len(yy),combined)]:
        summary.append(dict(selection=label,sites=number,**response_metrics(img)))
    def write(name,rows):
        with (out/name).open('w',newline='') as target:
            writer=csv.DictWriter(target,fieldnames=rows[0],lineterminator='\n');writer.writeheader();writer.writerows(rows)
    write('chignik-fnet-geometry.csv',summary)
    target=coordinates(japan,ch);available=coordinates(na,toh)
    t,x,y,p=tracks(full);bright=p>=.15*max(p)
    rng=np.random.default_rng(20210729);draws=[]
    for trial in range(8):
        allowed=rng.choice(len(available),size=round(len(available)*(.85 if trial else 1.)),replace=False)
        cost=np.linalg.norm(target[:,None,:]-available[None,allowed,:],axis=2)
        rows,cols=linear_sum_assignment(cost)
        ids=allowed[cols];d={k:(v[ids] if k!='time' and v.ndim else v) for k,v in na.items()}
        im=bp(toh,d,cpus=4);tt,ex,ny,pp=tracks(im)
        _,a,b=np.intersect1d(t,tt,return_indices=True);valid=bright[a]
        shift=np.hypot(x[a]-ex[b],y[a]-ny[b])[valid]
        draws.append(dict(subset=trial+1,sites=len(ids),slowness_match_rms_s_km=float(np.sqrt(np.mean(cost[rows,cols]**2))),
                          median_shift_km=float(np.median(shift)),p90_shift_km=float(np.percentile(shift,90)),
                          peak_time_change_s=float(tt[np.argmax(pp)]-t[np.argmax(p)])))
    write('tohoku-japan-matched.csv',draws);print(summary,draws[0],flush=True)


if __name__=='__main__':run()
