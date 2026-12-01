"""Long-period centroid maps, waveform comparisons and sampled resolution movies."""
import numpy as np
from .figures import plt, Normalize, FFMpegWriter, write
from .geometry import dimensions, source_grid, distance_deg


def plot(event,summary,fit,resolution,t,rates,dest,*,movies,spacing=None):
    axis,_,_=source_grid(event,spacing)
    half=axis[-1]
    duration=dimensions(event["mag"])[1]
    sources=summary["sources"]
    east,north,sec,moment=np.array([[s[k] for s in sources] for k in
                                     ("east_km","north_km","time_s","scalar_moment_Nm")])
    norm=Normalize(0,duration); scale=moment/max(moment)
    title=f"Multi-CMT   |   {event['utc'][:10]}   Mw {event['mag']:g}   |   {summary['stations']} sites"
    def map_axes(a):
        a.set(xlim=(-half,half),ylim=(-half,half),aspect="equal",xlabel="East of epicenter (km)",ylabel="North (km)")
        a.scatter(0,0,marker="*",s=90,c="white",edgecolors="black",zorder=5)
    def profile_map(a,points):
        pic=a.scatter(points[:,0],points[:,1],c=points[:,3],s=45,cmap="magma",vmin=0,vmax=1)
        return pic
    fig,axs=plt.subplots(2,2,figsize=(9.6,7.3),layout="constrained")
    fig.suptitle(title,fontsize=15,fontweight="bold")
    for a in axs[0]:map_axes(a)
    pts=axs[0,0].scatter(east,north,c=sec,norm=norm,cmap="viridis",s=35+100*scale,edgecolors="black")
    axs[0,0].set_title("Centroids sized by scalar moment")
    fig.colorbar(pts,ax=axs[0,0],label="Source time (s)",shrink=.82)
    at=np.unique(resolution[:,2]);when=at[np.argmin(abs(at-summary['point_source_recovery']['true_time_s']))]
    p=profile_map(axs[0,1],resolution[resolution[:,2]==when])
    fig.colorbar(p,ax=axs[0,1],label="Variance reduction",shrink=.82)
    axs[0,1].set_title(f"Injected epicentral source at {when:g} s\nSampled candidate fits")
    axs[1,0].plot(t,rates.sum(axis=0),color="#07696a")
    axs[1,0].set(xlim=(0,duration),ylim=(0,None),xlabel="Seconds since origin",ylabel="Moment rate (N m/s)",title="Fitted Gaussian source functions")
    axs[1,1].scatter(sec,np.hypot(east,north),c=sec,cmap="viridis",norm=norm,s=35+40*scale)
    for v,ls in [(2,":"),(3,"--"),(4,"-.")]:
        axs[1,1].plot([0,duration],[0,duration*v],ls,color=".45",lw=.8,label=f"{v} km/s")
    axs[1,1].set(xlim=(0,duration),ylim=(0,half*1.42),xlabel="Seconds since origin",ylabel="Centroid distance (km)",title="Centroid distance and time")
    axs[1,1].legend(frameon=False,fontsize=8)
    write(fig,dest/"rupture.png")
    fig,axs=plt.subplots(1,4,figsize=(13.2,5),layout="constrained",gridspec_kw={"width_ratios":[1,1,1,1.15]})
    distance=distance_deg(event['lat'],event['lon'],fit['lat'],fit['lon'])
    order=np.argsort(distance)
    for c,a in enumerate(axs[:3]):
        for j,i in enumerate(order):
            mask=fit['windows'][i]
            x=fit['time'][mask]-distance[i]*111.195/4.0
            obs=fit['observed'][i,c,mask];pred=fit['predicted'][i,c,mask]
            amp=max(np.max(np.abs(obs)),np.max(np.abs(pred)),1.e-30)
            a.plot(x,j+.42*obs/amp,color="0.25",lw=.6)
            a.plot(x,j+.42*pred/amp,color="#ae461c" if fit["holdout"][i] else "#007579",lw=.6)
        a.set(title="ZRT"[c]+" displacement",xlabel="Seconds relative to 4 km/s")
        a.set_yticks(np.arange(len(order))[::3],fit['ids'][order][::3] if c==0 else [],fontsize=6)
    a=axs[-1];center=event['lon'];longitude=(fit['lon']-center+180)%360-180+center
    for mask,label,color in [(fit['holdout'],'Held out','#ae461c'),(fit['selection'],'Model selection','#95852c'),
                             (~(fit['selection']|fit['holdout']),'Fit','#007579')]:
        a.scatter(longitude[mask],fit['lat'][mask],label=label,color=color,s=18)
    a.scatter(center,event['lat'],marker='*',color='black',s=80)
    a.set(xlim=(center-180,center+180),ylim=(-90,90),title="Stations and epicenter",xlabel="Longitude (°)",ylabel="Latitude (°)")
    a.legend(fontsize=8,frameon=False)
    fig.suptitle(title+"\nObserved in gray, predicted in color. Each trace pair shares a scale.")
    write(fig,dest/"records.png")
    if not movies:return
    for observed,name in [(True,"rupture.mp4"),(False,"resolution.mp4")]:
        fig,a=plt.subplots(figsize=(5,4),layout="constrained");map_axes(a)
        if observed:
            clock=np.unique(np.linspace(0,len(t)-1,min(96,len(t))).astype(int))
            pic=a.scatter(east,north,c=sec,cmap="viridis",norm=norm,s=np.zeros(len(sec)))
            fig.colorbar(pic,ax=a,label="Centroid time (s)")
        else:
            clock=np.unique(resolution[:,2])
            initial=resolution[resolution[:,2]==clock[0]];pic=profile_map(a,initial)
            fig.colorbar(pic,ax=a,label="Variance reduction")
        title_frame=a.set_title("")
        writer=FFMpegWriter(fps=8,codec="libx264",extra_args=["-threads","1","-pix_fmt","yuv420p"])
        with writer.saving(fig,str(dest/name),dpi=88):
            for k in clock:
                if observed:
                    pic.set_sizes(200*rates[:,k]/max(rates.max(),1.e-30));clock_s=t[k]
                else:
                    frame=resolution[resolution[:,2]==k];pic.set_offsets(frame[:,:2]);pic.set_array(frame[:,3]);clock_s=k
                label="Fitted moment rate" if observed else "Point-source candidate fits"
                title_frame.set_text(f"{label}  |  {clock_s:g} s");writer.grab_frame()
        plt.close(fig)
        print(f"Wrote {name}",flush=True)
