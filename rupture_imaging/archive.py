"""Stage the official metadata and numerical reference attachment for one event."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from .fdsn import Cache, atomic


def stage(url, array, dest, cache):
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.hostname != "data.earthscope.org"
        or "/back_projections/events/" not in parsed.path
    ):
        raise ValueError("Supply an EarthScope backprojection archive event directory")
    base = url.rstrip("/") + "/"
    meta = cache.fetch(base + "meta_data.json", kind="product")
    product = json.loads(meta)["BackProjection"]
    (attachment,) = [
        r for r in product["Attachment"] if r["Filename"].endswith("." + array + ".PeakAmps.txt")
    ]
    if Path(attachment["Filename"]).name != attachment["Filename"] or not attachment[
        "Link"
    ].startswith(base):
        raise ValueError("Unexpected archive attachment")
    table = cache.fetch(
        attachment["Link"] + "?type=file" if "?" not in attachment["Link"] else attachment["Link"],
        kind="product",
    )
    if table.splitlines()[0].split()[:2] != [b"Time", b"Lat"]:
        raise ValueError("Invalid peak table")
    atomic(dest / "meta_data.json", meta)
    atomic(dest / attachment["Filename"], table)
    return dest / attachment["Filename"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("--array", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    args = p.parse_args()
    stage(args.url, args.array, args.output, Cache(args.cache))
