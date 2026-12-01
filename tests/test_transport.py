"""Check request limits and silent blocking without sending a network request."""
from io import BytesIO
from pathlib import Path
import json
import numpy as np
from obspy import Stream, Trace, UTCDateTime
import tempfile
import unittest
from unittest.mock import patch

from requests import Response
from rupture import transport as t


def reply(status=200, content=b"test", **headers):
    r = Response()
    r.status_code, r._content = status, content
    r._content_consumed = True
    r.headers.update(headers)
    r.url = "https://test.invalid/query"
    return r


class RequestsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.downloader = t.Downloader(Path(temporary.name))
        self.pause = patch.object(t.time, "sleep")
        self.sleep = self.pause.start()
        self.addCleanup(self.pause.stop)

    def test_bulk_limits_and_delays(self):
        for kind in ("stationxml", "waveform"):
            with self.subTest(kind=kind), patch.object(self.downloader.session, "request") as req:
                req.return_value = reply(content=b"<Root><Station><Channel/></Station></Root>" if kind == "stationxml" else b"trace")
                rows = [("IU","MAJO","00","BHZ",str(i),str(i+1)) for i in range(401)]
                batches = list(self.downloader.bulk("https://test.invalid/", rows, kind=kind))
                self.assertEqual([len(x[0]) for x in batches], [200, 200, 1])
                self.assertEqual([len(c.kwargs["data"].splitlines()) for c in req.call_args_list], [200,200,1])
                self.assertTrue(all(c.args == (0.05,) for c in self.sleep.call_args_list))
                self.assertEqual(self.sleep.call_count,3)
                self.sleep.reset_mock()

    def control_response(self,npts=2400):
        tr=Trace(np.arange(npts,dtype=np.int32),dict(network="IU",station="MAJO",location="00",
                 channel="BHZ",sampling_rate=40.,starttime=UTCDateTime(t.CONTROL["starttime"])+.019538))
        f=BytesIO();Stream([tr]).write(f,format="MSEED");return reply(content=f.getvalue())

    def test_only_empty_control_starts_330_seconds(self):
        url=t.EARTHSCOPE+"station/1/query"
        for empty in (reply(content=b""),reply(204,b""),reply(404,b"No data matched request"),
                      reply(content=b"<FDSNStationXML/>")):
            with self.subTest(status=empty.status_code), patch.object(self.downloader.session,"request") as network:
                network.side_effect=[empty,self.control_response(npts=2)]
                self.assertIs(self.downloader.request(url,kind="stationxml"),empty)
                self.assertEqual(network.call_count,2)
                self.assertEqual(network.call_args.kwargs["params"],t.CONTROL)
                self.assertFalse((self.downloader.directory/"cooldowns.json").exists())
        with patch.object(t.time,"time",return_value=1000),patch.object(self.downloader.session,"request") as network:
            network.side_effect=[reply(204,b""),reply(204,b"")]
            with self.assertRaises(t.RetryLater):self.downloader.request(url,kind="stationxml")
            self.assertEqual(network.call_count,2)
        other=t.Downloader(self.downloader.directory)
        with patch.object(t.time,"time",return_value=1329),patch.object(other.session,"request") as network:
            with self.assertRaises(t.RetryLater):other.request(url)
            network.assert_not_called()
        with patch.object(t.time,"time",return_value=1330),patch.object(other.session,"request") as network:
            network.side_effect=[self.control_response(),reply(content=b"data")]
            self.assertEqual(other.request(url).content,b"data")
            self.assertEqual(network.call_count,2)

    def test_explicit_retry_after_and_indeterminate_control(self):
        url=t.EARTHSCOPE+"station/1/query"
        with patch.object(t.time,"time",return_value=1000),patch.object(self.downloader.session,"request") as network:
            network.return_value=reply(429,b"",**{"Retry-After":"12"})
            with self.assertRaises(t.RetryLater):self.downloader.request(url)
            sched=json.loads((self.downloader.directory/"cooldowns.json").read_text())
            self.assertEqual(sched["earthscope"]["until"],1012)
            network.assert_called_once()
        with patch.object(t.time,"time",return_value=1013),patch.object(self.downloader.session,"request") as network:
            network.return_value=reply(content=b"a nonempty response without waveform data")
            with self.assertRaises(t.RetryLater):self.downloader.request(url)
            self.assertEqual(json.loads((self.downloader.directory/"cooldowns.json").read_text()),sched)

    def test_redirect_has_its_own_pause(self):
        with patch.object(self.downloader.session,"request",side_effect=[reply(307,Location="https://mirror.invalid/"),reply()]):
            self.downloader.request("https://test.invalid/query")
        self.assertEqual(self.sleep.call_count,2)


if __name__ == "__main__":
    unittest.main()
