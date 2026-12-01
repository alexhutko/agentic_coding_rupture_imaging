"""Check request limits and silent blocking without sending a network request."""
from pathlib import Path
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

    def test_empty_and_server_backoff_persist_across_clients(self):
        for response, delay in [(reply(content=b""),330), (reply(204,b""),330),
                                (reply(404,b"No data matched request"),330),
                                (reply(429,b"",**{"Retry-After":"810"}),810)]:
            with self.subTest(status=response.status_code):
                url=t.EARTHSCOPE+"dataselect/1/query"
                with patch.object(t.time,"time",return_value=1000), patch.object(self.downloader.session,"request",return_value=response):
                    with self.assertRaises(t.RetryLater):
                        self.downloader.request(url)
                other=t.Downloader(self.downloader.directory)
                with patch.object(t.time,"time",return_value=1000+delay-1), patch.object(other.session,"request") as network:
                    with self.assertRaises(t.RetryLater):
                        other.request(url)
                    network.assert_not_called()
                with patch.object(t.time,"time",return_value=1000+delay+1), patch.object(other.session,"request") as network:
                    network.side_effect=[reply(404,b"This service has been retired"), reply(content=b"000001M trace"),reply(content=b"trace")]
                    self.assertEqual(other.request(url).content,b"trace")
                    self.assertEqual(network.call_count,3)

    def test_redirect_has_its_own_pause(self):
        with patch.object(self.downloader.session,"request",side_effect=[reply(307,Location="https://mirror.invalid/"),reply()]):
            self.downloader.request("https://test.invalid/query")
        self.assertEqual(self.sleep.call_count,2)


if __name__ == "__main__":
    unittest.main()
