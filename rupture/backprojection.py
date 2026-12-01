"""Direct-P linear and Nth-root imaging with a matched point-source array response."""
import numpy as np
from numba import njit, prange, set_num_threads
from scipy.signal import butter, sosfiltfilt

from .geometry import distance_deg, source_grid, travel_shifts, dimensions
from .quality import RATE, BP_BAND


def select_sites(data, count=None):
    """Coverage-first nested subsets after QC. Start with a high-quality station."""
    n=len(data["ids"])
    if count is None or count>=n:return np.arange(n)
    if count<1:raise ValueError("Station count must be positive")
    dist=distance_deg(data["lat"][:,None],data["lon"][:,None],data["lat"],data["lon"])
    picked=[int(np.argmax(data["cc"]))]
    nearest=dist[picked[0]].copy()
    for _ in range(1,count):
        nearest[picked]=-1
        nxt=int(np.argmax(nearest))
        picked.append(nxt)
        nearest=np.minimum(nearest,dist[nxt])
    return np.array(picked)


def density_weights(lat, lon):
    d=distance_deg(lat[:,None],lon[:,None],lat,lon)
    # Use the typical third-neighbour distance to adapt to regional station density.
    radius=max(.1,float(np.median(np.sort(d,axis=1)[:,min(3,len(lat)-1)])))
    density=np.exp(-.5*(d/radius)**2).sum(axis=1)
    w=1/density
    return w/w.sum()


@njit(parallel=True,cache=True)
def scan(data, rooted, shifts, weight, first, last, half, centers, root):
    """Shift each trace and accumulate two beams. Average power in fixed source-time windows."""
    ngrid,nsta=shifts.shape
    linear=np.empty((len(centers),ngrid),np.float32)
    nonlinear=np.empty_like(linear)
    for g in prange(ngrid):
        nt=last-first+1
        s1=np.zeros(nt)
        sr=np.zeros(nt)
        total=np.zeros(nt)
        for j in range(nsta):
            shift=shifts[g,j]
            if not np.isfinite(shift):continue
            base=int(np.floor(shift))
            frac=shift-base
            start=max(0,-(first+base))
            end=min(nt,data.shape[1]-1-(first+base))
            for t in range(start,end):
                k=first+t+base
                u=data[j,k]; v=data[j,k+1]
                if np.isfinite(u) and np.isfinite(v):
                    s1[t]+=weight[j]*((1-frac)*u+frac*v)
                    sr[t]+=weight[j]*((1-frac)*rooted[j,k]+frac*rooted[j,k+1])
                    total[t]+=weight[j]
        for it in range(len(centers)):
            a=centers[it]-first-half
            b=centers[it]-first+half+1
            p1=0.; pr=0.; valid=0
            for t in range(a,b):
                if total[t]>=.8:
                    p1+=(s1[t]/total[t])**2
                    pr+=abs(sr[t]/total[t])**(2*root)
                    valid+=1
            if valid < .8*(b-a):
                linear[it,g]=np.nan;nonlinear[it,g]=np.nan
            else:
                linear[it,g]=p1/valid; nonlinear[it,g]=pr/valid
    return linear,nonlinear


def bp(event,data,*,cpus=1,stations=None,root=2.,spacing=None,density=True):
    if not np.isfinite(root) or root<1:raise ValueError("stack root must be at least 1")
    set_num_threads(cpus)
    ix=select_sites(data,stations)
    lat,lon=data["lat"][ix],data["lon"][ix]
    w=density_weights(lat,lon) if density else np.full(len(ix),1/len(ix))
    axis,gla,glo=source_grid(event,spacing)
    shifts=np.ascontiguousarray(travel_shifts(event,gla,glo,lat,lon)*RATE)
    x=np.ascontiguousarray(data["aligned"][ix],dtype=np.float32)
    t=data["time"]
    usable=np.where(np.sum(np.isfinite(x)*w[:,None],axis=0)>=.85)[0]
    duration=min(dimensions(event['mag'])[1], t[usable[-1]]-3)
    seconds=np.arange(0.,duration,2.)
    centers=np.rint((seconds-t[0])*RATE).astype(np.int64)
    half=int(2.5*RATE)
    def measure(traces,centers):
        rooted=(np.sign(traces)*np.abs(traces)**(1/root)).astype(np.float32)
        lin,nth=scan(traces,rooted,shifts,w,centers[0]-half,centers[-1]+half,half,centers,root)
        return (lin.reshape((-1,len(axis),len(axis))), nth.reshape((-1,len(axis),len(axis))))
    linear,images=measure(x,centers)
    # A point source at the origin propagates to each receiver using nominal travel
    # times. Removing the same nominal time puts all aligned pulses at t=0.
    width=np.clip(.35*10**(.22*(event['mag']-7)),.35,1.5)
    pulse=np.maximum(0,1-np.abs(t)/width)
    pulse=sosfiltfilt(butter(3,BP_BAND,fs=RATE,btype='bandpass',output='sos'),pulse)
    pulse/=np.max(abs(pulse))
    synthetic=np.ascontiguousarray(np.where(np.isfinite(x),pulse,np.nan),dtype=np.float32)
    arf_t=np.arange(-16.,18.,2.)
    arf_lin,arf=measure(synthetic,np.rint((arf_t-t[0])*RATE).astype(np.int64))
    return dict(axis=axis,lat=gla,lon=glo,time=seconds,images=images,linear=linear,arf=arf,
                arf_linear=arf_lin,arf_time=arf_t,weights=w,stations=ix)
