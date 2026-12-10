"""Response requests keep their own sizes, and POST times carry no trailing Z."""

import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from obspy import Stream, Trace, UTCDateTime
from obspy.core.inventory import Channel, Inventory, Network, Station
from obspy.core.inventory.response import Response

import bp_data
import download_queue
from federated import plain_times, splits

START = UTCDateTime(2020, 1, 1)
SCEDC = "https://service.scedc.caltech.edu"


def station_rows(n):
    return [("CI", f"S{i:03d}", "", "HHZ", START, START + 360) for i in range(n)]


def seismograms(codes):
    st = Stream([
        Trace(np.arange(361, dtype=np.int32),
              dict(network="CI", station=c, channel="HHZ", starttime=START, sampling_rate=1.0))
        for c in codes
    ])
    buf = BytesIO()
    st.write(buf, format="MSEED")
    return buf.getvalue()


def responses(codes):
    inv = Inventory(source="test", networks=[Network("CI", stations=[
        Station(c, 34.0, -118.0, 0.0, channels=[
            Channel("HHZ", "", 34.0, -118.0, 0.0, 0.0, start_date=UTCDateTime(2000, 1, 1),
                    response=Response.from_paz([0j], [-1 + 0j], 1.0))])
        for c in codes])])
    buf = BytesIO()
    inv.write(buf, format="STATIONXML")
    return buf.getvalue()


class Center:
    """Answers seismograms at any size, and responses up to ``limit`` stations."""

    def __init__(self, limit, silent=(), fail=()):
        self.limit, self.silent, self.fail = limit, set(silent), set(fail)
        self.run = type("Run", (), {})()
        self.waveforms, self.responses = [], []

    def fetch(self, url, *, body, kind):
        codes = [l.split()[1] for l in body.splitlines() if len(l.split()) == 6]
        if kind == "waveform":
            self.waveforms.append(len(codes))
            return seismograms([c for c in codes if c not in self.silent])
        self.responses.append(len(codes))
        if len(codes) > self.limit or self.fail & set(codes):
            raise OSError("service: SocketTimeoutError Timeout on reading data from socket")
        return responses(codes)


class ResponseRequests(unittest.TestCase):
    def fetch(self, center, rows, host=SCEDC):
        with TemporaryDirectory() as tmp:
            index, log = bp_data.fetch_once(host, rows, tmp, center)
            files = len(list(Path(tmp).glob("stations/*.xml")))
        return [line.split()[3] for line in index], files, log

    def test_scedc_responses_start_small_and_seismograms_are_asked_once(self):
        center = Center(limit=28)
        result, files, _ = self.fetch(center, station_rows(130))
        self.assertEqual(result, ["ok"] * 130)
        self.assertEqual(files, 130)
        self.assertEqual(center.waveforms, [130])
        self.assertEqual(sorted(center.responses), [10] + [20] * 6)

    def test_slow_center_is_learned_by_halving(self):
        center = Center(limit=28)
        result, _, _ = self.fetch(center, station_rows(100), "https://slow.invalid")
        self.assertEqual(result, ["ok"] * 100)
        self.assertEqual(center.waveforms, [100])
        self.assertEqual(center.run.response_sizes["slow.invalid"], 25)

    def test_responses_are_asked_only_for_complete_records(self):
        center = Center(limit=200, silent={"S001", "S002"})
        result, _, _ = self.fetch(center, station_rows(12), "https://fast.invalid")
        self.assertEqual(result.count("nodata"), 2)
        self.assertEqual(center.responses, [10])

    def test_one_failed_response_request_keeps_the_other_stations(self):
        center = Center(limit=200, fail={"S005"})
        result, files, log = self.fetch(center, station_rows(60))
        self.assertEqual(result.count("error"), 10)
        self.assertEqual(files, 50)
        self.assertFalse(bp_data.waveform_timeout(log))

    def test_response_timeouts_close_a_center_only_at_the_smallest_size(self):
        self.assertTrue(splits("station", 20))
        self.assertFalse(splits("station", download_queue.MIN_RESPONSE_ROWS))
        self.assertFalse(splits("waveform", 80))

    def test_times_are_sent_without_z(self):
        row = b"3G MAL30 -- HHZ 2018-09-28T09:52:16.710000Z 2018-09-28T09:53:16Z\nWZ Z1Z -- HHZ 2018-09-28T09:52:16 2018-09-28T09:53:16\n"
        self.assertEqual(
            plain_times(row),
            b"3G MAL30 -- HHZ 2018-09-28T09:52:16.710000 2018-09-28T09:53:16\nWZ Z1Z -- HHZ 2018-09-28T09:52:16 2018-09-28T09:53:16\n",
        )
        self.assertIsNone(plain_times(None))


if __name__ == "__main__":
    unittest.main()
