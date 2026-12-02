"""Describe the public observations behind one array without redistributing recordings.

Every raw MiniSEED batch and StationXML response has a SHA-256 digest. The
channel rows list the actual recorded UTC intervals, including fragments.
An FDSN client can request the same selections from the listed services.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from obspy import read


def publish(manifests, cache, output):
    batches = []
    segments = []
    for manifest in manifests:
        d = json.loads(manifest.read_text())
        pairs = []
        if "files" in d:
            for f in d["files"]:
                pairs.append(
                    (
                        f["provider"].split("/fdsnws/")[0],
                        manifest.parent / f["wave"],
                        manifest.parent / f["xml"],
                        f["sha256"],
                    )
                )
        else:
            inventories = {}
            for key, r in d["inputs"].items():
                if not r.get("bytes"):
                    continue
                host = r["url"].split("/fdsnws/")[0]
                if r["kind"] == "station":
                    inventories[host] = cache / (key + ".bin")
                if r["kind"] == "waveform":
                    pairs.append((host, cache / (key + ".bin"), inventories[host], r["sha256"]))
        for host, wave, xml, sha in pairs:
            digest = hashlib.sha256(wave.read_bytes()).hexdigest()
            if digest != sha:
                raise ValueError("Raw waveform checksum mismatch")
            meta = hashlib.sha256(xml.read_bytes()).hexdigest()
            i = len(batches) + 1
            batches.append((i, host, wave.stat().st_size, digest, xml.stat().st_size, meta))
            for tr in read(str(wave), format="MSEED", headonly=True):
                segments.append(
                    (
                        i,
                        tr.id,
                        str(tr.stats.starttime),
                        str(tr.stats.endtime),
                        tr.stats.sampling_rate,
                        tr.stats.npts,
                    )
                )
    for filename, head, rows in [
        (
            "input-batches.tsv",
            (
                "batch",
                "FDSN_provider",
                "mseed_bytes",
                "mseed_sha256",
                "stationxml_bytes",
                "stationxml_sha256",
            ),
            batches,
        ),
        (
            "input-waveforms.tsv",
            (
                "batch",
                "channel",
                "first_sample_utc",
                "last_sample_utc",
                "samples_per_second",
                "sample_count",
            ),
            segments,
        ),
    ]:
        with (output / filename).open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", nargs="+", type=Path)
    p.add_argument("--cache", type=Path, default=Path("../data/restart/fdsn"))
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    publish(a.manifest, a.cache, a.output)
