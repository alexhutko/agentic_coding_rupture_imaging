"""Verify permanent broadband stations with actual one-minute HHZ or BHZ records.

Each tested timeout has a different, balanced selection of stations at a given
UTC minute. Every station is assigned to each limit once at midnight and once
at noon across the three days. The first waveform request always goes to
EarthScope. Check other federated archives for stations missing from that reply.
"""

import argparse
import csv
import hashlib
import itertools
import os
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path

import requests
from obspy import UTCDateTime
from download_queue import DownloadRun, center_name
from federated import Cache, Federation, EARTHSCOPE_WAVEFORM, read_mseed
from plot_available_stations import permanent_network

def archive_root(service):
    """Strip an FDSN service path while retaining hostnames beginning with fdsnws."""
    return service.partition("/fdsnws/")[0].rstrip("/")


ES = archive_root(EARTHSCOPE_WAVEFORM)
FIELDS = (
    "network",
    "station",
    "location",
    "channel",
    "latitude",
    "longitude",
    "provider",
)


def week_dates(end=None):
    end = (
        datetime.fromisoformat(end).date()
        if end
        else datetime.now(timezone.utc).date() - timedelta(days=7)
    )
    return [(end - timedelta(days=i)).isoformat() for i in (2, 1, 0)]


def write_table(path, header, rows):
    with path.open("w") as stream:
        w = csv.writer(stream, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def inventory(root, days, out):
    """Keep all active channel routes, supplementing federation with EarthScope's own epochs."""
    c = Cache(root, event="broadband-survey-inventory-" + days[-1])
    c.verify_earthscope()
    fed = Federation(c)
    a, b = UTCDateTime(days[0]), UTCDateTime(days[-1]) + 12 * 3600 + 60
    answer = {}

    def add(lines, host=None):
        dc = ""
        for line in lines.splitlines():
            if line.startswith("#DATACENTER="):
                dc = line.split("=", 1)[1].split(",")[0]
            if line.startswith("#") or len(line.split("|")) < 6:
                continue
            n, s, l, ch, lat, lon = line.split("|")[:6]
            if ch not in ("HHZ", "BHZ") or not permanent_network(n):
                continue
            service = host or fed.service(None, None, n, s, l, ch, dc) or ES
            site = (n, s, l or "--", ch, float(lat), float(lon))
            answer[(*site, archive_root(service))] = True

    # A routing outage must not remove EarthScope's own national networks.
    try:
        add(fed.catalog(a, b, 0, 0, 0, 180))
    except requests.RequestException as e:
        print(str(e)[:220], flush=True)
    for network in (
        "*",
        "US,N4,IU,II,AK,TA,CI,NC,NN,UW,UU,US,NE,CO,OK,TX,AG,AR,ET,IW,LD,LB,PE,SC,SL,US,WY",
    ):
        try:
            add(
                c.fetch(
                    ES + "/fdsnws/station/1/query",
                    params=dict(
                        net=network,
                        cha="HHZ,BHZ",
                        starttime=str(a),
                        endtime=str(b),
                        level="channel",
                        format="text",
                        includerestricted="false",
                    ),
                    kind="station-channels",
                    optional=True,
                ).decode(),
                ES,
            )
        except requests.RequestException as e:
            print("EarthScope epochs", str(e)[:160], flush=True)
    # Include past working public waveform routes even when a current federator is incomplete.
    # An epoch guess never qualifies a site for the map.
    for r in read_table(
        Path(__file__).resolve().parents[1] / "guides/figures/available_stations.tsv"
    ):
        if permanent_network(r["network"]):
            site = (
                r["network"],
                r["station"],
                r["location"] or "--",
                r["channel"],
                float(r["latitude"]),
                float(r["longitude"]),
            )
            # Use the archive that actually returned the station, not EarthScope by default.
            archive = archive_root(r.get("returned_by") or ES) or ES
            answer.setdefault((*site, archive), True)
    write_table(out / "inventory.tsv", FIELDS, sorted(answer))
    c.write_receipts(out / "metadata")
    if not answer:
        raise ValueError("Empty station inventory")


def arrange(rows):
    sites = defaultdict(list)
    for r in rows:
        sites[(r["network"], r["station"])].append(r)
    cells = defaultdict(list)
    for site, choices in sites.items():
        r = choices[0]
        cells[
            (
                r["network"],
                int(float(r["latitude"]) // 8),
                int(float(r["longitude"]) // 8),
            )
        ].append(site)
    # Random within each network and geographic cell, then interleave cells across bulk requests.
    ranked = [
        sorted(g, key=lambda k: hashlib.sha256(".".join(k).encode()).digest())
        for _, g in sorted(cells.items())
    ]
    order = [s for layer in itertools.zip_longest(*ranked) for s in layer if s]
    return sites, order


def minute(root, out, day, hour, factor, sites, order, batch=200, *,
           minute_of_hour=None, directory=None):
    """Request a minute on HHZ and BHZ, trying EarthScope before the other archives.

    EarthScope is offered the stations it routes, the stations it returned in
    the latest station directory, and stations the directory has not seen.
    Other archives are offered only the stations routed to them. The search
    waits for one of the host's download turns, like an earthquake.
    """
    clock = f"{hour:02d}" if minute_of_hour is None else f"{hour:02d}{minute_of_hour:02d}"
    name = f"{day}_{clock}UTC_{factor}x"
    path = out / name
    path.mkdir(exist_ok=True)
    # Scale the time allowed for one transfer and for the complete station search together.
    from download_queue import STALL, BUDGET, GRACE, CONNECT_TIMEOUT, READ_TIMEOUT, REFERENCE_ROWS
    run = DownloadRun(name, stall=STALL * factor, budget=BUDGET * factor, grace=GRACE * factor)
    c = Cache(root, run=run)
    c.run.timeout_factor = factor
    write_table(path / "search_limits.tsv",
                ("factor", "connect_s", "pause_s_per_80_stations", "one_request_limit", "global_stall_s",
                 "search_budget_s", "finish_grace_s"),
                [(factor, CONNECT_TIMEOUT * factor, READ_TIMEOUT * factor * 80 / REFERENCE_ROWS,
                  "none while data arrive", run.stall, run.budget, run.grace)])
    with c.run.queue.download_turn(c.run):
        return _minute(c, path, name, day, hour, factor, sites, order, batch,
                       minute_of_hour, directory)


def _minute(c, path, name, day, hour, factor, sites, order, batch, minute_of_hour, directory):
    from station_directory import Directory

    known = directory if directory is not None else Directory()
    c.verify_earthscope()
    start = UTCDateTime(day) + 3600 * hour + 60 * (minute_of_hour or 0)
    end = start + 60
    tries = Counter()
    hits = {}
    logs = []

    def send(job):
        host, entries = job
        body = "".join(" ".join((*k, str(start), str(end))) + "\n" for k in entries)
        returned = set()
        try:
            data = c.download(
                host + "/fdsnws/dataselect/1/query",
                None,
                body,
                "waveform",
                True,
                center_name(host),
            )
            for tr in read_mseed(BytesIO(data), headonly=True) if data else []:
                st = tr.stats
                k = (st.network, st.station, st.location or "--", st.channel)
                if (
                    k in entries
                    and st.npts > 1
                    and st.endtime >= start
                    and st.starttime < end
                ):
                    returned.add(k)
            msg = "waveforms" if returned else "empty"
        except (requests.RequestException, ValueError, OSError) as e:
            msg = str(e).replace("\n", " ")[:200]
        return host, entries, returned, msg

    def pass_(jobs):
        with ThreadPoolExecutor(9) as pool:
            for host, entries, keys, msg in pool.map(send, jobs):
                logs.append((host, len(entries), len(keys), msg))
                for k in sorted(keys, key=lambda k: (k[3] != "HHZ", k)):
                    hits.setdefault(k[:2], (k, host))
                for k in entries:
                    tries[host, k] += 1

    def offered(site, host, r):
        if r["provider"] == host:
            return True
        if host != ES:
            return False
        centers = known.returned.get(site, set())
        return not centers or "earthscope" in centers

    def channels(site, host):
        return sorted(
            {
                (site[0], site[1], r["location"], r["channel"])
                for r in sites[site]
                if offered(site, host, r)
            },
            key=lambda k: (k[3] != "HHZ", k[2] not in ("--", "00"), k),
        )

    # Offer both channels when available. Some sites archive BHZ even when HHZ is listed.
    def bulk(host, missing, size):
        seq = [k for s in missing for k in channels(s, host) if tries[host, k] < 2]
        return [(host, seq[i : i + size]) for i in range(0, len(seq), size)]

    pass_(bulk(ES, order, batch))
    missing = [s for s in order if s not in hits]
    hosts = sorted({r["provider"] for s in missing for r in sites[s]} - {ES})
    jobsets = [bulk(h, missing, batch // 2) for h in hosts]
    # Retry EarthScope in smaller groups and allow independent archives to respond concurrently.
    jobsets.append(bulk(ES, missing, batch // 2))
    pass_(j for layer in itertools.zip_longest(*jobsets) for j in layer if j)
    c.write_receipts(path)
    write_table(
        path / "requests.tsv",
        ("provider", "rows", "returned_channels", "outcome"),
        logs,
    )
    result = []
    for site in order:
        k, h = hits.get(site, (None, ""))
        r = next(
            (r for r in sites[site] if k and (r["location"], r["channel"]) == k[2:]),
            sites[site][0],
        )
        result.append(
            (
                day,
                hour,
                factor,
                *site,
                r["location"],
                r["channel"],
                r["latitude"],
                r["longitude"],
                h,
                int(bool(k)),
            )
        )
    write_table(
        path / "sites.part",
        (
            "date_UTC",
            "hour_UTC",
            "timeout_factor",
            *FIELDS[:-1],
            "returned_by",
            "confirmed",
        ),
        result,
    )
    (path / "sites.part").replace(path / "sites.tsv")
    print(name, len(order), len(hits), flush=True)
    return path / "sites.tsv"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--end")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    days = week_dates(args.end)
    w = args.work / days[-1]
    w.mkdir(parents=True, exist_ok=True)
    os.environ["RUPTURE_DOWNLOAD_RUN"] = "weekly-broadband-" + days[-1]
    if not (w / "inventory.tsv").exists():
        inventory(args.cache, days, w)
    sites, order = arrange(read_table(w / "inventory.tsv"))
    for d, day in enumerate(days):
        for hour in (0, 12):
            for factor in (3, 2, 1):
                if (w / f"{day}_{hour:02d}UTC_{factor}x" / "sites.tsv").exists():
                    continue
                selected = [
                    s
                    for i, s in enumerate(order)
                    if (i + d + hour // 12) % 3 == factor - 1
                ]
                minute(args.cache, w, day, hour, factor, sites, selected)
    if args.out:
        from report_broadband_survey import report

        report(w, args.out)


if __name__ == "__main__":
    main()
