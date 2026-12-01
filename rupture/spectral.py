"""Moving-window MUSIC and sparse inversion using a common frequency-domain dictionary."""
import numpy as np
from scipy.signal.windows import dpss
from threadpoolctl import threadpool_limits

from .backprojection import density_weights, select_sites
from .geometry import dimensions, source_grid, travel_shifts
from .quality import RATE


def group_lasso(atoms, observation, penalty=.22, iterations=60):
    """Complex group LASSO on an active set, with a full-grid residual-gradient check.

    At each frequency each source has one complex coefficient per taper. The
    shrinkage norm combines frequencies and tapers, so support is shared.
    """
    adj=atoms.conj().transpose(0,2,1)
    grad=adj @ observation
    score=np.sqrt(np.sum(abs(grad)**2,axis=(0,2)))
    lam=penalty*float(score.max())
    active=np.argsort(score)[-min(32,len(score)):]
    all_coef=np.zeros_like(score)
    violation=np.inf
    for change in range(3):
        a=np.ascontiguousarray(atoms[:,:,active])
        ah=a.conj().transpose(0,2,1)
        # An exact spectral norm on the small active set bounds the gradient step.
        step=1/max(float(np.max(np.linalg.svd(a,compute_uv=False)[:,0]**2)),1e-12)
        x=np.zeros((a.shape[0],a.shape[2],observation.shape[2]),np.complex64)
        y=x.copy();moment=1.
        for _ in range(iterations):
            z=y-step*(ah@(a@y-observation))
            n=np.sqrt(np.sum(abs(z)**2,axis=(0,2)))
            nxt=z*np.maximum(0.,1-step*lam/np.maximum(n,1e-15))[None,:,None]
            nxt_m=(1+np.sqrt(1+4*moment**2))/2
            y=nxt+((moment-1)/nxt_m)*(nxt-x)
            diff=np.linalg.norm(nxt-x);x=nxt;moment=nxt_m
            if diff<=.0005*max(np.linalg.norm(x),1e-12):break
        residual=observation-a@x
        gradient=np.sqrt(np.sum(abs(adj@residual)**2,axis=(0,2)))
        gradient[active]=0
        violation=float(gradient.max()/max(lam,1e-15))
        if violation<=1.05 or change==2:break
        extra=np.where(gradient>lam*1.05)[0]
        active=np.union1d(active,extra[np.argsort(gradient[extra])[-24:]])
    all_coef[active]=np.sum(abs(x)**2,axis=(0,2))
    return all_coef,violation


def slices(method, traces, t, frames, shifts, weights, *, rank=1, penalty=.22):
    length=120
    half=length//2
    tapers=dpss(length,2.5,Kmax=4)
    bins=np.array([7,11,15])  # 0.583, 0.917 and 1.25 Hz for a 12 s window.
    frequencies=bins*RATE/length
    center=weights@shifts.T
    # A wave from a positive differential delay has negative spectral phase.
    atoms=np.exp(-2j*np.pi*frequencies[:,None,None]*(shifts-center[:,None]).T[None,:,:])
    atoms=atoms.astype(np.complex64)
    ngrid=shifts.shape[0]
    raw=np.full((len(frames),ngrid),np.nan,np.float32)
    diagnostics=[]
    for it,sec in enumerate(frames):
        j=int(round((sec-t[0])*RATE))
        if j<half or j+half>traces.shape[1]:continue
        window=traces[:,j-half:j+half]
        valid=np.all(np.isfinite(window),axis=1)
        if weights[valid].sum()<.80:continue
        w=weights[valid];w=np.sqrt(w/w.sum())
        wave=window[valid]-np.mean(window[valid],axis=1,keepdims=True)
        z=np.fft.rfft(wave[:,None,:]*tapers[None,:,:],axis=-1)[:,:,bins].transpose(2,0,1)
        z=(z*w[None,:,None]).astype(np.complex64)
        a=np.ascontiguousarray(atoms[:,valid,:]*w[None,:,None],dtype=np.complex64)
        if method=="music":
            u,singular,_=np.linalg.svd(z,full_matrices=False)
            r=min(rank,u.shape[2]-1)
            projection=u[:,:,:r].conj().transpose(0,2,1)@a
            residual=np.maximum(1-np.sum(abs(projection)**2,axis=1),1e-6)
            raw[it]=np.mean(1/residual-1,axis=0)
            diagnostics.append(float(np.median(singular[:,r-1]/np.maximum(singular[:,r],1e-12))))
        else:
            image,violation=group_lasso(a,z,penalty)
            raw[it]=image;diagnostics.append(violation)
    # A fixed hypocentral time window sees a trial source at t + mean moveout.
    # Remap to the common source-time axis after the frequency-domain inversion.
    corrected=np.full_like(raw,np.nan)
    for g in range(ngrid):
        corrected[:,g]=np.interp(frames+center[g],frames,raw[:,g],left=np.nan,right=np.nan)
    return corrected, np.asarray(diagnostics)


def spectral_image(method,event,data,*,cpus=1,stations=None,spacing=None,rank=1,penalty=.22):
    if method not in ("music","cs"):raise ValueError("Choose music or cs")
    ix=select_sites(data,stations)
    axis,lat,lon=source_grid(event,spacing);t=data["time"]
    station_lat,station_lon=data["lat"][ix],data["lon"][ix]
    weight=density_weights(station_lat,station_lon)
    shifts=travel_shifts(event,lat,lon,station_lat,station_lon)
    # Use one common station dictionary per image. Exclude trial positions where any
    # receiver would require a phase outside the direct-P travel-time table.
    supported=np.all(np.isfinite(shifts),axis=1)
    if not np.any(supported):raise ValueError("No trial positions share direct P across this array")
    shifts=shifts[supported]
    traces=data["aligned"][ix];support=np.sum(weight[:,None]*np.isfinite(traces),axis=0)>=.85
    end=min(dimensions(event["mag"])[1],t[np.where(support)[0][-1]]-6)
    # Buffer both ends for conversion between hypocentral and trial source time.
    frames=np.arange(max(-48.,t[0]+6),min(t[-1]-6,end+48),4.)
    science=(frames>=0)&(frames<=end)
    with threadpool_limits(limits=cpus):
        im,diag=slices(method,traces,t,frames,shifts,weight,rank=rank,penalty=penalty)
        # Use recorded pre-P noise and a narrow band-limited packet at the origin.
        pulse=np.cos(2*np.pi*.9*t)*np.exp(-.5*(t/.8)**2)
        ambient=np.nan_to_num(traces[:,(t>=-40)&(t< -20)])
        ambient=ambient/np.maximum(np.std(ambient,axis=1)[:,None],1e-10)
        indices=np.arange(len(t))%ambient.shape[1]
        synthetic=(pulse[None,:]+.03*ambient[:,indices]).astype(np.float32)
        arf_frames=np.arange(-36.,40.,4.)
        arf,_=slices(method,synthetic,t,arf_frames,shifts,weight,rank=rank,penalty=penalty)
    selected=im[science]
    keep=abs(arf_frames)<=16
    def expand(frames):
        grid=np.full((len(frames),len(supported)),np.nan,dtype=np.float32)
        grid[:,supported]=frames
        return grid.reshape((-1,len(axis),len(axis)))
    return dict(axis=axis,lat=lat,lon=lon,time=frames[science],images=expand(selected),
                arf=expand(arf[keep]),valid_grid_fraction=float(np.mean(supported)),arf_time=arf_frames[keep],weights=weight,stations=ix,
                window_diagnostic=diag,rank=rank,penalty=penalty)
