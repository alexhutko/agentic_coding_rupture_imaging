"""Report measurable properties of the high-frequency image and its resolution."""
import numpy as np
from scipy.ndimage import label


def footprint(image,axis):
    a=np.nan_to_num(image)
    peak=np.unravel_index(np.argmax(a),a.shape)
    mask=a>=.5*a[peak]
    groups,_=label(mask)
    connected=groups==groups[peak]
    y,x=np.where(connected)
    step=float(axis[1]-axis[0])
    # Use the central half-power component; report orthogonal geographic widths.
    return dict(east_width_km=(np.ptp(x)+1)*step,north_width_km=(np.ptp(y)+1)*step,
                edge=bool(np.any(connected[[0,-1]]) or np.any(connected[:,[0,-1]])))


def tracks(result):
    img=result['images']; t=result['time']; ax=result['axis']
    valid=np.any(np.isfinite(img),axis=(1,2))
    if not valid.any():raise ValueError("No time frame retained adequate station coverage")
    frames=img[valid]
    idx=np.argmax(np.nan_to_num(frames,nan=-np.inf).reshape(len(frames),-1),axis=1)
    y,x=np.unravel_index(idx,frames.shape[1:])
    amplitude=frames[np.arange(len(frames)),y,x]
    return t[valid],ax[x],ax[y],amplitude


def summarize(result):
    t,x,y,p=tracks(result)
    strength=p/max(p.max(),1e-20);strong=strength>=.15
    ats=result['arf_time'];arf=result['arf'][np.argmin(abs(ats))]
    rf=footprint(arf,result['axis'])
    bounds=float(result['axis'][-1])
    summary=dict(arf=rf,stations=int(len(result['stations'])),strong_threshold=.15,
                 time_above_threshold_s=[float(t[strong].min()),float(t[strong].max())],
                 extent_from_epicenter_km=float(np.max(np.hypot(x[strong],y[strong]))),
                 frame_count=int(len(t)),strong_boundary_fraction=float(np.mean(
                     (abs(x[strong])>=bounds)|(abs(y[strong])>=bounds))))
    summary['quality_flags']=[]
    if summary['stations']<15:summary['quality_flags'].append('sparse array')
    if rf['edge']:summary['quality_flags'].append('half-power resolution contour touches grid boundary')
    if summary['strong_boundary_fraction']>.05:summary['quality_flags'].append('bright peaks reach the grid edge')
    summary['physical_quantity']='band-limited relative beam power'
    return summary
