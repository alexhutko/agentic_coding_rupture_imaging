"""Test first-motion polarity of rejected GSN records against nearby accepted rays.

Run for the staged Tohoku GSN pilot. The initial signed correlation is measured
at bounded lags. A second time window at the same lag supplies a held-out check.
The output reports evidence for possible relative sign changes, preserving all
original waveforms. An instrument polarity change requires independent evidence.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from obspy import UTCDateTime

from rupture.acquire import records
from rupture.catalog import events, event_dir
from rupture.geometry import distance_deg, p_time
from rupture.quality import filtered
from rupture.transport import data_root
from rupture.workflow import load_array


def correlation(a,b):
    common = np.isfinite(a) & np.isfinite(b)
    if common.sum() < .9*len(a):
        return np.nan
    a, b = a[common]-a[common].mean(), b[common]-b[common].mean()
    scale = np.linalg.norm(a)*np.linalg.norm(b)
    return float(np.dot(a,b)/scale) if scale > 0 else np.nan


def inspect(dest):
    event = next(e for e in events() if e['reference']=='tohoku')
    data, cache, _ = load_array(event,'GSN')
    rejected = {r['id'] for r in json.loads((cache/'qc.json').read_text()) if r.get('reason')=='incoherent/poorly constrained MCCC'}
    source = event_dir(data_root()/'fdsn',event)/'GSN'/'vertical-30-90'
    time = data['time']
    early = (time >= 0) & (time < 14)
    later = (time >= 14) & (time < 28)
    rows = []
    for tr,lat,lon in records(source,low_frequency=True):
        if tr.id not in rejected:
            continue
        arrival = p_time(event['depth_km'],distance_deg(event['lat'],event['lon'],lat,lon))
        sample_times = tr.times() + float(tr.stats.starttime-UTCDateTime(event['utc']))-arrival
        if sample_times[0]>-4 or sample_times[-1]<32:
            continue
        x = filtered(tr,(.05,.25))
        # Choose nearby stations before inspecting signs or amplitudes.
        neighbors = np.argsort(distance_deg(lat,lon,data['lat'],data['lon']))[:6]
        for station in neighbors:
            reference = data['aligned'][station]
            lags = np.arange(-30,31)/10.
            correlations = np.array([correlation(np.interp(time[early]+lag,sample_times,x),reference[early]) for lag in lags])
            if not np.isfinite(correlations).any():
                continue
            best = np.nanargmax(np.abs(correlations))
            lag = lags[best]
            verify = correlation(np.interp(time[later]+lag,sample_times,x),reference[later])
            rows.append(dict(candidate=tr.id,reference=data['ids'][station],lag_s=lag,
                             signed_cc_0_14s=round(correlations[best],3),signed_cc_14_28s=round(verify,3),
                             consistent_negative=int(correlations[best]<=-.8 and verify<=-.65),
                             consistent_positive=int(correlations[best]>=.8 and verify>=.65)))
        rejected.discard(tr.id)
    if not rows:
        raise ValueError('No rejected GSN records had both first-P windows')
    with dest.open('w',newline='') as handle:
        w=csv.DictWriter(handle,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    inspect(parser.parse_args().output)
