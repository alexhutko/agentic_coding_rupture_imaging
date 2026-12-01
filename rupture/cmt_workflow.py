"""Produce one event's moment tensors, waveform fits, resolution test and figures."""
import fcntl
from pathlib import Path
import resource
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np

from .cmt_figures import plot
from .data_figures import long_period
from .products import DATA_FIGURES, install_products, link_overviews, product_bytes
from .catalog import event_dir, event_name
from .geometry import dimensions
from .longperiod import observed
from .multicmt import injection, inversion
from .transport import data_root, save_json


def run_cmt(event,args,start):
    if args.array or args.stations:
        raise ValueError("Multi-CMT uses a global three-component array. Supply --local-data for a different prepared observation set.")
    if args.cmt_depth is not None and not 0 < args.cmt_depth < 700:
        raise ValueError("Centroid depth must be positive and below 700 km")
    if args.local_data:
        path=Path(args.local_data)
        with np.load(path/"observed.npz" if path.is_dir() else path) as f:
            obs=dict(f)
    else:
        obs=observed(event)
    acquisition=monotonic()-start
    base=data_root().parent/"results"/("development" if event["reference"] else "catalog")
    output=(args.output or event_dir(base,event)/"global"/"cmt").resolve()
    output.mkdir(parents=True,exist_ok=True)
    options=dict(cpus=args.cpus,depth=args.cmt_depth,full_tensor=args.full_tensor)
    with (output/".run.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with TemporaryDirectory(dir=output) as tmp:
            work=Path(tmp)
            tic=monotonic()
            summary,fit=inversion(event,obs,max_sources=args.max_subevents,**options)
            compute=monotonic()-tic
            tic=monotonic()
            synthetic,true_time=injection(event,obs,summary["depth_km"])
            resolution,check=inversion(event,synthetic,max_sources=1,**options)
            est=resolution['sources'][0]
            error_km=float(np.hypot(est['east_km'],est['north_km']))
            summary["point_source_recovery"]=dict(true_east_north_km=[0,0],true_time_s=true_time,
                true_scalar_moment_Nm=1.e20,location_error_km=error_km,time_error_s=est['time_s']-true_time,
                recovered_scalar_moment_Nm=est['scalar_moment_Nm'],heldout_variance_reduction=resolution['variance_reduction_heldout'])
            source=summary["sources"]
            duration=dimensions(event["mag"])[1]
            t=np.arange(0.,duration+1.,1.)
            rates=np.array([s['scalar_moment_Nm']/(np.sqrt(2*np.pi)*s['source_sigma_s'])*
                            np.exp(-.5*((t-s['time_s'])/s['source_sigma_s'])**2) for s in source])
            np.savez_compressed(work/"fit.npz",**fit,source_time=t,moment_rate=rates,resolution_profile=check["profile"])
            resolution_seconds=monotonic()-tic
            tic=monotonic()
            plot(event,summary,fit,check['profile'],t,rates,work,movies=not args.no_movies,spacing=args.spacing)
            long_period(event,fit,work/"figures")
            link_overviews(work/"figures")
            usage=resource.getrusage(resource.RUSAGE_SELF)
            summary.update(event_id=event["id"],event_name=event_name(event),origin=event["utc"],method="cmt",array="global",
                           catalog_magnitude=event["mag"],fitted_magnitude=summary["magnitude_from_sum_moments"],
                           physical_quantity="Gaussian source moment rate in N m/s",max_sources=args.max_subevents,
                           fit_step_s=8,relative_singular_value_cutoff=.01,selection_vr_gain_required=.05,
                           cpus_requested=args.cpus,acquisition_qc_s=round(acquisition,3),compute_s=round(compute,3),
                           resolution_s=round(resolution_seconds,3),render_s=round(monotonic()-tic,3),
                           elapsed_s=round(monotonic()-start,3),process_peak_rss_mib=round(usage.ru_maxrss/1024,1),
                           process_cpu_s=round(usage.ru_utime+usage.ru_stime,3),
                           farthest_centroid_km=max(float(np.hypot(s["east_km"],s["north_km"])) for s in source),
                           centroid_span_s=max(s["time_s"] for s in source)-min(s["time_s"] for s in source))
            summary["data_figures"]=DATA_FIGURES
            summary["retained_product_bytes"]=product_bytes(work)
            save_json(work/"summary.json",summary)
            (work/"summary.txt").write_text("Multi-CMT   "+event_name(event)+"\n"+"\n".join(f"{k} = {v}" for k,v in summary.items())+"\n")
            install_products(work,output)
    print(f"Multi-CMT {event_name(event)}: {len(source)} centroids, held-out VR {summary['variance_reduction_heldout']:.3f}, {summary['elapsed_s']} s",flush=True)
    return output
