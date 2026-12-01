"""Compare Palu source positions against the published software's example dot catalog."""
from pathlib import Path
import numpy as np
from .diagnostics import tracks
from .geometry import SPHERE


def palu(event,result,path):
    observed=np.loadtxt(path,ndmin=2)
    rt,lat,lon,strength=observed.T
    bearing,_,metres=SPHERE.inv(np.full(lat.shape,event["lon"]),np.full(lat.shape,event["lat"]),lon,lat)
    rx=metres/1000*np.sin(np.radians(bearing));ry=metres/1000*np.cos(np.radians(bearing))
    t,x,y,p=tracks(result)
    # Compare simultaneous bright estimates within one output window.
    # Peak normalization and band can differ, so use position rather than power error.
    keep=(p>=.15*np.max(p))&(t>=rt.min())&(t<=rt.max())
    idx=np.argmin(abs(t[keep,None]-rt[None,:]),axis=1)
    d=np.hypot(x[keep]-rx[idx],y[keep]-ry[idx])
    return dict(matched_frames=len(d),median_separation_km=float(np.median(d)),p90_separation_km=float(np.percentile(d,90)),
                reference_time_span_s=[float(rt.min()),float(rt.max())],source="MUSICBP code/HFdots")
