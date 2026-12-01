"""Long-period multiple centroid moment tensors with held-out waveform prediction."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter1d
from threadpoolctl import threadpool_limits

from .geometry import SPHERE,dimensions
from .greens import BASIS_NM,DT,geocentric_latitude,library,synthesize

DEPTHS=np.array([5,10,20,35,60,100,150,250,400,550,700])
TENSORS=np.eye(6)   # Mrr, Mtt, Mpp, Mrt, Mrp, Mtp; each coefficient is in units of 1e20 N m.
STEP=8.             # seconds on the inversion grid; shortest waveform period is 80 s.


def source_point(event,east,north):
    az=np.degrees(np.arctan2(east,north));length=np.hypot(east,north)*1000
    lon,lat,_=SPHERE.fwd(event["lon"],event["lat"],az,length)
    return lat,lon


def basis_functions(event,obs,east,north,depth,width):
    lat,lon=source_point(event,east,north)
    az,baz,metres=SPHERE.inv(np.full(len(obs['lat']),lon),np.full(len(obs['lat']),geocentric_latitude(lat)),
                             obs['lon'],geocentric_latitude(obs['lat']))
    dist=metres/111194.9266
    t=obs['time'][::int(STEP/DT)]
    output=np.zeros((len(az),3,len(t),6),np.float32)
    for i,degree in enumerate(dist):
        lower=int(np.floor(degree));frac=degree-lower
        # Flatten the long-period surface-wave moveout during distance interpolation.
        # Keep event origin as the common time zero. The interpolation approximation
        # is testable by comparing an intermediate distance to a direct synthetic.
        g=np.zeros((10,len(t)),float)
        for d,weight in [(lower,1-frac),(lower+1,frac)]:
            if weight<=1.e-8:continue
            block=library(d,int(depth))
            shifted=t-(degree-d)*111.195/3.8
            clock=np.arange(block.shape[1])*DT
            for k in range(10):
                g[k]+=weight*np.interp(shifted,clock,block[k],left=0.,right=0.)
        if width>0:g=gaussian_filter1d(g,width/STEP,axis=1,mode="constant")
        # Rotate the trial ray's R/T into the observed hypocentral ray frame.
        rotation=np.radians(obs['baz'][i]-baz[i])
        c,s=np.cos(rotation),np.sin(rotation)
        for k,mt in enumerate(TENSORS):
            z,r,trans=synthesize(g,az[i],mt)
            output[i,:,:,k]=np.stack((z,c*r+s*trans,-s*r+c*trans))
    return output


def scalar_moment(m):
    return float(np.sqrt(.5*(np.sum(m[:3]**2)+2*np.sum(m[3:]**2)))*BASIS_NM)


def inversion(event,obs,cpus=1,max_sources=3,depth=None,full_tensor=False):
    if not 1<=max_sources<=5:raise ValueError("Set maximum centroid count from 1 to 5")
    depth=int(depth or DEPTHS[np.argmin(abs(DEPTHS-event["depth_km"]))])
    half,duration=dimensions(event['mag'])
    width=max(7.,min(32.,duration*.07))
    stride=int(STEP/DT)
    time=obs["time"][::stride]
    measured=obs['obs'][:,:,::stride].astype(float)
    win=obs["windows"][:,::stride].copy()
    # Equalize site contributions without destroying absolute intercomponent scale.
    shape=measured.shape
    scale=np.array([np.sqrt(np.sum(measured[i][:,win[i]]**2)) for i in range(len(measured))])
    if np.any(~np.isfinite(scale)|(scale==0)):raise ValueError("Nonfinite observed long-period displacement")
    order=np.argsort(obs["az"])
    withheld=np.zeros(len(measured),bool)
    withheld[order[1::4]]=True
    selection=np.zeros(len(measured),bool)
    if len(measured)>=12:
        selection[order[3::4]]=True
    tensor_map=np.eye(6) if full_tensor else np.array([
        [1,0,0,0,0],[0,1,0,0,0],[-1,-1,0,0,0],[0,0,1,0,0],[0,0,0,1,0],[0,0,0,0,1]])
    parameter_count=tensor_map.shape[1]
    if withheld.sum()<2 or (~withheld).sum()<5:raise ValueError("Insufficient independent sites for held-out CMT fit")
    station,component,idx=np.where(np.broadcast_to(win[:,None,:],shape))
    train=~(withheld|selection)[station];test=withheld[station];validation=selection[station]
    y=measured[station,component,idx]/scale[station]
    def design(basis,sec):
        offset=int(round(sec/STEP))
        source_idx=idx-offset
        a=basis[station,component,np.maximum(0,source_idx),:].astype(float)
        a[source_idx<0]=0
        return a/scale[station,None]
    cached=lru_cache(maxsize=28)(lambda e,n: basis_functions(event,obs,e,n,depth,width))
    def variance_reduction(y,prediction):
        return float(1-np.sum((y-prediction)**2)/np.sum(y**2))
    def fit(a):
        x,_,rank,s=np.linalg.lstsq(a[train],y[train],rcond=.01)
        prediction=a@x
        tr=variance_reduction(y[train],prediction[train])
        vr=variance_reduction(y[validation],prediction[validation]) if selection.any() else None
        return tr,vr,x,rank,float(s[0]/max(s[-1],1e-20))
    accepted=[];chosen=None;history=[];profile=[]
    space=max(30.,min(230.,half*.30))
    step_t=max(STEP,STEP*round(duration/12/STEP))
    times=np.arange(0,duration*.9+1,step_t)
    def search(centers,trialtimes,prior):
        best=None
        for e,n in sorted(set(centers)):
            if abs(e)>half or abs(n)>half:continue
            b=cached(float(e),float(n))@tensor_map
            for sec in trialtimes:
                if sec<0 or sec>duration:continue
                if any(np.hypot(e-a,n-bb)<space*.4 and abs(sec-c)<max(width,STEP) for a,bb,c in accepted):
                    continue
                a=design(b,sec);combined=np.column_stack([prior,a]) if prior is not None else a
                train_vr,held_vr,x,rank,cond=fit(combined)
                if prior is None:profile.append((e,n,sec,train_vr))
                if best is None or train_vr>best[0]:
                    best=(train_vr,held_vr,(float(e),float(n),float(sec)),x,rank,cond,combined)
        return best
    with threadpool_limits(limits=cpus):
        for count in range(max_sources if selection.any() else 1):
            centers=[(dx*space,dy*space) for dx in (-1,0,1) for dy in (-1,0,1)]
            for a,b,_ in accepted:
                centers.extend([(a+space,b),(a-space,b),(a,b+space),(a,b-space)])
            prior=chosen[-1] if chosen is not None else None
            top=search(centers,times,prior)
            if top is None:break
            e,n,sec=top[2]
            refine=[(e+dx*space/2,n+dy*space/2) for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1))]
            trial_times=np.unique(np.round(np.array([sec,max(0,sec-step_t/2),sec+step_t/2])/STEP))*STEP
            trial=search(refine,trial_times,prior)
            if trial is not None and trial[0]>top[0]:top=trial
            history.append(dict(sources=count+1,variance_reduction_train=top[0],variance_reduction_selection=top[1],
                                candidate_east_north_time=top[2],rank=int(top[4]),condition=top[5]))
            if chosen is not None and (top[1]-chosen[1]<.05 or top[4]<parameter_count*(count+1)):break
            chosen=top;accepted.append(top[2])
    if chosen is None:raise ValueError("No identifiable centroid candidate")
    tr,selection_vr,_,coef,rank,condition,a=chosen
    te=variance_reduction(y[test],(a@coef)[test])
    x=coef.reshape(-1,parameter_count)@tensor_map.T
    sources=[]
    for (east,north,sec),m in zip(accepted,x):
        moment=scalar_moment(m);lat,lon=source_point(event,east,north)
        sources.append(dict(east_km=east,north_km=north,latitude=lat,longitude=lon,time_s=sec,depth_km=depth,
                            mt_Nm=(m*BASIS_NM).tolist(),scalar_moment_Nm=moment,source_sigma_s=width))
    predicted=np.full(shape,np.nan)
    predicted[station,component,idx]=(a@coef)*scale[station]
    quality=[]
    if te<.30:quality.append("poor prediction at held-out sites")
    if te<tr-.25:quality.append("training and held-out fits differ substantially")
    if rank<len(coef) or condition>100:quality.append("some tensor combinations are weakly constrained")
    total=sum(s['scalar_moment_Nm'] for s in sources)
    net_moment=scalar_moment(x.sum(axis=0))
    cancellation=net_moment/max(total,1.e-30)
    if cancellation<.65:
        quality.append("subevent tensors partly cancel; summed scalar moments are sensitive to source splitting")
    if len(sources)>1 and np.min(np.diff(sorted(s['time_s'] for s in sources)))<max(STEP,width):
        quality.append("overlapping centroid times do not resolve sequential rupture")
    return dict(sources=sources,history=history,quality_flags=quality,variance_reduction_train=tr,
                summed_scalar_moment_Nm=total,net_tensor_scalar_moment_Nm=net_moment,net_to_summed_moment_ratio=cancellation,
                variance_reduction_heldout=te,variance_reduction_selection=selection_vr,
                tensor_constraint='full' if full_tensor else 'zero trace',selection_ids=list(obs['ids'][selection]),
                heldout_ids=list(obs["ids"][withheld]),
                tensor_order="rr,tt,pp,rt,rp,tp (up,south,east)",magnitude_from_sum_moments=float((2/3)*(np.log10(total)-9.1)),
                depth_km=depth,band_period_s=[80,250],model="ak135f_5s",synthetic_latitudes="geocentric WGS84",stations=len(obs["ids"])),dict(
                    time=time,observed=measured,predicted=predicted,holdout=withheld,ids=obs['ids'],
                    lat=obs['lat'],lon=obs['lon'],windows=win,selection=selection,profile=np.array(profile))


def injection(event,obs,depth):
    """A double couple at the epicenter, with known centroid time and zero observational noise."""
    duration=dimensions(event['mag'])[1]
    width=max(7.,min(32.,duration*.07))
    sec=STEP*max(1,round(duration*.25/STEP))
    b=basis_functions(event,obs,0.,0.,depth,width)
    # Scalar moment 1e20 N m. Timing and polarity are retained at every site.
    traces=b@np.array([0.,0.,0.,0.,0.,1.])
    gt=obs['time'][::int(STEP/DT)]+sec
    synthetic=np.array([[np.interp(obs['time'],gt,row,left=0.,right=0.) for row in site] for site in traces])
    return dict(obs,obs=synthetic),sec
