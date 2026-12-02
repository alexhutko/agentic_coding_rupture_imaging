"""Observed P records, geographic source peaks and origin-time point-source resolution."""
from pathlib import Path

from matplotlib.collections import LineCollection
from matplotlib.ticker import FuncFormatter
import matplotlib.pyplot as plt
import numpy as np

from .backprojection import response_detail
from .data_figures import coastlines, title, wrap
from .diagnostics import footprint, tracks
from .figures import write
from .geometry import SPHERE, distance_deg


def local_coast(ax, event, extent):
    """Project the coastline into the same east/north coordinates as the source grid."""
    lines = []
    for line in coastlines():
        az, _, meters = SPHERE.inv(np.full(len(line), event['lon']), np.full(len(line), event['lat']),
                                   line[:,0], line[:,1])
        km = meters/1000
        coords = np.column_stack((km*np.sin(np.deg2rad(az)), km*np.cos(np.deg2rad(az))))
        nearby = km < 2*extent + 150
        for piece in np.split(coords, np.flatnonzero(np.diff(nearby))+1):
            if len(piece)>1 and np.linalg.norm(piece[0]) < 2*extent+150:
                lines.append(piece)
    ax.add_collection(LineCollection(lines, colors='.45', linewidths=.7, zorder=1))


def overview(event, data, result, dest):
    time, east, north, power = tracks(result)
    relative = power / np.max(power)
    strong = relative >= .15
    times = time[strong]
    step = np.diff(result['axis'])[0]
    # Frame the actual strong sources, with one cell of margin for a singleton.
    extent = max(step*2, max(np.abs(east[strong]).max(), np.abs(north[strong]).max())*1.15)
    coarse = result['arf'][np.argmin(np.abs(result['arf_time']))]
    widths = footprint(coarse, result['axis'])
    arf_extent = min(result['axis'][-1], max(3*step, 2*max(widths['east_width_km'], widths['north_width_km'])))
    detail_step = min(5., step/3)
    arf_axis = np.arange(-int(np.ceil(arf_extent/detail_step)), int(np.ceil(arf_extent/detail_step))+1)*detail_step
    arf = response_detail(event, data, result, arf_axis)
    normalized = arf / np.nanmax(arf)
    np.savez_compressed(Path(dest)/'array_response_detail.npz', east_north_km=arf_axis, relative_power=normalized)
    fig, axes = plt.subplots(2, 2, figsize=(10.4,8), layout='constrained')
    fig.suptitle(f"{title(event, 'bp')}\nN stations = {len(result['stations'])}", fontsize=14)
    ax, response = axes[0]
    local_coast(ax, event, extent)
    dots = ax.scatter(east[strong], north[strong], s=12+42*relative[strong], c=times,
                      vmin=times.min(), vmax=max(times.min()+1,times.max()), cmap='viridis', zorder=3)
    ax.scatter(0, 0, marker='*', s=120, edgecolor='black', facecolor='white', zorder=4, label='Epicenter')
    ax.set(xlim=(-extent,extent), ylim=(-extent,extent), aspect='equal', xlabel='East of epicenter (km)',
           ylabel='North of epicenter (km)', title='Location of peak BP beam power')
    ax.legend(frameon=False, fontsize=8)
    fig.colorbar(dots, ax=ax, label='Source time of peak (s)', shrink=.8)
    edge = arf_axis[-1]+detail_step/2
    pic = response.imshow(normalized, extent=(-edge,edge,-edge,edge), origin='lower',
                          interpolation='nearest', vmin=0, vmax=1, cmap='magma')
    response.contour(arf_axis, arf_axis, normalized, levels=[.1,.5], colors=['.8','white'], linewidths=[.6,1])
    response.plot(0,0,'+',color='cyan',ms=7)
    response.set(title='Response to a pulse at the epicenter', xlabel='East (km)', ylabel='North (km)')
    response.text(.02,.02, f'{detail_step:g} km grid · 10% and 50% contours', transform=response.transAxes,
                  color='white', fontsize=8, bbox=dict(facecolor='black',alpha=.6,pad=2))
    fig.colorbar(pic, ax=response, label='Relative BP beam power', shrink=.8)
    axes[1,0].plot(time,relative,color='.2',lw=1)
    axes[1,0].axhline(.15,ls='--',color='.5',lw=.8,label='15% map threshold')
    axes[1,0].set(xlim=(0,max(2,time.max())),ylim=(0,1.05),title='Peak BP beam power through time',
                  xlabel='Source time since origin (s)',ylabel='Fraction of event maximum')
    axes[1,0].legend(frameon=False,fontsize=8)
    radius = np.hypot(east[strong],north[strong])
    axes[1,1].scatter(times,radius,s=16,c=times,norm=dots.norm,cmap=dots.cmap)
    axes[1,1].set(xlim=(0,max(2,1.04*times.max())),ylim=(0,max(step,1.10*radius.max())),
                  xlabel='Source time since origin (s)',ylabel='Distance from epicenter (km)',
                  title='Migration of the strong BP peak')
    write(fig,Path(dest)/'rupture.png')


def records(event, data, result, dest):
    """Show station identities and distance, including the actual alignment interval."""
    idx = result['stations']
    degrees = distance_deg(event['lat'],event['lon'],data['lat'][idx],data['lon'][idx])
    order = np.argsort(degrees)
    idx = idx[order]
    time = data['time']
    end = 60 if event.get('reference')=='tohoku' else 30
    keep = (time>=-5.01)&(time<=end+.01)
    fig, axes = plt.subplots(1,3,figsize=(12,4.4),gridspec_kw=dict(width_ratios=[1,1,1.15]),layout='constrained')
    ticks = np.unique(np.rint(np.linspace(0,len(idx)-1,min(7,len(idx)))).astype(int))
    for ax, key, heading in zip(axes[:2], ('raw','aligned'), ('Before MCCC alignment','After MCCC alignment')):
        im = ax.imshow(data[key][idx][:,keep], origin='upper', aspect='auto', interpolation='nearest',
                       extent=(time[keep][0],time[keep][-1],len(idx)-.5,-.5), cmap='RdBu_r', vmin=-2, vmax=2)
        ax.set_yticks(ticks, [f"{'.'.join(i.split('.')[:2])}  {v:.1f}°" for i,v in
                                   zip(data['ids'][idx[ticks]],degrees[order][ticks])] if ax is axes[0] else [], fontsize=7)
        ax.axvline(0,color='.2',lw=.6)
        ax.set(title=heading,xlabel='Time relative to predicted P (s)')
    fig.colorbar(im, ax=axes[:2], location='bottom', shrink=.70, label='Trace amplitude / early-P RMS (dimensionless)')
    ax = axes[2]
    center = event['lon']
    for line in coastlines():
        x = wrap(line[:,0],center)
        for seg in np.split(np.column_stack((x,line[:,1])),np.where(abs(np.diff(x))>180)[0]+1):
            ax.plot(*seg.T,color='.65',lw=.55)
    ax.scatter(wrap(data['lon'][idx],center),data['lat'][idx],s=8,c='#136477',label='Stations')
    ax.scatter(center,event['lat'],marker='*',s=85,facecolor='#f0ae3d',edgecolor='black',label='Epicenter')
    ax.set(xlim=(center-180,center+180),ylim=(-90,90),aspect='equal',xlabel='Longitude (°)',ylabel='Latitude (°)',
           title='Array and epicenter')
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value,_:f'{(value+180)%360-180:.0f}'))
    ax.legend(loc='lower center',ncol=2,fontsize=7,frameon=False)
    fig.suptitle(f"{title(event, 'bp')}\nN stations = {len(idx)}",fontsize=13)
    write(fig,Path(dest)/'records.png')
