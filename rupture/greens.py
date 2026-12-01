"""Use the ten Instaseis elementary responses for a tensor in up/south/east coordinates."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import numpy as np
from obspy import read
from scipy.signal import butter,sosfiltfilt
from .acquire import atomic_bytes
from .transport import Downloader,MissingStage,data_root,offline

MODEL="ak135f_5s"
DT=2.
BAND=(1/250,1/80)
BASIS_NM=1.e20
CHANNELS=("ZSS","ZDS","ZDD","ZEP","RSS","RDS","RDD","REP","TSS","TDS")


def geocentric_latitude(geodetic):
    """Earth coordinates for the spherical Instaseis database, using WGS84 flattening."""
    rad=np.radians(geodetic)
    return np.degrees(np.arctan2((1-1/298.257223563)**2*np.sin(rad),np.cos(rad)))


def tensor_weights(azimuth,mt):
    """Weights follow Instaseis get_greens_function's north-pole source and southward ray."""
    rr,tt,pp,rt,rp,tp=mt
    a=np.radians(azimuth)
    s,e=-np.cos(a),np.sin(a)
    along=s*s*tt+2*s*e*tp+e*e*pp
    across=e*e*tt-2*s*e*tp+s*s*pp
    mixed=-s*e*tt+(s*s-e*e)*tp+e*s*pp
    return np.array([.5*(along-across),s*rt+e*rp,(2*rr-tt-pp)/6,(rr+tt+pp)/3,
                     -mixed,e*rt-s*rp])


def synthesize(green,azimuth,mt):
    """Output Z, R (outward at receiver) and T, in the units of the elementary responses."""
    w=tensor_weights(azimuth,mt)
    return np.stack((w[:4]@green[:4],w[:4]@green[4:8],w[4:]@green[8:]))


def filter_displacement(x,dt):
    return sosfiltfilt(butter(3,BAND,btype='bandpass',fs=1/dt,output='sos'),x,axis=-1)


@lru_cache(maxsize=128)
def library(distance,depth):
    """One distance/depth cell serves all events; download once, filter and resample locally."""
    path=data_root()/"greens"/MODEL/f"{depth:03d}km"/f"{distance:03d}deg.npz"
    if not path.exists():
        if offline():raise MissingStage(f"Stage {MODEL} at {distance} degrees and {depth} km first")
        params=dict(model=MODEL,format="miniseed",units="displacement",greensfunction=1,
                    sourcedistanceindegrees=distance,sourcedepthinmeters=depth*1000)
        response=Downloader().request("https://service.earthscope.org/irisws/syngine/1/query",params)
        if response.status_code!=200 or not response.content:raise ValueError("No elementary Green's functions for requested distance/depth")
        st=read(BytesIO(response.content),format='MSEED')
        grid=pack(st)
        with BytesIO() as out:
            np.savez_compressed(out,grid=grid);atomic_bytes(path,out.getvalue())
    with np.load(path) as f:return f["grid"]


def pack(stream):
    traces={tr.stats.channel:tr for tr in stream}
    tr=traces["ZSS"];dt=tr.stats.delta
    if any(traces[ch].stats.starttime!=tr.stats.starttime or traces[ch].stats.delta!=dt or len(traces[ch])!=len(tr)
           for ch in CHANNELS):raise ValueError("Green's functions do not share a time axis")
    # Syngine's default origin is 1900-01-01, the returned start is its source-time zero.
    t=np.arange(len(tr))*dt
    targets=np.arange(0,t[-1],DT)
    x=np.array([traces[k].data.astype(float)*BASIS_NM for k in CHANNELS])
    x=filter_displacement(x,dt)
    return np.array([np.interp(targets,t,row) for row in x],dtype=np.float32)


def calibration(directory):
    elementary=read(str(Path(directory)/"green.mseed"))
    reference=read(str(Path(directory)/"direct.mseed"))
    d={tr.stats.channel:tr.data.astype(float) for tr in elementary}
    gf=np.array([d[k] for k in CHANNELS]);mt=BASIS_NM*np.array([1,0,-1,.5,.3,.1])
    synthetic=synthesize(gf,90.,mt)
    metrics={}
    for n,comp in enumerate("ZRT"):
        tr=reference.select(component=comp)[0]
        if tr.stats.starttime!=elementary[0].stats.starttime:raise ValueError("Calibration time origins differ")
        obs=tr.data.astype(float);model=synthetic[n]
        metrics[comp]=dict(correlation=float(np.corrcoef(obs,model)[0,1]),
                           relative_rms=float(np.linalg.norm(obs-model)/np.linalg.norm(obs)))
    return metrics
