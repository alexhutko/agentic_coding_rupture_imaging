"""Compare the Palu and Tohoku regional BP peak tracks against EarthScope.

Run from the checkout with python -m validation.bp_reference --output DIRECTORY.
Use staged public SAC examples and the EarthScope source tables listed in
validation/earthscope-bp-peaks.csv. Requires NumPy, SciPy, ObsPy and Numba.
All smoothing experiments use fixed-roster, fixed-lag traces within each event.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from obspy import UTCDateTime
from scipy.ndimage import convolve1d

from rupture.backprojection import bp, finite_runs, scan
from rupture.catalog import events
from rupture.geometry import distance_deg, travel_shifts
from rupture.quality import BP_BAND, RATE, prepare, sac_records
from rupture.transport import Downloader, data_root
from rupture.acquire import atomic_bytes
from rupture.workflow import example_dir


def common_arrays(event):
    """Refilter original SACs. Match stations by NSLC and hold their corrections fixed."""
    arrays = []
    for band in (BP_BAND, (.25, 1.)):
        data, _ = prepare(event, sac_records(example_dir(event['reference'])), imaging_band=band)
        arrays.append(data)
    ids = sorted(set(arrays[0]['ids']).intersection(arrays[1]['ids']))
    lags = dict(zip(arrays[0]['ids'], arrays[0]['lag']))
    for data in arrays:
        index = [np.flatnonzero(data['ids'] == code)[0] for code in ids]
        for key in ('raw', 'cc', 'lat', 'lon', 'ids'):
            data[key] = data[key][index]
        data['aligned'] = np.array([np.interp(data['time'] + lags[code], data['time'], trace,
            left=np.nan, right=np.nan) for code, trace in zip(ids, data['raw'])], dtype=np.float32)
    return arrays


def smoothed_power(event, data, result, window, chunk=64):
    """Test the two Hann windows in the public EarthScope Python implementation.

    For N=2 the reconstructed amplitude at one sample is the square of the
    averaged signed roots. Recover it from instantaneous power by square root.
    Smooth that amplitude at each grid point, first over 5 s and then over the
    chosen window, before squaring and taking any geographic maxima. Work on
    64 grid points at a time. The gap policy and other processing remain local.
    """
    span = 5 + window
    times = np.arange(-span * RATE, result['time'][-1]*RATE + span*RATE + 1, dtype=int)
    centers = np.rint(-data['time'][0] * RATE).astype(int) + times
    shifts = np.ascontiguousarray(travel_shifts(event, result['lat'], result['lon'],
                                               data['lat'], data['lon']) * RATE)
    raw = data['aligned']
    rooted = np.sign(raw) * np.sqrt(np.abs(raw))
    runs = finite_runs(raw)
    output = np.empty((len(result['time']), len(shifts)), np.float32)
    frames = np.rint(result['time'] * RATE).astype(int) - times[0]
    for start in range(0, len(shifts), chunk):
        block = shifts[start:start + chunk]
        _, power = scan(raw, rooted, block, result['weights'], centers, 0, 2., *runs)
        beam = np.sqrt(power)
        for seconds in (5, window):
            hann = np.hanning(int(RATE * seconds) + 1)
            hann /= hann.sum()
            valid = np.isfinite(beam)
            coverage = convolve1d(valid.astype(float), hann, axis=0, mode='constant')
            weighted = convolve1d(np.where(valid, beam, 0.), hann, axis=0, mode='constant')
            beam = np.divide(weighted, coverage, out=np.full_like(weighted, np.nan), where=coverage >= .8)
        output[:, start:start + len(block)] = beam[frames]**2
    return output.reshape(result['images'].shape)


def extract_track(images, result):
    peaks = np.nan_to_num(images, nan=-np.inf).reshape(len(images), -1).argmax(axis=1)
    north, east = np.unravel_index(peaks, result['lat'].shape)
    power = images[np.arange(len(images)), north, east]
    return result['lat'][north,east], result['lon'][north,east], power / np.nanmax(power)



def archive_files(event, network):
    """Fetch the cited peak table and origin metadata once through the paced client."""
    folder = data_root()/'sources'/'earthscope-bp-products'/event['reference']
    folder.mkdir(parents=True, exist_ok=True)
    index = Path(__file__).with_name('earthscope-bp-peaks.csv')
    with index.open() as f:
        row = next(r for r in csv.DictReader(f) if event['id'] in r['event_name'] and r['array']==network)
    url = row['source']
    name = url.split('?')[0].rsplit('/',1)[1]
    for target, address in [(folder/name, url), (folder/'meta_data.json', url.rsplit('/',1)[0]+'/meta_data.json')]:
        if not target.exists():
            response = Downloader().request(address)
            response.raise_for_status()
            atomic_bytes(target,response.content)
    return folder/name, folder/'meta_data.json'


def compare(output, cpus):
    summaries, tracks = [], []
    for name, network in [('palu','AU'), ('tohoku','NA')]:
        event = next(e for e in events() if e['reference'] == name)
        reference, meta_file = archive_files(event,network)
        archive = np.loadtxt(reference, skiprows=1)
        metadata = json.loads(meta_file.read_text())['BackProjection']['Event']
        offset = UTCDateTime(event['utc']) - UTCDateTime(metadata['Time'])
        positive = archive[:,0] >= 0
        archive_peak = archive[positive][np.argmax(archive[positive,3])]
        for i, data in enumerate(common_arrays(event)):
            result = bp(event, data, cpus=cpus, thin_clusters=False)
            windows = [0] if i == 0 else ([0, 10] if name == 'palu' else [0, 20, 30])
            for window in windows:
                images = smoothed_power(event, data, result, window) if window else result['images']
                lat, lon, power = extract_track(images, result)
                time = result['time']
                # Each local frame is paired with the closest archived UTC frame,
                # within half an archive sample. Never interpolate peak locations.
                target = time + offset
                ix = np.abs(target[:,None] - archive[:,0]).argmin(axis=1)
                row = archive[ix]
                there = np.abs(row[:,0] - target) <= .50001
                ref = row[:,3] / archive_peak[3]
                km = 6371 * np.deg2rad(distance_deg(lat, lon, row[:,1], row[:,2]))
                bright = there & (power >= .15) & (ref >= .15)
                peak = np.nanargmax(power)
                separation = 6371 * np.deg2rad(distance_deg(lat[peak], lon[peak], archive_peak[1], archive_peak[2]))
                low, high = data['imaging_band']
                common = dict(event=name, array=network, stations=len(data['ids']), band_hz=f'{low:g}-{high:g}',
                              hann_s=window)
                summaries.append(dict(**common, origin_offset_s=round(offset,3), local_peak_s=time[peak],
                    local_lat=round(lat[peak],5), local_lon=round(lon[peak],5), archive_peak_s=archive_peak[0],
                    peak_utc_difference_s=round(target[peak]-archive_peak[0],3),
                    peak_separation_km=round(separation,1), joint_bright_frames=int(bright.sum()),
                    median_separation_km=round(np.median(km[bright]),1) if bright.any() else None,
                    p90_separation_km=round(np.percentile(km[bright],90),1) if bright.any() else None))
                for j in np.flatnonzero(there):
                    tracks.append(dict(**common, local_s=time[j], archive_s=row[j,0],
                        local_lat=round(lat[j],5), local_lon=round(lon[j],5), archive_lat=row[j,1],
                        archive_lon=row[j,2], local_relative=round(power[j].item(),5),
                        archive_relative=round(ref[j],5), separation_km=round(km[j],1), both_bright=int(bright[j])))
    output.mkdir(exist_ok=True, parents=True)
    for name, rows in [('bp-reference-summary', summaries), ('bp-reference-tracks', tracks)]:
        with (output/(name+'.csv')).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--cpus', type=int, default=1)
    args = parser.parse_args()
    compare(args.output, args.cpus)
