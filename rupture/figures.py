"""Shared map bounds, time colors and axes for the event images and movies."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import Normalize
import numpy as np

from .diagnostics import footprint, tracks
from .geometry import distance_deg, dimensions
from .quality import RATE

LABELS={"bp":"Nth-root backprojection","music":"MUSIC","cs":"Compressive sensing","cmt":"Multi-CMT"}


def write(fig,path):
    fig.savefig(path,dpi=135,bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {path.name}",flush=True)


def plot_event(event, method, data, result, dest, *, movies=True):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    axval=result['axis'];half=float(axval[-1]);t,x,y,p=tracks(result)
    extent=[-half,half,-half,half]
    if method == "bp":
        from .bp_panels import overview, records
        overview(event, data, result, dest)
        records(event, data, result, dest)
    else:
        color=Normalize(0,dimensions(event["mag"])[1])
        power=p/max(p.max(),1e-30)
        selected=power>=.15
        caption=f"{LABELS[method]}   |   {event['utc'][:10]}   Mw {event['mag']:g}   |   {len(result['stations'])} sites"
        quantity={'bp':'Relative beam power','music':'Relative pseudospectrum','cs':'Relative coefficient power'}[method]
        extent=[-half,half,-half,half]
        lim=dimensions(event["mag"])[1]
        fig,axs=plt.subplots(2,2,figsize=(9.6,7.3),layout="constrained")
        fig.suptitle(caption,fontsize=15,fontweight="bold")
        maps=axs[0]
        for a in maps:
            a.set(xlim=extent[:2],ylim=extent[2:],xlabel="East of epicenter (km)",ylabel="North (km)",aspect="equal")
            a.scatter(0,0,marker="*",s=100,facecolor="white",edgecolor="black",zorder=6)
        maps[0].set_title("Radiation maxima above 15% of peak")
        dots=maps[0].scatter(x[selected],y[selected],s=12+40*power[selected],c=t[selected],norm=color,cmap="viridis")
        fig.colorbar(dots,ax=maps[0],label="Source time (s)",shrink=.82)
        arf=result['arf'][np.argmin(abs(result['arf_time']))]
        normalized=arf/max(np.nanmax(arf),1e-30)
        pic=maps[1].imshow(normalized,origin="lower",extent=extent,vmin=0,vmax=1,cmap="magma",interpolation="nearest")
        maps[1].contour(axval,axval,normalized,levels=[.5],colors="white",linewidths=.8)
        maps[1].set_title("Point-source recovery at origin time")
        fig.colorbar(pic,ax=maps[1],label="Fraction of maximum",shrink=.82)
        axs[1,0].plot(t,power,color="#07696a")
        axs[1,0].axhline(.15,color="gray",ls=":",lw=.8)
        axs[1,0].set(xlim=(0,lim),ylim=(0,1.06),xlabel="Seconds since origin",ylabel=quantity,title="Spatial maximum through time")
        distance=np.hypot(x,y)
        axs[1,1].scatter(t[selected],distance[selected],c=t[selected],norm=color,cmap="viridis",s=17)
        for v,ls in [(2,":"),(3,"--"),(4,"-.")]:
            axs[1,1].plot([0,lim],[0,v*lim],ls,color="0.45",lw=.8,label=f"{v} km/s")
        axs[1,1].set(xlim=(0,lim),ylim=(0,half*1.42),xlabel="Seconds since origin",ylabel="Epicentral distance (km)",title="Apparent migration")
        axs[1,1].legend(frameon=False,fontsize=8)
        write(fig,dest/"rupture.png")
        ids=result["stations"];dist=distance_deg(event["lat"],event["lon"],data["lat"][ids],data["lon"][ids])
        order=np.argsort(dist); sta=ids[order]
        fig,axs=plt.subplots(1,3,figsize=(12,4.1),layout="constrained")
        for a,key,title in zip(axs[:2],["raw","aligned"],["Before relative timing corrections","After MCCC alignment"]):
            matrix=data[key][sta];ts=data["time"];keep=(ts>=-15)&(ts<=min(100.,lim))
            pcm=a.imshow(matrix[:,keep],aspect="auto",extent=[ts[keep][0],ts[keep][-1],len(matrix),0],
                         cmap="RdBu_r",vmin=-2,vmax=2,interpolation="nearest")
            a.axvline(0,color="black",lw=.75);a.set(title=title,xlabel="Time relative to predicted P (s)",ylabel="Station rank by distance")
        fig.colorbar(pcm,ax=axs[1],label="Onset-normalized velocity",shrink=.8)
        # Wrap around the event longitude so the map stays continuous across the dateline.
        center=event["lon"]
        lon=((data["lon"][ids]-center+180)%360)-180+center
        sc=axs[2].scatter(lon,data["lat"][ids],c=dist,cmap="plasma",s=11)
        axs[2].scatter(center,event["lat"],marker="*",color="black",s=70)
        axs[2].set(xlim=(center-180,center+180),ylim=(-90,90),title="Array and epicenter",
                   xlabel="Longitude (degrees)",ylabel="Latitude (degrees)")
        fig.colorbar(sc,ax=axs[2],label="Distance (degrees)",shrink=.8)
        fig.suptitle(caption)
        write(fig,dest/"records.png")
    if not movies:return
    for field,clock,filename in [("images","time","rupture.mp4"),("arf","arf_time","resolution.mp4")]:
        images=result[field];times=result[clock]
        maximum=max(np.nanmax(images),1e-30)
        fig,a=plt.subplots(figsize=(5,4),layout="constrained")
        shown=a.imshow(np.zeros_like(images[0]),extent=extent,origin="lower",vmin=0,vmax=1,cmap="magma")
        a.scatter(0,0,marker="+",s=50,color="white");a.set(xlabel="East of epicenter (km)",ylabel="North (km)")
        fig.colorbar(shown,ax=a,label="Fraction of movie maximum")
        title=a.set_title("");writer=FFMpegWriter(fps=8,codec="libx264",extra_args=["-threads","1","-pix_fmt","yuv420p"])
        with writer.saving(fig,str(dest/filename),dpi=88):
            for i in np.unique(np.linspace(0,len(times)-1,min(100,len(times))).astype(int)):
                shown.set_data(images[i]/maximum);title.set_text(f"{LABELS[method]}  |  {times[i]:+.0f} s");writer.grab_frame()
        plt.close(fig)
        print(f"Wrote {filename}",flush=True)
