"""Verify US broadband coverage using small requests grouped by network.

The availability service narrows the first requests to channels reporting data.
Only decoded waveform records qualify a station. Test a second minute at each
of the survey hours so this supplement makes fresh requests.
"""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from io import BytesIO
import os
import itertools
import requests

from obspy import UTCDateTime
from federated import Cache, read_mseed
from download_queue import DownloadRun
from survey_broadband import read_table, write_table, arrange, ES, week_dates


def examine(cache_root, work, days, hour, day, group):
    path = work / f"{day}_{hour:02d}UTC"
    path.mkdir(exist_ok=True)
    if (path / "confirmed.tsv").exists():
        return
    c = Cache(cache_root, run=DownloadRun("North-America-minute-" + path.name))
    c.run.timeout_factor = 3
    c.verify_earthscope()
    start = UTCDateTime(day) + hour * 3600 + 60
    end = start + 60
    ava = set()
    try:
        # Query broad availability once. Bulk waveform requests below stay under 200 channels.
        reply = c.fetch(
            ES + "/fdsnws/availability/1/query",
            params=dict(
                net="US,N4,IU,II,AK,TA,NE,CO,OK,TX,AG,AR,EC,ET,IW,LD,LB,PE,SC,SL,UU,UW,WY,CI,NC,NN,MX,CN",
                cha="HHZ,BHZ",
                starttime=str(start),
                endtime=str(end),
                format="text",
                merge="quality,samplerate",
            ),
            kind="available-epochs",
            optional=True,
        )
        for line in reply.decode().splitlines():
            fields = line.split()
            if fields and not fields[0].startswith("#") and len(fields) >= 6:
                ava.add(tuple(fields[:4]))
    except requests.RequestException as e:
        print("Availability", str(e)[:120], flush=True)
    sites, order = arrange(group)
    # Regional operators archive stations together. Do not ask EarthScope for a mixture of
    # unavailable foreign networks when measuring the yield of US national networks.
    networks = defaultdict(list)
    for s in order:
        choices = sorted(
            sites[s],
            key=lambda v: (
                (v["network"], v["station"], v["location"], v["channel"]) not in ava,
                v["channel"] != "BHZ",
                v["location"] not in ("--", "00"),
            ),
        )
        v = choices[0]
        k = tuple(v[x] for x in ("network", "station", "location", "channel"))
        networks[s[0]].append(k)
    for g in networks.values():
        g.sort(key=lambda k: k not in ava)
    first = (
        "US",
        "N4",
        "IU",
        "II",
        "NE",
        "OK",
        "TA",
        "IW",
        "AK",
        "CN",
        "TX",
        "ET",
        "WY",
        "UW",
        "UU",
        "NN",
        "CI",
        "NC",
    )
    nets = sorted(
        networks, key=lambda n: (n not in first, first.index(n) if n in first else n)
    )
    batches = [
        [v[i : i + 8] for i in range(0, len(v), 8)] for n in nets if (v := networks[n])
    ]
    jobs = [v for layer in itertools.zip_longest(*batches) for v in layer if v]
    # Get coverage across the continent first even if the archive hits its error limit.
    jobs = sorted(
        jobs,
        key=lambda v: (
            v[0][0] not in ("US", "N4", "NE", "CN", "OK", "IW", "TX", "ET"),
            not any(k in ava for k in v),
        ),
    )
    stats = []

    def send(keys):
        body = "".join(" ".join((*k, str(start), str(end))) + "\n" for k in keys)
        try:
            data = c.download(
                ES + "/fdsnws/dataselect/1/query",
                None,
                body,
                "waveform",
                True,
                "earthscope",
            )
            hit = []
            for tr in read_mseed(BytesIO(data), headonly=True) if data else ():
                st = tr.stats
                k = st.network, st.station, st.location or "--", st.channel
                if (
                    k in keys
                    and st.npts > 1
                    and st.endtime >= start
                    and st.starttime < end
                ):
                    row = next(
                        x
                        for x in sites[k[:2]]
                        if x["location"] == k[2] and x["channel"] == k[3]
                    )
                    hit.append(
                        (
                            day,
                            f"{hour:02d}:01",
                            *k,
                            row["latitude"],
                            row["longitude"],
                            ES,
                        )
                    )
            return hit
        except (requests.RequestException, OSError, ValueError):
            return []

    with ThreadPoolExecutor(3) as pool:
        for hit in pool.map(send, jobs):
            stats.extend(hit)
    c.write_receipts(path)
    write_table(
        path / "confirmed.tsv",
        (
            "date_UTC",
            "minute_UTC",
            "network",
            "station",
            "location",
            "channel",
            "latitude",
            "longitude",
            "returned_by",
        ),
        sorted(set(stats)),
    )
    print(path.name, len(ava), len(set(q[2:4] for q in stats)), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("survey", type=Path)
    p.add_argument("cache", type=Path)
    a = p.parse_args()
    days = week_dates(a.survey.name)
    work = a.survey / "north-america"
    work.mkdir(exist_ok=True)
    group = [
        x
        for x in read_table(a.survey / "inventory.tsv")
        if 15 <= float(x["latitude"]) <= 76 and -169 <= float(x["longitude"]) <= -49
    ]
    os.environ["RUPTURE_DOWNLOAD_RUN"] = "weekly-broadband-" + days[-1]
    for day in days:
        for hour in (0, 12):
            examine(a.cache, work, days, hour, day, group)


if __name__ == "__main__":
    main()
