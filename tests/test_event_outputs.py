"""Keep catalog identities and the station roster consistent across names and reruns."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from rupture.catalog import event_dir, event_name, events
from rupture.data_figures import long_period, short_period
from rupture.products import install_products, link_overviews
from rupture.workflow import parser, resolve


class OutputTest(unittest.TestCase):
    def test_names_and_old_caches(self):
        catalog = events()
        self.assertEqual(len(catalog), len({row["event_name"] for row in catalog}))
        event = next(e for e in catalog if e["reference"] == "tohoku")
        full = "2011_03_11_M9.1_Tohoku_official20110311054624120_30"
        self.assertEqual(event_name(event), full)
        for name in ("tohoku", full, event["id"], event["aliases"].split("|")[0]):
            self.assertEqual(resolve(parser("bp").parse_args([name]))["id"], event["id"])
        custom = dict(id="custom_1",utc="2020-01-02T01:00:00+03:00",mag=7,title="M 7.0 - 28 km NNW of Hōnaunau, Hawaii")
        self.assertEqual(event_name(custom), "2020_01_01_M7.0_Honaunau_Hawaii_custom_1")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(event_dir(root, event), root / full)
            (root / event["id"]).mkdir()
            self.assertEqual(event_dir(root, event), root / event["id"])
            (root / full).mkdir()
            self.assertEqual(event_dir(root, event), root / full)

    def test_roster_roles_and_replacing_figures(self):
        event = dict(id="test",utc="2020-01-01T00:00:00Z",mag=7.2,lat=0,lon=179,title="Example")
        t = np.arange(-25.,50.)
        ids = np.array(["AA.S0..BHZ","AA.S1..BHZ","AA.S2..BHZ","AA.S3..BHZ"])
        data = dict(time=t, ids=ids, raw=np.tile(np.sin(.5*t),(4,1)),
                    aligned=np.tile(np.sin(.5*t+.1),(4,1)),lat=np.array([5.,6.,7.,8.]),
                    lon=np.array([-179.,179.5,-178.,177.]))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "result"
            for method in ("cs","cmt"):
                work = root / method
                figures = work / "figures"
                if method == "cs":
                    short_period(event,method,data,dict(stations=np.array([2,0]),
                                 heldout_station_indices=np.array([2])),figures)
                    expected = {ids[2]:"Also withheld for prediction check", ids[0]:"Imaged"}
                else:
                    waves=np.repeat(data["raw"][:,None,:],3,axis=1)
                    long_period(event,dict(data,observed=waves,predicted=.9*waves,
                                windows=np.ones((4,len(t)),bool),selection=np.array([False,True,False,False]),
                                holdout=np.array([False,False,False,True])),figures)
                    expected = dict(zip(ids,["Tensor fit","Model selection","Tensor fit","Held out"]))
                link_overviews(figures)
                for overview in ("records.png","rupture.png"):
                    (work / overview).write_text(method)
                install_products(work,output)
                with (output / "figures/stations.csv").open() as f:
                    actual={r["station"]:r["role"] for r in csv.DictReader(f)}
                self.assertEqual(actual,expected)
                for name in ("stations.png","waveforms.png"):
                    self.assertEqual((output / "figures" / name).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual((output / "figures/records.png").read_text(),method)
