"""Moving-window MUSIC and sparse inversion using a common frequency-domain dictionary."""
import numpy as np
from scipy.signal.windows import dpss
from threadpoolctl import threadpool_limits

from .backprojection import density_weights, select_sites
from .geometry import dimensions, source_grid, travel_shifts
from .quality import RATE


def group_lasso(atoms, observation, penalty=.22, iterations=160):
    """Complex group LASSO with warm active sets and a primal–dual convergence check."""
    if not 0 < penalty < 1:raise ValueError("Sparse penalty must be between 0 and 1")
    adj=atoms.conj().transpose(0,2,1)
    correlations=adj@observation
    def group_norm(values):
        return np.sqrt(np.sum(abs(values)**2,axis=(0,2)))
    score=group_norm(correlations)
    lam=penalty*float(score.max())
    active=np.sort(np.argsort(score)[-min(24,len(score)):])
    x=np.zeros((atoms.shape[0],len(active),observation.shape[2]),np.complex64)
    violation=0.;gap=0.
    if lam>1.e-15:
        for _ in range(10):
            a=np.ascontiguousarray(atoms[:,:,active])
            ah=a.conj().transpose(0,2,1)
            gram=ah@a
            step=1/max(float(np.linalg.eigvalsh(gram)[:,-1].max()),1.e-12)
            target=correlations[:,active]
            z=x.copy();moment=1.
            for k in range(iterations):
                candidate=z-step*(gram@z-target)
                n=group_norm(candidate)
                nxt=candidate*np.maximum(0.,1-step*lam/np.maximum(n,1.e-15))[None,:,None]
                next_moment=(1+np.sqrt(1+4*moment**2))/2
                z=nxt+((moment-1)/next_moment)*(nxt-x)
                change=np.linalg.norm(nxt-x);x=nxt;moment=next_moment
                if k>20 and change<=.00015*max(np.linalg.norm(x),1.e-12):break
            residual=observation-a@x
            gradient=group_norm(adj@residual)
            # Scale the residual to a dual-feasible point on the full grid.
            dual=residual*min(1.,lam/max(gradient.max(),1.e-15))
            primal=.5*np.vdot(residual,residual).real+lam*group_norm(x).sum()
            dual_value=np.vdot(dual,observation).real-.5*np.vdot(dual,dual).real
            gap=float(max(0.,primal-dual_value)/max(primal,1.e-15))
            gradient[active]=0.
            violation=float(gradient.max()/lam)
            if violation<=1.025 and gap<=.025:break
            new=np.flatnonzero(gradient>lam*1.015)
            if not len(new):continue
            new=new[np.argsort(gradient[new])[-20:]]
            # A pruned atom can re-enter on the next full-grid gradient check.
            keep=group_norm(x)>1.e-7*max(group_norm(x).max(),1.e-15)
            enlarged=np.union1d(active[keep],new)
            warm=np.zeros((x.shape[0],len(enlarged),x.shape[2]),dtype=x.dtype)
            warm[:,np.searchsorted(enlarged,active[keep])]=x[:,keep]
            active,x=enlarged,warm
        else:
            # The last iteration can admit inactive atoms. Their warm coefficients
            # are zero, so the model and the last objective are unchanged.
            pass
    image=np.zeros(atoms.shape[2],np.float32)
    image[active]=np.sum(abs(x)**2,axis=(0,2))
    return image,violation,gap,active,x


def slices(method,traces,t,frames,shifts,weights,*,rank=1,penalty=.22,holdout=None):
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
    diagnostics=[];gaps=[];checks=[]
    control_frames=set(np.linspace(0,len(frames)-1,min(12,len(frames))).round().astype(int))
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
            image,violation,gap,_,_=group_lasso(a,z,penalty)
            raw[it]=image;diagnostics.append(violation);gaps.append(gap)
            if holdout is not None and it in control_frames:
                test=holdout[valid];train=~test
                if test.sum()>=2 and train.sum()>=5:
                    _,_,dual_gap,active,coef=group_lasso(a[:,train,:],z[:,train,:],penalty)
                    predicted=a[:,test,:][:,:,active]@coef
                    error=np.linalg.norm(z[:,test,:]-predicted)**2
                    energy=np.linalg.norm(z[:,test,:])**2
                    checks.append((sec,float(1-error/max(energy,1.e-20)),dual_gap,float(energy)))
    # A fixed hypocentral time window sees a trial source at t + mean moveout.
    # Remap to the common source-time axis after the frequency-domain inversion.
    corrected=np.full_like(raw,np.nan)
    for g in range(ngrid):
        corrected[:,g]=np.interp(frames+center[g],frames,raw[:,g],left=np.nan,right=np.nan)
    return corrected,np.asarray(diagnostics),np.asarray(gaps),np.asarray(checks).reshape(-1,4)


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
        center_lon=(station_lon-event["lon"]+180)%360-180
        order=np.lexsort((station_lat,center_lon));holdout=np.zeros(len(ix),bool)
        holdout[order[1::5]]=True
        im,diag,gaps,checks=slices(method,traces,t,frames,shifts,weight,rank=rank,penalty=penalty,
                                  holdout=holdout if method=="cs" else None)
        # Use recorded pre-P noise and a narrow band-limited packet at the origin.
        pulse=np.cos(2*np.pi*.9*t)*np.exp(-.5*(t/.8)**2)
        ambient=np.nan_to_num(traces[:,(t>=-40)&(t< -20)])
        ambient=ambient/np.maximum(np.std(ambient,axis=1)[:,None],1e-10)
        indices=np.arange(len(t))%ambient.shape[1]
        synthetic=(pulse[None,:]+.03*ambient[:,indices]).astype(np.float32)
        arf_frames=np.arange(-36.,40.,4.)
        arf,_,_,_=slices(method,synthetic,t,arf_frames,shifts,weight,rank=rank,penalty=penalty)
    selected=im[science]
    keep=abs(arf_frames)<=16
    def expand(frames):
        grid=np.full((len(frames),len(supported)),np.nan,dtype=np.float32)
        grid[:,supported]=frames
        return grid.reshape((-1,len(axis),len(axis)))
    return dict(axis=axis,lat=lat,lon=lon,time=frames[science],images=expand(selected),
                arf=expand(arf[keep]),valid_grid_fraction=float(np.mean(supported)),arf_time=arf_frames[keep],weights=weight,stations=ix,
                window_diagnostic=diag,relative_duality_gaps=gaps,heldout_checks=checks,
                heldout_station_indices=ix[holdout] if method=="cs" else np.array([],int),rank=rank,penalty=penalty)
