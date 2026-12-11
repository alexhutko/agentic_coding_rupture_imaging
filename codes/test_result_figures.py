"""Regression checks for the published peak histories, snapshots and station counts."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import matplotlib.pyplot as plt
import numpy as np

import bp_metrics
import bp_plots
import bp_stack
from compare_earthscope import read_station_list


class ResultFigureTests(unittest.TestCase):
    def test_root_comparison_requires_the_amplitude_history(self):
        from resource_monitoring.bp_root_catalog import has_peak_amplitude_panel

        with TemporaryDirectory() as directory:
            path = Path(directory) / "roots.pdf"
            fig, axes = plt.subplots()
            try:
                axes.set_ylabel("Epicentral distance (km)")
                fig.savefig(path)
                self.assertFalse(has_peak_amplitude_panel(path))
                axes.set_ylabel("Relative peak amplitude")
                fig.savefig(path)
                self.assertTrue(has_peak_amplitude_panel(path))
            finally:
                plt.close(fig)

    def test_event_page_leads_with_integral_and_migration_once(self):
        from resource_monitoring.refresh_event_overview import lead_with_rupture_images

        previous = ("# Event\n\nMethods and credits.\n\n![Stations](Event_station_arrays.png)"
                    "\n\n![Earlier velocity caption](Event_rupture_velocity.png)\n")
        result = lead_with_rupture_images(previous, "Event")
        panels = [p for p in result.split("\n\n") if p.startswith("![")]
        self.assertEqual([p.split("](")[1].rstrip(")\n") for p in panels],
                         ["Event_time_integrated.png", "Event_rupture_velocity.png", "Event_station_arrays.png"])
        self.assertEqual(lead_with_rupture_images(result, "Event"), result)

    def test_wphase_coverage_without_station_fits(self):
        from publish_catalog_media import wphase_section

        wharton = wphase_section("2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20")
        self.assertIn("| +45 min | 49 | 33.1° | 8.56 | 8.6 | 87.0% | good |", wharton)
        self.assertIn("All three stations shown were accepted", wharton)
        self.assertIn("200–1000 s", wharton)
        self.assertIn("poorest, median and best", wharton)
        coverage = wphase_section("2004_12_26_M7.2_Sabang_Indonesia_usp000dbg6")
        self.assertIn("No waveform fit qualified", coverage)
        self.assertNotIn("poorest, median and best", coverage)

    def test_time_scale_and_caption_clear_the_velocity_legend(self):
        from matplotlib.cm import ScalarMappable
        from matplotlib.colors import to_hex
        from plot_paired_imaging import footer
        from source_time_colors import SOURCE_TIME

        self.assertEqual(to_hex(SOURCE_TIME(1.0)), "#7a0403")
        for size in [(9.0, 4.0), (6.4, 6.4)]:
            fig, ax = plt.subplots(figsize=size)
            fig.subplots_adjust(bottom=.13)
            cb = fig.colorbar(ScalarMappable(cmap=SOURCE_TIME), ax=ax,
                              orientation="horizontal", fraction=.05, pad=.12)
            cb.set_label("Time after origin (s)")
            label = footer(fig, "Locations from two or more arrays. " * 6, left_axis=ax)
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            self.assertLess(label.get_window_extent(renderer).y1,
                            cb.ax.get_tightbbox(renderer).y0)
            self.assertAlmostEqual(label.get_position()[0], ax.get_position().x0)
            plt.close(fig)

    def test_saved_maps_and_peak_histories_do_not_require_complete_fields(self):
        """Every source second remains in the tables; only selected seconds have maps."""
        seconds = np.arange(13.)
        rng = np.random.default_rng(27)
        lat, lon = np.array([31., 32., 33.]), np.array([103., 104.])
        y, x = np.repeat(lat, len(lon)), np.tile(lon, len(lat))
        fields = dict(tau=seconds, lat_vec=lat, lon_vec=lon)
        peaks = {}
        for key in ("lin", "root", "arf_lin", "arf_root"):
            fields[key] = rng.random((len(y), len(seconds)), dtype=np.float32)
            peaks[key] = bp_metrics.peaks(fields[key], seconds, y, x)
        small = bp_plots.static_maps(fields, {"peak_fraction":.05, "t_avg":2.}, peaks)
        self.assertFalse(set(small).intersection(peaks))
        idx = small["snapshot_indices"]
        self.assertLessEqual(len(idx), 6)
        for key, indices in [("root", idx), ("arf_root", small["arf_snapshot_indices"])]:
            np.testing.assert_array_equal(small["snap_"+key].reshape(len(indices), -1).T,
                                          fields[key][:,indices])
            self.assertIn(np.argmax(peaks[key]["pow"]), indices)
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            ev = {"place":"Wenchuan, China"}
            res = {"name":"EU", "npz":str(folder/"plot_EU.npz")}
            np.savez(res["npz"], **small, tau=seconds, lat_vec=lat, lon_vec=lon)
            bp_metrics.export_peak_histories(folder, ev, res)
            path = folder/bp_metrics.peak_filename(ev, "EU", "root")
            recovered = path.read_bytes()
            bp_metrics.write_peak_history(folder, ev, "EU", "root", peaks["root"], peaks["arf_root"])
            self.assertEqual(recovered, path.read_bytes())
            with bp_stack.array_products(folder, "EU") as saved:
                np.testing.assert_array_equal(saved["glat"], y)
                np.testing.assert_array_equal(saved["glon"], x)

    def test_six_native_power_columns_and_grid_coverage(self):
        with TemporaryDirectory() as temp:
            ev = {"place": "Wenchuan, China"}
            path = Path(temp)
            # Row 0 lies beyond the common direct-P branch. The maximum
            # there cannot enter the file or depress its spatial median.
            grid = np.array([[90., 99., 99.], [3., 7., 0.], [1., 9., 0.]])
            tau = np.array([-1., 0., 1.])
            field = dict(root=grid, lin=grid*2, arf_root=grid*.25, arf_lin=grid*.5,
                         tau=tau, glat=np.array([2., 32., 33.]), glon=np.array([3., 103., 104.]),
                         direct_p=np.array([False, True, True]))
            np.savez(path / "cube.npz", **field)
            bp_metrics.export_peak_histories(path, ev, dict(name="EU", npz="cube.npz"))
            for stack, factor in (("root", 1), ("lin", 2)):
                file = path / bp_metrics.peak_filename(ev, "EU", stack)
                self.assertEqual(file.read_text().splitlines()[0].split(),
                                 "Time Lat Lon DataPeak DataMedian ARFPeak".split())
                rows = np.loadtxt(file, skiprows=1)
                np.testing.assert_array_equal(rows[:, 0], tau)
                np.testing.assert_array_equal(rows[:2, 1:3], [[32., 103.], [33., 104.]])
                np.testing.assert_allclose(rows[:2, 3:], np.array([[3., 2., .75], [9., 8., 2.25]])*factor)
                self.assertTrue(np.isnan(rows[-1, 1:3]).all())

    def test_snapshots_include_global_peak_and_only_local_maxima(self):
        seconds = np.arange(-2, 14)
        curve = [50, 8, 1, 7, 7, 4, 5, 4, 2, 1, 6, 9, 1, 0, 0, .5]
        selected = bp_plots.snapshot_indices(seconds, curve, fraction=.05, separation_s=1)
        self.assertEqual(selected.tolist(), [0, 3, 6, 11])
        best = bp_plots.snapshot_indices(seconds, curve, limit=1)
        self.assertEqual(best.tolist(), [0])
        self.assertEqual(bp_plots.snapshot_indices([0, 1, 2], [0, 1, 3]).tolist(), [2])
        self.assertFalse(len(bp_plots.snapshot_indices([0, 1], [0, 0])))

    def test_old_compact_maps_keep_their_true_times(self):
        # The old snapshot at 4 s has a different source position from the
        # synthetic maximum at 0 s. Neither map can stand in for the one at 8 s.
        with TemporaryDirectory() as temp:
            t = np.arange(12.)
            cube = np.zeros((4, len(t)))
            cube[0, 0], cube[1, 4], cube[2, 8] = 9., 3., 6.
            path = Path(temp) / "cube_TEST.npz"
            np.savez(path, arf_root=cube)
            compact = dict(tau=t, lat_vec=[10, 11], lon_vec=[90, 91],
                           peak_arf_root=cube.max(axis=0), snapshot_indices=[4],
                           snap_arf_root=[cube[:, 4].reshape(2, 2)],
                           arf_peak_map=cube[:, 0].reshape(2, 2))
            idx, maps = bp_plots.response_snapshots(compact, dict(npz=path, name="TEST"),
                                                   dict(peak_fraction=.05, t_avg=4.))
            self.assertEqual(idx.tolist(), [0, 4, 8])
            np.testing.assert_array_equal(np.array(maps).reshape(3, 4), cube[:, idx].T)

    def test_each_mapped_pulse_has_a_boxed_time_even_if_weak(self):
        m = dict(track_time=[7, 8, 9, 89], track_pow=[.8, 1, .7, .055],
                 track_lon=[103, 103.1, 103.2, 104], track_lat=[31, 31.1, 31.2, 32])
        fig, ax = plt.subplots()
        ax.set(xlim=(102, 105), ylim=(30, 33))
        points = bp_plots.draw_track(ax, m, {"t_end": 150})
        self.assertEqual(len(points.get_offsets()), 2)
        self.assertEqual({artist.get_text() for artist in ax.texts}, {"8 s", "89 s"})
        self.assertTrue(all(a.get_bbox_patch() is not None for a in ax.texts))
        plt.close(fig)

    def test_radial_and_backward_free_intercepts(self):
        t = np.arange(8., 20.)
        radial = 4 + 3*t
        radial[t <= 10] = 200
        m = dict(resolved=True, track_time=t, track_pow=np.ones_like(t),
                 track_dist=radial, track_s=-(8 + 2*t), l_minus=40., length=90.)
        fit = bp_metrics.migration_fit(m, "radial")
        self.assertEqual((fit["speed"], fit["intercept"], fit["start"]), (3., 4., 11.))
        back = bp_metrics.migration_fit(m, "backward")
        self.assertEqual((back["speed"], back["intercept"], back["end"]), (2., 8., 16.))
        self.assertIsNone(bp_metrics.migration_fit(dict(m, resolved=False), "radial"))

    def test_count_station_ids_independently_of_success_finding_coordinates(self):
        with TemporaryDirectory() as td:
            p = Path(td) / "BP_NA_2026.11.30.03.07_stations.txt"
            p.write_text("DATACENTER=IRISDMC\nDATASELECTSERVICE=https://service.earthscope.org/fdsnws/dataselect/1/\n"
                         "IU MAJO 00 BHZ 2026-11-30T02:00:00 2026-11-30T04:00:00\n"
                         "IU MAJO 10 HHZ 2026-11-30T02:00:00 2026-11-30T04:00:00\n"
                         "CU ABC -- BHZ 2026-11-30T02:00:00 2026-11-30T04:00:00\n")
            p.with_suffix(".coordinates.tsv").write_text("network\tstation\tlatitude\tlongitude\nIU\tMAJO\t36.5\t138.2\n")
            stations = read_station_list(p)
            self.assertEqual(set(stations), {"IU.MAJO", "CU.ABC"})
            self.assertEqual(stations["IU.MAJO"], (36.5, 138.2))
            self.assertTrue(np.isnan(stations["CU.ABC"]).all())
