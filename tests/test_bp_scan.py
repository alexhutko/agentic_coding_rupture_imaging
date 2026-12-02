"""Independent time-domain interpolation and an off-grid direct-P source test."""
import unittest

import numpy as np
from numba import set_num_threads
from obspy.taup import TauPyModel

from rupture.backprojection import bp, scan, finite_runs
from rupture.geometry import SPHERE


def reference_beams(data, shifts, weights, centers, half, root):
    """NumPy reference using np.interp on each trace's actual sample coordinates."""
    original_times = np.arange(data.shape[1])
    window_offsets = np.arange(-half, half + 1)
    targets = centers[:, None] + window_offsets
    rooted = np.sign(data) * np.abs(data)**(1/root)
    outputs = np.full((2, len(centers), len(shifts)), np.nan)
    for point, delays in enumerate(shifts):
        def interpolate(traces):
            return np.array([np.interp(targets + delay, original_times, row,
                                       left=np.nan, right=np.nan)
                             for row, delay in zip(traces, delays)])
        values = interpolate(data)
        valid = np.isfinite(values)
        present = np.sum(weights[:, None, None] * valid, axis=0)
        good = present >= 0.8 - 1e-12
        for i, traces in enumerate((values, interpolate(rooted))):
            stack = np.nansum(weights[:, None, None] * traces, axis=0)
            mean = np.divide(stack, present, out=np.zeros_like(stack), where=good)
            power = np.where(good, np.abs(mean)**(2 if i == 0 else 2*root), 0.0)
            count = good.sum(axis=1)
            outputs[i, :, point] = np.divide(power.sum(axis=1), count,
                out=np.full(len(centers), np.nan), where=count >= .8 * len(window_offsets))
    return outputs


class ScanTest(unittest.TestCase):
    def test_dense_patch_only(self):
        from rupture.bp_clusters import cluster_representatives
        # Five close stations straddle the date line. Six widely separated
        # receivers define the array scale and must survive independently.
        lon = np.array([179.96, -179.99, 179.98, -179.98, 179.97, 150.,120.,85.,50.,10.,-50.])
        lat = np.array([.01,-.01,.02,-.02,0.,10.,-12.,17.,-26.,32.,-5.])
        time = np.arange(0.,20.,.1)
        traces = np.tile(np.sin(time), (len(lat),1))
        traces[4] *= -1
        data = dict(lat=lat,lon=lon,ids=np.arange(len(lon)),cc=np.linspace(1,.5,len(lon)),
                    time=time,aligned=traces)
        keep, owner, radius = cluster_representatives(data,np.arange(len(lat)))
        np.testing.assert_equal(keep, [0,5,6,7,8,9,10])
        np.testing.assert_equal(owner[:5], 0)
        self.assertGreater(radius, 0.)
        strict, _, _ = cluster_representatives(data,np.arange(len(lat)), min_correlation=.8)
        self.assertIn(4, strict)


    def test_north_swath_hhz_and_federated_mirror(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from rupture.bp_inventory import survey_routes
        from rupture.acquire import FED, EIDA
        origin, end = "2011-03-11T00:00:00", "2011-03-11T01:00:00"
        stations = [("NW","HHZ",59.,-3.),("NE","BHZ",60.,4.),("EW","HHZ",0.,50.)]
        class Response:
            status_code = 200
            def __init__(self, lines):
                self.content = lines.encode()
                self.text = lines
        class Client:
            def request(self, url, params, **kwargs):
                if url==EIDA:
                    return Response("https://mirror.example/fdsnws/dataselect/1/query\n"
                                    +f"XX * * HHZ {origin} {end}\n")
                if url!=FED:
                    return Response("_GSN,XX,EW,,,,,,,,\n")
                if params["format"]=="text":
                    return Response("\n".join(f"XX|{sta}||{chan}|{la}|{lo}|0" for sta,chan,la,lo in stations))
                return Response("DATACENTER=example\nDATASELECTSERVICE=https://source.example/fdsnws/dataselect/1/query\n"
                                +"STATIONSERVICE=https://source.example/fdsnws/station/1/query\n"
                                +"\n".join(f"XX {sta} -- {chan} {origin} {end}" for sta,chan,la,lo in stations))
        with TemporaryDirectory() as root:
            path = Path(root)/'event'/'AZ000'/'vertical-30-90'
            event = dict(utc=origin,lon=0,lat=0)
            selection = survey_routes(Client(),event,'AZ000',path)
            self.assertEqual({r[2][1:4] for r in selection},{('NW','--','HHZ'),('NE','--','BHZ')})
            self.assertTrue(any("mirror" in r[0] for r in selection))
            global_array = survey_routes(Client(),event,'GSN',path)
            self.assertEqual({r[2][1] for r in global_array},{'EW'})

    def test_fractional_delays_gaps_and_threads(self):
        rng = np.random.default_rng(825)
        data = rng.normal(size=(5, 33)).astype(np.float32)
        data[0, 7:15] = np.nan
        data[3, 11:18] = np.nan
        data[4, :3] = np.nan
        centers = np.arange(0, 33, 2)
        shifts = np.array([[0, .35, -.6, 2., -1.5], [0]*5, [np.nan, 0, 1.2, -3.3, 0]])
        weights = np.array([.20, .21, .15, .19, .25])
        for root in (1., 2., 2.5):
            expected = reference_beams(data, shifts, weights, centers, 2, root)
            rooted = np.sign(data) * np.abs(data)**(1/root)
            for workers in (1, 4):
                set_num_threads(workers)
                actual = scan(data, rooted, shifts, weights, centers, 2, root, *finite_runs(data))
                np.testing.assert_allclose(actual, expected, atol=2e-7, rtol=1e-6, equal_nan=True)

    def test_worked_example(self):
        data = np.array([[0, 2, 4], [0, 2, 4]], dtype=np.float32)
        centers = np.array([1, 2])
        shifts = np.array([[.5, -.5], [0., 0.]])
        lin, nth = scan(data, np.sqrt(data), shifts, np.array([.5, .5]), centers, 0, 2., *finite_runs(data))
        # At sample 1 the two amplitudes are 3 and 1. Averaged then squared = 4.
        self.assertEqual(lin[0, 0], 4)
        self.assertAlmostEqual(nth[0, 0], ((np.sqrt(2) + 1) / 2)**4, places=6)
        self.assertEqual(lin[1, 1], 16)  # exactly at the last recorded sample
        self.assertTrue(np.isnan(lin[1, 0]))

    def test_off_grid_source_exact_taup_and_legacy_receiver_cut(self):
        event = dict(lat=0., lon=0., depth_km=18., mag=7.2)
        # Choose an off-grid source 38 km east and 22 km south of the hypocenter.
        bearing = np.degrees(np.arctan2(38, -22))
        source_lon, source_lat, _ = SPHERE.fwd(0, 0, bearing, 1000*np.hypot(38, 22))
        bearings = np.arange(0, 360, 24)
        radii_deg = np.linspace(41., 82., len(bearings))
        radii_deg[:2] = [22., 92.]
        lon, lat, _ = SPHERE.fwd(np.zeros(len(bearings)), np.zeros(len(bearings)), bearings,
                                  6371000*np.deg2rad(radii_deg))
        _, _, ray_km = SPHERE.inv(np.full(len(lat), source_lon), np.full(len(lat), source_lat), lon, lat)
        exact = TauPyModel("iasp91")
        def arrival(degrees):
            return exact.get_travel_times(18., degrees, phase_list=["P"])[0].time
        delays = np.array([arrival(np.rad2deg(m/6371000)) - arrival(d) for m,d in zip(ray_km, radii_deg)])
        time = np.arange(-55, 90, .1)
        tau = time[None, :] - 16 - delays[:, None]
        traces = np.cos(2*np.pi*.8*tau) * np.exp(-.5*(tau/.7)**2)
        data = dict(time=time, aligned=traces, ids=np.arange(len(lat)), lat=lat, lon=lon, cc=np.ones(len(lat)))
        out = bp(event, data, cpus=1, spacing=10)
        self.assertEqual(out['stations'].tolist(), list(range(2, len(bearings))))
        frame, north, east = np.unravel_index(np.nanargmax(out['images']), out['images'].shape)
        self.assertEqual(out['time'][frame], 16)
        self.assertLess(np.hypot(out['axis'][east]-38, out['axis'][north]+22), 10)
        data['aligned'][:] = np.nan
        with self.assertRaisesRegex(ValueError, 'coverage'):
            bp(event, data, cpus=1, spacing=10)
