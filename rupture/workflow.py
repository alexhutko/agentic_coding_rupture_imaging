"""Command-line entry points and file layout for one event and array."""
import argparse
from collections import Counter
import fcntl
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import resource
import tarfile
import tempfile
from time import monotonic

import numpy as np
from obspy import UTCDateTime

from .catalog import event_dir, event_keys, event_name, events
from .geometry import distance_deg
from .transport import Downloader, MissingStage, RetryLater, data_root, offline, save_json
from .acquire import atomic_bytes, local_records, records, select_regions, stage
from .products import DATA_FIGURES, install_products, link_overviews, product_bytes
from .quality import ArrayQualityError, prepare, sac_records

FIXTURES={"tohoku":"TohokuTAData","palu":"PaluAUData"}
MUSIC_REV="3c415db41fcb7e478e9c440676b8b7936c97afa5"
MUSIC_HASH="d557004684bb6598c04aec9242cdeb9786710ed17a2409e9d02151c21b150981"


def example_dir(name):
    base=data_root()/"sources"/"musicbp"
    dest=base/("MUSICBP-"+MUSIC_REV)/"code"/FIXTURES[name]
    if dest.exists():return dest
    response=Downloader().request("https://codeload.github.com/lsmeng/MUSICBP/tar.gz/"+MUSIC_REV)
    if hashlib.sha256(response.content).hexdigest()!=MUSIC_HASH:
        raise ValueError("Unexpected reference archive checksum")
    base.mkdir(parents=True,exist_ok=True)
    with tarfile.open(fileobj=BytesIO(response.content),mode="r:gz") as f:f.extractall(base,filter="data")
    return dest


def resolve(args):
    rows=events()
    if args.event:
        matches=[e for e in rows if args.event in event_keys(e)]
    else:
        if args.lat is None or args.lon is None:raise ValueError("Supply an event ID, reference name, or latitude and longitude")
        matches=[e for e in rows if distance_deg(args.lat,args.lon,e["lat"],e["lon"])<.8]
        if args.depth is not None:matches=[e for e in matches if abs(e["depth_km"]-args.depth)<=50]
        if args.origin:matches=[e for e in matches if abs(UTCDateTime(e["utc"])-UTCDateTime(args.origin))<120]
        if args.mag is not None:matches=[e for e in matches if abs(e["mag"]-args.mag)<.45]
        if not matches and args.origin and args.depth is not None:
            ts=UTCDateTime(args.origin)
            return dict(id="local-"+ts.strftime("%Y%m%dT%H%M%S"),utc=str(ts),lat=args.lat,lon=args.lon,
                        depth_km=args.depth,mag=args.mag if args.mag is not None else 7.5,
                        mag_type="user" if args.mag is not None else "assumed",title="User-specified origin",reference="")
    if len(matches)!=1:
        raise ValueError("Supply a unique origin or event ID. Candidates: "+(", ".join(e["id"] for e in matches) or "none"))
    return matches[0]


def local_key(directory):
    root=Path(directory).resolve()
    digest=hashlib.sha256(str(root).encode())
    for file in sorted(root.iterdir()):
        if file.is_file():
            info=file.stat()
            digest.update(str((file.name,info.st_size,info.st_mtime_ns)).encode())
    return "local-"+digest.hexdigest()[:12]


def load_array(event,region=None,local=None):
    if not local and not region and event.get("reference") not in FIXTURES:
        selection_file=event_dir(data_root()/"prepared",event)/"selected.json"
        if selection_file.exists():
            selection=json.loads(selection_file.read_text())
            if selection.get("qc_version")==3:
                try:return load_array(event,selection["selected"])
                except (ArrayQualityError,MissingStage,RetryLater,RuntimeError):pass
        trials=[];best=None
        for candidate in select_regions(event):
            try:
                trial=load_array(event,candidate)
            except (ArrayQualityError,MissingStage,RetryLater,RuntimeError) as exc:
                trials.append(dict(region=candidate,status=str(exc)))
                continue
            sites=len(trial[0]["ids"])
            trials.append(dict(region=candidate,eligible_sites=sites))
            if best is None or sites>len(best[0]["ids"]):best=trial
            # Make an effort to find coverage before accepting a small first choice.
            # Keep every available site in the selected array; this is no upper bound.
            if sites>=50:break
        if best is not None:
            if not offline():save_json(selection_file,dict(selected=best[2],trials=trials,qc_version=3))
            return best
        message="No eligible prepared array for "+event["id"]+". "+str(trials)
        if offline():raise MissingStage(message)
        raise RuntimeError(message)
    fixture=not local and not region and event.get("reference") in FIXTURES
    name=(local_key(local) if local else
          ("published" if fixture else (region or select_regions(event)[0])))
    cache=event_dir(data_root()/"prepared",event)/name
    if offline():
        if not (cache/"array.npz").is_file() or not (cache/"qc.json").is_file():
            raise MissingStage(f"Stage prepared array {event['id']}/{name} first")
        with np.load(cache/"array.npz") as f:return dict(f),cache,name
    cache.mkdir(exist_ok=True,parents=True)
    with (cache/"prepare.lock").open("a") as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        file=cache/"array.npz"
        # Online staging upgrades old QC caches from their original inputs.
        # An offline clone may still run an older prepared cache, marked in its summary.
        fresh=False
        if file.is_file():
            with np.load(file) as saved:fresh="qc_version" in saved and int(saved["qc_version"])>=3
        if not fresh:
            if local:
                vals=local_records(local)
            elif fixture:
                vals=sac_records(example_dir(event["reference"]))
            else:
                store=event_dir(data_root()/"fdsn",event)/name/"vertical-30-90"
                if not (store/"manifest.json").is_file() or not json.loads((store/"manifest.json").read_text()).get("files"):
                    store=stage(event,name)
                vals=records(store,low_frequency=(name=="GSN"))
            try:
                data,audit=prepare(event,vals,imaging_band=(.05,.25),alignment_band=(.05,.25)) if name=="GSN" else prepare(event,vals)
            except ArrayQualityError as exc:
                save_json(cache/"qc.json",exc.audit)
                raise
            data["qc_version"]=3
            save_json(cache/"qc.json",audit)
            with tempfile.NamedTemporaryFile(dir=cache,delete=False) as tmp:
                np.savez_compressed(tmp,**data);tmp.flush();os.replace(tmp.name,file)
        with np.load(file) as f:data=dict(f)
    return data,cache,name


def parser(method):
    p=argparse.ArgumentParser(description=f"Run {method} for a frozen catalog event, a reference name or an explicit origin.")
    p.add_argument("event",nargs="?",help="catalog event name, USGS ID or alias, or a reference such as palu")
    p.add_argument("-lat",type=float);p.add_argument("-lon",type=float);p.add_argument("-depth",type=float)
    p.add_argument("-mag",type=float);p.add_argument("--origin")
    if method=="cmt":
        p.add_argument("--max-subevents",type=int,choices=range(1,6),default=3)
        p.add_argument("--cmt-depth",type=int,help="trial centroid depth in km")
        p.add_argument("--full-tensor",action="store_true",help="allow an isotropic component")
    if method == "bp":
        p.add_argument("--keep-dense-clusters", action="store_true",
                       help="Retain all eligible stations for a full-array BP control")
    p.add_argument("--array",help="regional array, GSN, or a 30-degree azimuthal swath AZ000, AZ030, ..., AZ330")
    p.add_argument("--local-data",type=Path,help="local SAC or miniSEED + StationXML directory for short periods, or an observed.npz file for CMT")
    p.add_argument("--cpus",type=int,default=1);p.add_argument("--stations",type=int)
    p.add_argument("--spacing",type=float,help="source grid spacing in km")
    p.add_argument("--root",type=float,default=2);p.add_argument("--device",choices=["cpu","gpu","auto"],default="cpu")
    p.add_argument("--rank",type=int,choices=[1,2,3],default=1,help="MUSIC signal subspace rank")
    p.add_argument("--penalty",type=float,default=.22,help="sparse penalty as a fraction of maximum group correlation")
    p.add_argument("--output",type=Path);p.add_argument("--no-movies",action="store_true")
    return p


def run(method,args):
    from .backprojection import bp
    from .diagnostics import summarize
    from .figures import plot_event
    from .data_figures import short_period
    started=monotonic()
    event=resolve(args)
    if args.cpus<1 or (args.spacing is not None and args.spacing<=0):raise ValueError("Use positive CPU count and spacing")
    if args.device=="gpu":raise ValueError("GPU runs require a validated and authorized backend")
    if method=="cmt":
        from .cmt_workflow import run_cmt
        return run_cmt(event,args,started)
    data,cache,region=load_array(event,args.array,args.local_data)
    acquisition_s=monotonic()-started
    base=data_root().parent/"results"/("development" if event["reference"] else "catalog")
    default=event_dir(base,event)/region/method
    output=(args.output or default).resolve()
    output.mkdir(exist_ok=True,parents=True)
    name=f"{method} {event_name(event)}/{region}"
    with (output/".run.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with tempfile.TemporaryDirectory(dir=output) as tmp:
            work=Path(tmp)
            tic=monotonic()
            if method=="bp":
                # The median spacing of a worldwide array is an inappropriate
                # scale for a local patch. Keep the entire QC-passed GSN control.
                result=bp(event,data,cpus=args.cpus,stations=args.stations,root=args.root,spacing=args.spacing,
                          thin_clusters=(region != "GSN" and not args.keep_dense_clusters))
            else:
                from .spectral import spectral_image
                result=spectral_image(method,event,data,cpus=args.cpus,stations=args.stations,spacing=args.spacing,
                                      rank=args.rank,penalty=args.penalty)
            calc=monotonic()-tic
            summary=summarize(result)
            if method=="cs":
                gaps=result["relative_duality_gaps"]
                summary["p90_relative_duality_gap"]=float(np.percentile(gaps,90)) if len(gaps) else None
                if len(gaps) and np.percentile(gaps,90)>.05:
                    summary["quality_flags"].append("sparse fit convergence varies by window")
                checks=result["heldout_checks"]
                check=checks[(checks[:,0]>=0)&(checks[:,0]<=result['time'][-1])]
                summary['withheld_station_count']=len(result['heldout_station_indices'])
                summary['withheld_window_count']=len(check)
                if len(check):
                    vr=float(np.average(check[:,1],weights=check[:,3]))
                    summary['heldout_energy_weighted_variance_reduction']=vr
                    if vr<.25:summary['quality_flags'].append("poor prediction of withheld short-period data")
                else:summary['quality_flags'].append("insufficient withheld short-period data")
            if method=="music" and len(result["window_diagnostic"]):
                summary["median_subspace_gap"]=float(np.median(result["window_diagnostic"]))
            summary["physical_quantity"]={"bp":"relative short-period beam power","music":"MUSIC pseudospectrum","cs":"squared sparse coefficient norm"}[method]
            result["station_ids"]=data["ids"][result["stations"]]
            np.savez_compressed(work/"image.npz",**result)
            tic=monotonic();plot_event(event,method,data,result,work,movies=not args.no_movies)
            short_period(event,method,data,result,work/"figures")
            link_overviews(work/"figures")
            usage=resource.getrusage(resource.RUSAGE_SELF)
            summary.update(event_id=event["id"],event_name=event_name(event),origin=event["utc"],method=method,array=region,
                           acquisition_qc_s=round(acquisition_s,3),compute_s=round(calc,3),
                           render_s=round(monotonic()-tic,3),elapsed_s=round(monotonic()-started,3),
                           cpus_requested=args.cpus,process_peak_rss_mib=round(usage.ru_maxrss/1024,1),
                           process_cpu_s=round(usage.ru_utime+usage.ru_stime,3),band_hz=list(data.get("imaging_band", (.5,1.5))),
                           sites_qc=len(data["ids"]),qc_version=int(data.get("qc_version",1)),qc_counts=dict(Counter(x["reason"] for x in json.loads((cache/"qc.json").read_text()))),
                           fitted_magnitude=None,catalog_magnitude=event["mag"],
                           array_bytes=sum(p.stat().st_size for p in cache.iterdir() if p.is_file()))
            summary["data_figures"]=list(DATA_FIGURES)
            if method == "bp":
                owners = result["cluster_owner"]
                summary["out_of_aperture"] = int((owners < 0).sum())
                summary["dense_patch_omissions"] = int(((owners >= 0) & (owners != np.arange(len(owners)))).sum())
                summary["dense_patch_radius_km"] = round(float(result["cluster_radius_km"]), 2)
                summary["data_figures"].append("figures/station_selection.csv")
                with np.load(work/"array_response_detail.npz") as detail:
                    from .diagnostics import footprint
                    summary["arf_detail"] = footprint(detail["relative_power"], detail["east_north_km"])

            summary["retained_product_bytes"]=product_bytes(work)
            save_json(work/"summary.json",summary)
            (work/"summary.txt").write_text(name+"\n"+"\n".join(f"{k} = {v}" for k,v in summary.items())+"\n")
            install_products(work,output)
        print(f"{name}: {summary['stations']} sites, {summary['elapsed_s']} s. {output}",flush=True)
    return output


def main(method):
    try:
        run(method,parser(method).parse_args())
    except MissingStage as exc:
        import sys
        print(str(exc),file=sys.stderr)
        raise SystemExit(75) from None
