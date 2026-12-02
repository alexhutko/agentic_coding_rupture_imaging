"""Reproduce the Sumatra European-array thinning experiment and its station map.

Run python -m validation.bp_sumatra --output DIRECTORY with the staged EU array.
The comparison fixes the direct-P aperture, observations, weights of unthinned
locations, corrections, source grid, passband and output windows. The no-thinning
control contains every QC-passed station in the 30°–90° aperture.
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from rupture.backprojection import bp, response_detail
from rupture.catalog import events
from rupture.data_figures import coastlines
from rupture.diagnostics import tracks, footprint
from rupture.workflow import load_array


def italy(lat, lon):
    """Display window for the Northern Apennines. It does not enter station selection."""
    return (lat>43.3)&(lat<45.2)&(lon>9.7)&(lon<12.4)


def selection_map(data, full, selected, dest):
    fig, axes = plt.subplots(1, 3, figsize=(12.1, 4.4), layout='constrained',
                             gridspec_kw=dict(width_ratios=[1.35,1,1]))
    fig.suptitle('2004 Sumatra–Andaman earthquake · European direct-P array', fontsize=14)
    all_ix, selected_ix = full['stations'], selected['stations']
    lat, lon = data['lat'], data['lon']
    removed = np.setdiff1d(all_ix, selected_ix)
    for i, ax in enumerate(axes):
        for line in coastlines():
            ax.plot(line[:,0], line[:,1], color='.65', lw=.7, zorder=0)
        if i:
            ax.set(xlim=(9.7,12.4),ylim=(43.3,45.2),aspect=1/np.cos(np.deg2rad(44.3)))
        else:
            ax.set(xlim=(lon[all_ix].min()-2,lon[all_ix].max()+2),
                   ylim=(lat[all_ix].min()-2,lat[all_ix].max()+2),aspect=1/np.cos(np.deg2rad(51)))
        if i!=1:
            ax.scatter(lon[removed],lat[removed],marker='x',color='#ad4629',lw=.95,s=28,label='Omitted')
        kept = all_ix if i==1 else selected_ix
        ax.scatter(lon[kept],lat[kept],color='#155568',s=17,label='Retained')
        ax.grid(color='.90',lw=.5,zorder=0)
        ax.set(xlabel='Longitude (°E)',ylabel='Latitude (°N)')
    from matplotlib.patches import Rectangle
    axes[0].add_patch(Rectangle((9.7,43.3),2.7,1.9,edgecolor='black',facecolor='none',lw=1))
    axes[0].set_title(f'Europe · {len(selected_ix)} of {len(all_ix)} retained',fontsize=11)
    axes[0].legend(loc='upper right',fontsize=8,frameon=False)
    for ax,ix,stage in [(axes[1],all_ix,'before'),(axes[2],selected_ix,'after')]:
        ax.set_title(f'Northern Italy, {stage} · N = {italy(lat[ix],lon[ix]).sum()}',fontsize=11)
    fig.savefig(dest,dpi=150)
    plt.close(fig)


def run(dest, cpus):
    dest.mkdir(parents=True,exist_ok=True)
    event = next(e for e in events() if e['reference']=='sumatra-2004')
    data, _, _ = load_array(event,'EU')
    full = bp(event,data,cpus=cpus,thin_clusters=False)
    time,east,north,power = tracks(full)
    bright = power >= .15*np.nanmax(power)
    axis = np.arange(-180.,181.,5.)
    xx,yy = np.meshgrid(axis,axis)
    rows = []
    for name, frac, pair in [('full',0,None),('selected',.35,None),('strict',.35,.8),
                             ('intermediate',.35,.65),('looser',.35,.5),('wider',.45,.65)]:
        result = full if name=='full' else bp(event,data,cpus=cpus,density_fraction=frac,min_pair_correlation=pair)
        trial_time,x,y,p = tracks(result)
        np.testing.assert_equal(time,trial_time)
        err = np.hypot(x-east,y-north)[bright]
        arf = response_detail(event,data,result,axis)
        arf /= np.nanmax(arf)
        widths = footprint(arf,axis)
        ids = result['stations']
        peak = np.argmax(p)
        rows.append(dict(selection=name,density_fraction=frac,min_onset_correlation=pair,stations=len(ids),
            northern_italy=int(italy(data['lat'][ids],data['lon'][ids]).sum()),peak_s=time[peak],
            peak_east_km=x[peak],peak_north_km=y[peak],control_bright_frames=int(bright.sum()),
            same_grid_peak=int(sum(err==0)),median_separation_km=round(np.median(err),1),
            p90_separation_km=round(np.percentile(err,90),1),max_separation_km=round(err.max(),1),
            envelope_correlation=round(np.corrcoef(power,p)[0,1],4),
            arf_east_width_km=widths['east_width_km'],arf_north_width_km=widths['north_width_km'],
            max_arf_beyond_80km=round(float(np.nanmax(arf[np.hypot(xx,yy)>=80])),3)))
        if name=='selected':
            selection_map(data,full,result,dest/'sumatra-eu-clusters.png')
    with (dest/'sumatra-eu-clusters.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--cpus',type=int,default=1)
    args=parser.parse_args()
    run(args.output,args.cpus)
