"""Observe which successful long requests would have exceeded the standard deadline.

Use previously verified EarthScope channels and unique minutes. A reply is
classified only from the same physical exchange that delivered its data.
Queue waiting time is excluded. The ordinary 60 s stall and 280 s admission
budget continue to apply to every group.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import itertools
import os
from pathlib import Path

from obspy import UTCDateTime
from requests import RequestException
from federated import Cache, EARTHSCOPE_WAVEFORM, exchange, read_mseed
from download_queue import DownloadRun
from survey_broadband import arrange, write_table, read_table, week_dates, ES


def run(work, root, roster):
    out = work / "timed-transfers"
    out.mkdir(exist_ok=True)
    days = week_dates(work.name)
    eligible = {
        "US",
        "N4",
        "IU",
        "II",
        "CN",
        "AK",
        "AU",
        "OK",
        "ET",
        "UW",
        "NM",
        "MB",
        "CO",
        "UU",
        "TX",
        "IW",
        "NE",
    }
    items = [
        dict(r, provider=ES) for r in read_table(roster) if r["network"] in eligible
    ]
    sites, order = arrange(items)
    # Take a systematic sample through the interleaved geographic and network groups.
    import numpy as np

    order = [
        order[i]
        for i in np.linspace(0, len(order) - 1, min(240, len(order)), dtype=int)
    ]
    os.environ["RUPTURE_DOWNLOAD_RUN"] = "weekly-broadband-" + days[-1]
    for d, day in enumerate(days):
        for hh in (0, 12):
            selection = out / f"{day}_{hh:02d}UTC.tsv"
            if selection.is_file():
                continue
            c = Cache(root, run=DownloadRun(f"Cold-minute-timing-{day}-{hh}"))
            c.run.timeout_factor = 3 if (d + hh // 12) % 2 == 0 else 2
            c.verify_earthscope()
            start = UTCDateTime(day) + hh * 3600 + 120
            end = start + 60
            # A geographic group is assigned once per date. The six samples use separate minutes.
            group = [sites[k][0] for i, k in enumerate(order) if i % 3 == d]
            batches = [group[i : i + 8] for i in range(0, len(group), 8)]

            def request(pair):
                index, rr = pair
                keys = [
                    tuple(row[k] for k in ("network", "station", "location", "channel"))
                    for row in rr
                ]
                body = "".join(
                    " ".join((*key, str(start), str(end))) + "\n" for key in keys
                )
                confirmed = set()
                reason = ""
                timing = {}
                over = False
                try:
                    reply = exchange(
                        EARTHSCOPE_WAVEFORM,
                        payload=body.encode(),
                        run=c.run,
                        kind="waveform",
                        count=len(keys),
                    )
                    timing = reply.transfer_timing
                    if reply.status_code == 200:
                        for trace in read_mseed(BytesIO(reply.content), headonly=True):
                            s = trace.stats
                            k = s.network, s.station, s.location or "--", s.channel
                            if (
                                k in keys
                                and s.npts > 1
                                and s.starttime < end
                                and s.endtime >= start
                            ):
                                confirmed.add(k)
                    elapsed = timing.get("elapsed_s", 0)
                    initial = timing.get("response_headers_s", 0) - timing.get(
                        "request_headers_s", 0
                    )
                    # Allow half a second for POST headers, timer resolution, and local scheduling.
                    over = (
                        elapsed > 40.5
                        or initial > 20.5
                        or timing.get("max_payload_idle_s", 0) > 20.5
                    )
                    reason = "complete" if confirmed else "no waveform"
                except (RequestException, ValueError, OSError) as e:
                    reason = str(e).replace("\n", " ")[:140]
                return [
                    (
                        day,
                        f"{hh:02d}:02",
                        c.run.timeout_factor,
                        index,
                        *key,
                        int(key in confirmed),
                        int(key in confirmed and over),
                        timing.get("elapsed_s", "-"),
                        timing.get("request_headers_s", "-"),
                        timing.get("response_headers_s", "-"),
                        timing.get("max_payload_idle_s", "-"),
                        reason,
                    )
                    for key in keys
                ]

            with ThreadPoolExecutor(3) as pool:
                answers = list(
                    itertools.chain.from_iterable(pool.map(request, enumerate(batches)))
                )
            write_table(
                selection,
                (
                    "date_UTC",
                    "minute_UTC",
                    "timeout_factor",
                    "batch",
                    "network",
                    "station",
                    "location",
                    "channel",
                    "returned",
                    "over_standard_limits",
                    "request_s",
                    "request_headers_s",
                    "response_headers_s",
                    "longest_payload_gap_s",
                    "result",
                ),
                answers,
            )
            c.write_receipts(out / selection.stem)
            print(
                selection.stem,
                sum(x[8] for x in answers),
                sum(x[9] for x in answers),
                flush=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work", "cache", "roster"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    run(a.work, a.cache, a.roster)
