"""Time the public Palu and Tohoku BP scans and a NumPy implementation on the same points.

Run python -m validation.bp_scan_timing --output DIRECTORY on a host with the
staged reference arrays. Initialization is excluded from the three timed runs.
The full-geometry comparison deliberately keeps every eligible station.
"""
import argparse
import csv
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

import numpy as np
from numba import set_num_threads

from rupture import backprojection as model
from rupture.catalog import events
from rupture.geometry import travel_shifts
from rupture.quality import RATE
from rupture.workflow import load_array


def numpy_scan(traces, rooted, shifts, weights, centers, half):
    """Second-root and linear power, vectorized over stations and source samples at each point."""
    first = centers[0] - half
    source = np.arange(first, centers[-1] + half + 1)
    windows = centers[:, None] - first + np.arange(-half, half+1)
    stations = np.arange(len(weights))[:, None]
    outputs = np.empty((2, len(centers), len(shifts)))
    for point, delay in enumerate(shifts):
        at = source + delay[:, None]
        available = np.isfinite(at) & (at >= 0) & (at <= traces.shape[1]-1)
        sample = np.clip(np.nan_to_num(at), 0, traces.shape[1]-1)
        left = np.floor(sample).astype(int)
        right = np.ceil(sample).astype(int)
        part = sample - left
        available &= np.isfinite(traces[stations, left]) & np.isfinite(traces[stations, right])
        present = np.sum(weights[:, None]*available, axis=0)
        for k, raw in enumerate((traces, rooted)):
            values = (1-part)*raw[stations, left] + part*raw[stations, right]
            stack = np.sum(weights[:, None]*np.where(available, values, 0.), axis=0)
            mean = np.divide(stack, present, out=np.full_like(stack, np.nan), where=present >= .8-1e-12)
            power = (mean**(2 if k == 0 else 4))[windows]
            count = np.isfinite(power).sum(axis=1)
            outputs[k,:,point] = np.divide(np.nansum(power,axis=1), count, out=np.full(len(count), np.nan),
                                           where=count >= .8*windows.shape[1])
    return outputs


def profile(folder):
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in ('palu', 'tohoku'):
        event = next(e for e in events() if e['reference'] == name)
        data, _, _ = load_array(event)
        for cpus in (1, 4):
            calls = []
            compiled = model.scan
            def timed(*args):
                start = perf_counter()
                ans = compiled(*args)
                calls.append(perf_counter()-start)
                return ans
            with patch.object(model, 'scan', timed):
                for repeat in range(4):
                    calls.clear()
                    start = perf_counter()
                    out = model.bp(event, data, cpus=cpus, thin_clusters=False)
                    wall = perf_counter()-start
                    if repeat:
                        rows.append([name,cpus,repeat,len(out['stations']),len(out['axis'])**2,len(out['time']),*calls,wall])
        ix = out['stations']
        coords = np.linspace(0, out['lat'].size-1, 32).round().astype(int)
        shifts = travel_shifts(event, out['lat'].ravel()[coords], out['lon'].ravel()[coords],
                               data['lat'][ix], data['lon'][ix]) * RATE
        traces = np.ascontiguousarray(data['aligned'][ix], dtype=np.float32)
        rooted = np.sign(traces)*np.sqrt(np.abs(traces))
        centers = np.rint((out['time']-data['time'][0])*RATE).astype(np.int64)
        runs = model.finite_runs(traces)
        set_num_threads(1)
        samples = []
        for rep in range(4):
            start = perf_counter()
            opt = compiled(traces, rooted, shifts, out['weights'], centers, 25, 2., *runs)
            intermediate = perf_counter()
            vec = numpy_scan(traces, rooted, shifts, out['weights'], centers, 25)
            end = perf_counter()
            np.testing.assert_allclose(opt, vec, atol=2e-7, rtol=1.e-5, equal_nan=True)
            if rep:
                samples.append([name, rep, len(coords), intermediate-start, end-intermediate])
        write(folder/(name+'-numpy.csv'), ['event','repeat','grid_points','compiled_s','numpy_s'], samples)
    write(folder/'bp-scan-runs.csv',['event','cpus','repeat','stations','grid_points','frames','waveform_s','point_source_s','bp_s'], rows)


def write(path, header, rows):
    with path.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    profile(parser.parse_args().output)
