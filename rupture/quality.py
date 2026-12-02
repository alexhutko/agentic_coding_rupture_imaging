"""Select an aligned array from independent site records using early P and pre-P noise."""
from pathlib import Path

import numpy as np
from obspy import read, UTCDateTime
from scipy.signal import butter, sosfiltfilt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import lsqr

from .geometry import dimensions, distance_deg, p_time

RATE = 10.
BP_BAND = (.5,1.5)
ALIGN_BAND = (.15,.7)


def filtered(trace, band):
    sr = trace.stats.sampling_rate
    vals = np.asarray(trace.data,dtype=float)
    if len(vals)<sr*20 or sr<=2*band[1] or not np.all(np.isfinite(vals)) or np.ptp(vals)==0:
        raise ValueError("short, flat, invalid samples or insufficient bandwidth")
    # Taper record edges before filtering; the retained signal windows are interior.
    tr=trace.copy().detrend("linear").taper(max_percentage=.03, max_length=4)
    return sosfiltfilt(butter(3,band,fs=sr,btype="bandpass",output="sos"),tr.data)


def sac_records(directory):
    for file in sorted(Path(directory).iterdir()):
        if ".sac" not in file.name.lower(): continue
        for tr in read(str(file),format="SAC"):
            yield tr,float(tr.stats.sac.stla),float(tr.stats.sac.stlo)


class ArrayQualityError(ValueError):
    def __init__(self, message, audit):
        super().__init__(message)
        self.audit=audit


def clipped(trace):
    """Four or more consecutive samples at a nonzero signal rail indicate saturation."""
    x=np.asarray(trace.data)
    if x.size<5 or not np.all(np.isfinite(x)) or np.ptp(x.astype(float))==0:return False
    low,high=np.min(x),np.max(x)
    center=np.median(x)
    for rail in (low,high):
        if rail==0 or abs(rail-center)<.25*(float(high)-float(low)):continue
        hits=x==rail
        if np.any(hits[:-3]&hits[1:-2]&hits[2:-1]&hits[3:]):return True
    return False


def rms(x):
    return np.sqrt(np.mean(x*x))


def multichannel_lags(snippets, rate=RATE):
    """Fit t[j]-t[i] from P-window correlations. Anchor the mean correction to zero."""
    n,t = snippets.shape
    # Center each candidate lag window individually. Keep each trace pair's best lag.
    span = int(3*rate)
    k = t-2*span
    ref = snippets[:,span:span+k].copy()
    ref -= ref.mean(axis=1,keepdims=True)
    ref /= np.maximum(np.linalg.norm(ref,axis=1,keepdims=True),1e-12)
    cc = np.full((n,n),-1.,np.float32)
    lags = np.zeros((n,n),np.float32)
    for shift in range(-span,span+1):
        other = snippets[:,span+shift:span+shift+k].copy()
        other -= other.mean(axis=1,keepdims=True)
        other /= np.maximum(np.linalg.norm(other,axis=1,keepdims=True),1e-12)
        c = ref @ other.T
        better = c > cc
        cc[better] = c[better]
        lags[better] = shift/rate
    # Reverse measurement supplies a reciprocity check; there must be several
    # consistent independent edges per station to constrain a useful correction.
    i,j = np.where(np.triu((np.minimum(cc,cc.T)>=.50) & (np.abs(lags+lags.T)<=.5),1))
    zero=np.zeros(n); none=np.zeros(n,dtype=bool)
    if not len(i):return zero,zero,zero,none
    adjacency=coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)).tocsr()
    _,labels=connected_components(adjacency,directed=False)
    group=labels==np.argmax(np.bincount(labels))
    edge=group[i]&group[j]
    i,j=i[edge],j[edge]
    if not len(i):return zero,zero,zero,none
    corr=np.minimum(cc[i,j],cc[j,i])
    d=(lags[i,j]-lags[j,i])/2
    rows=np.arange(len(i))
    matrix=coo_matrix((np.r_[-np.ones(len(i)),np.ones(len(i))],(np.r_[rows,rows],np.r_[i,j])),shape=(len(i),n)).tocsr()
    w=corr**2
    for _ in range(4):
        weight=np.sqrt(w)
        correction=lsqr(matrix.multiply(weight[:,None]),d*weight,atol=1e-6,btol=1e-6)[0]
        residual=np.abs(matrix @ correction - d)
        w=corr**2*np.minimum(1.,.30/np.maximum(residual,.001))
    median_cc,scatter=np.zeros(n),np.full(n,np.inf)
    count=np.bincount(np.r_[i,j],minlength=n)
    for idx in np.where(count)[0]:
        use=(i==idx)|(j==idx)
        median_cc[idx]=np.median(corr[use])
        scatter[idx]=np.median(residual[use])
    good=group&(count>=min(3,n-1))&(scatter<=.65)&(median_cc>=.53)
    if good.any():correction-=np.mean(correction[good])
    return correction,median_cc,scatter,good


def prepare(event, records, *, imaging_band=BP_BAND, alignment_band=ALIGN_BAND):
    """Select direct-P stations, normalize by their early-P RMS and align onsets.

    imaging_band sets the signal and noise band in Hz. alignment_band controls
    the MCCC filter independently for comparisons at fixed onset timing.
    Return both the unshifted and aligned traces plus station-by-station QC.
    """
    origin=UTCDateTime(event["utc"])
    duration=dimensions(event["mag"])[1]
    time=np.arange(-55.,duration+45.,1/RATE)
    duration_p=min(18.,max(8.,duration*.10))
    noise=(time>=-40)&(time< -20)
    early=(time>=0)&(time<duration_p)
    align=(time>=-4)&(time<duration_p+4)
    candidates={}; audit=[]
    for tr,lat,lon in records:
        row=dict(id=tr.id,lat=float(lat),lon=float(lon))
        audit.append(row)
        if tr.stats.get('rupture_clipped',False) or clipped(tr):
            row['reason']='sustained clipping at a signal rail';continue
        dist=float(distance_deg(event["lat"],event["lon"],lat,lon))
        if not 30 <= dist <= 90:
            row["reason"]="outside direct-P distance interval";continue
        predicted=float(p_time(event["depth_km"],dist))
        if not np.isfinite(predicted):row["reason"]="no direct P";continue
        start=float(tr.stats.starttime-origin)-predicted
        end=float(tr.stats.endtime-origin)-predicted
        if start> -40 or end<duration_p+5:
            row["reason"]="incomplete noise or onset window";continue
        try:
            # The public reference SACs contain a single component per file.
            low=filtered(tr,alignment_band); high=filtered(tr,imaging_band)
        except (ValueError,FloatingPointError) as err:
            row["reason"]=str(err);continue
        original=start+np.arange(len(low))/tr.stats.sampling_rate
        x=np.interp(time,original,high,left=np.nan,right=np.nan)
        y=np.interp(time,original,low,left=np.nan,right=np.nan)
        n=rms(x[noise]); a=rms(x[early])
        if not np.isfinite(n+a) or min(n,a)<=0:
            row["reason"]="unusable signal or noise";continue
        snr=float(a/n);row.update(snr=round(snr,3),distance=round(dist,3))
        if snr<1.6:
            row["reason"]="P/noise RMS below 1.6";continue
        site=(tr.stats.network,tr.stats.station)
        old=candidates.get(site)
        if old is not None and old[0]>=snr:
            row["reason"]="duplicate site record";continue
        if old is not None:old[-1]["reason"]="duplicate site record"
        candidates[site]=(snr,lat,lon,x/a,y[align],row)
    if len(candidates)<5:raise ArrayQualityError(f"only {len(candidates)} records passed noise and coverage checks",audit)
    vals=list(candidates.values())
    lag,cc,error,good=multichannel_lags(np.asarray([v[4] for v in vals]))
    # Different network codes can operate at the same physical facility.
    # Keep the higher-SNR record when positions are within roughly one km.
    accepted=[]
    for idx in np.argsort([-v[0] for v in vals]):
        snr,lat,lon,x,_,row=vals[idx]
        row.update(mccc=round(float(cc[idx]),3),lag_s=round(float(lag[idx]),3),
                   lag_residual_s=round(float(error[idx]),3) if np.isfinite(error[idx]) else None)
        if not good[idx]:row["reason"]="incoherent/poorly constrained MCCC";continue
        if any(distance_deg(lat,lon,vals[j][1],vals[j][2])<.009 for j in accepted):
            row["reason"]="colocated within 1 km";continue
        accepted.append(idx);row["reason"]="kept"
    if len(accepted)<5:raise ArrayQualityError(f"only {len(accepted)} independent sites passed MCCC",audit)
    i=np.array(accepted); ids=np.array([vals[j][-1]["id"] for j in i])
    raw=np.array([vals[j][3] for j in i],np.float32)
    aligned=np.array([np.interp(time+lag[j],time,vals[j][3],left=np.nan,right=np.nan) for j in i],np.float32)
    return dict(time=time,raw=raw,aligned=aligned,ids=ids,imaging_band=np.asarray(imaging_band),lat=np.array([vals[j][1] for j in i]),
                lon=np.array([vals[j][2] for j in i]),snr=np.array([vals[j][0] for j in i]),
                lag=lag[i],cc=cc[i]),audit
