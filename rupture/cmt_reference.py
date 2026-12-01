"""Compare fixed published centroid geometries on independent surface-wave or W-phase windows."""
import argparse
import csv
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from .catalog import events
from .geometry import SPHERE, distance_deg, p_time
from .longperiod import observed
from .multicmt import basis_functions, STEP
from .greens import DT
from .transport import data_root

# Latitude, longitude, centroid time (s) and Gaussian sigma (s).
# Match the variance of each published triangle with sigma = half-duration/sqrt(6).
INDIAN=[(2.22,92.74,36.,43./np.sqrt(6)),(1.44,91.04,106.,70./np.sqrt(6))]
# Tsai et al. Table 1, five-source model. Interpret Fig. 2 triangle durations as full widths.
SUMATRA=[(3.27,94.60,93.,.318),(5.39,93.16,162.6,.387),(8.39,91.91,281.2,.275),
         (11.19,91.30,378.5,.105),(13.29,92.14,490.4,.081)]
SUMATRA=[(lat,lon,time,(2.2e-8*(m*1.e30)**(1/3))/(2*np.sqrt(6))) for lat,lon,time,m in SUMATRA]


def fixed_fit(event,obs,positions,depth,mode):
    stride=int(STEP/DT)
    measured=obs['obs'][:,:,::stride];time=obs['time'][::stride]
    if mode=='surface':
        windows=obs['windows'][:,::stride]
    else:
        deg=distance_deg(event['lat'],event['lon'],obs['lat'],obs['lon'])
        arr=p_time(event['depth_km'],deg)
        # Conventional W-phase interval from P to P + 15 seconds per degree.
        windows=(time[None,:]>=arr[:,None])&(time[None,:]<=(arr+15*deg)[:,None])
    coords,components,indices=np.where(np.broadcast_to(windows[:,None,:],measured.shape))
    scale=np.array([np.linalg.norm(measured[i][:,windows[i]]) for i in range(len(windows))])
    if not np.all(np.isfinite(scale)&(scale>0)):raise ValueError("Incomplete candidate waveform windows")
    test=np.zeros(len(scale),bool);order=np.argsort(obs['az']);test[order[1::4]]=True
    select=np.zeros_like(test);select[order[3::4]]=True
    train=~(test|select)
    y=measured[coords,components,indices]/scale[coords];train_rows=train[coords]
    designs=[];scores=[]
    for lat,lon,sec,sigma in positions:
        az,_,m=SPHERE.inv(event['lon'],event['lat'],lon,lat)
        b=basis_functions(event,obs,m/1000*np.sin(np.radians(az)),m/1000*np.cos(np.radians(az)),depth,sigma)
        # Linear interpolation of fractional source times preserves each published centroid time.
        idx=indices-sec/STEP;floor=np.floor(idx).astype(int);frac=(idx-floor)[:,None]
        lower=b[coords,components,np.clip(floor,0,len(time)-1)];upper=b[coords,components,np.clip(floor+1,0,len(time)-1)]
        a=(lower*(1-frac)+upper*frac)/scale[coords,None];a[idx<0]=0.
        dev=np.column_stack([a[:,0]-a[:,2],a[:,1]-a[:,2],a[:,3:]])
        designs.append(dev);G=np.column_stack(designs)
        x,_,rank,_=np.linalg.lstsq(G[train_rows],y[train_rows],rcond=.01)
        prediction=G@x
        def vr(index):
            use=index[coords];return 1-np.sum((y[use]-prediction[use])**2)/np.sum(y[use]**2)
        scores.append(dict(reference=event['reference'],window=mode,periods_s='80-250',depth_km=depth,
            sites=len(scale),fixed_centroids=len(designs),rank=rank,parameters=G.shape[1],
            train_vr=round(float(vr(train)),5),selection_vr=round(float(vr(select)),5),independent_vr=round(float(vr(test)),5)))
    return scores


def run(names):
    all_scores=[]
    for name in names:
        event=next(x for x in events() if x['reference']==name);obs=observed(event)
        positions=INDIAN if name=='indian-ocean' else SUMATRA
        depths=(20,30) if name=='indian-ocean' else (25,)
        for depth in depths:
            for window in ('surface','w-phase'):
                with threadpool_limits(limits=1):rows=fixed_fit(event,obs,positions,depth,window)
                all_scores.extend(rows)
                print(name,depth,window,[r['independent_vr'] for r in rows],flush=True)
    out=data_root().parent/'results'/'station-study'/'cmt-fixed-reference.csv';out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=all_scores[0],lineterminator='\n');w.writeheader();w.writerows(all_scores)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('references',nargs='+',choices=['sumatra-2004','indian-ocean'])
    run(p.parse_args().references)
