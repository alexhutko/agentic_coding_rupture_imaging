"""Find reviewed earthquake backprojections in the public EarthScope archive.

An archive subdirectory contains the event metadata, maps and peak-power
tables. Event numbers generally increase with time. Find the event by its
origin date and minute, then read the filenames offered by the archive.
"""

from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import csv
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from operations.federated import Cache, atomic

BASE = (
    "https://data.earthscope.org/archive/seismology/products/back_projections/events/"
)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            url = dict(attrs).get("href")
            if url:
                self.urls.append(url)


def directory(url, cache):
    links = Links()
    links.feed(cache.fetch(url, kind="archive", optional=True).decode())
    return sorted(
        {
            urljoin(url, link).split("?")[0]
            for link in links.urls
            if urljoin(url, link).startswith(url)
            and urljoin(url, link).split("?")[0] != url
        }
    )


def acquire(row):
    dest = ROOT.parent / "data/earthscope" / row["event_name"]
    dest.mkdir(parents=True, exist_ok=True)
    cache = Cache(ROOT.parent / "data/earthscope/http")
    when = datetime.fromisoformat(row["utc"]).replace(tzinfo=None)
    base = BASE + str(when.year) + "/"
    year = directory(base, cache)
    folders = [u for u in year if u.endswith("/") and "/es-dp-bp_" in u]

    def number(u):
        match = re.search(r"(\d+)/$", u)
        return int(match.group(1)) if match else 0

    folders.sort(key=number)
    seen = set()
    candidate = None

    def inspect(i):
        nonlocal candidate
        seen.add(i)
        entries = directory(folders[i], cache)
        for u in entries:
            m = re.search(r"/(\d{4})[.\-](\d\d)[.\-](\d\d)[.T\-](\d\d)[.:\-](\d\d)", u)
            if m:
                stamp = datetime(*map(int, m.groups()))
                if abs((stamp - when).total_seconds()) <= 180:
                    candidate = folders[i], entries
                return stamp
        return None

    lo, hi = 0, len(folders) - 1
    while lo <= hi and candidate is None:
        mid = (lo + hi) // 2
        stamp = inspect(mid)
        if not stamp:
            break
        if stamp < when:
            lo = mid + 1
        else:
            hi = mid - 1
    if candidate is None:
        for i in range(len(folders)):
            if i not in seen:
                inspect(i)
            if candidate:
                break
    if candidate is None:
        raise LookupError(
            f"No archive item within 3 min of {when} in {len(folders)} published directories"
        )
    location, entries = candidate
    atomic(dest / "archive-url.txt", (location + "\n").encode())
    for u in entries:
        name = unquote(urlsplit(u).path.split("/")[-1])
        if (
            name == "meta_data.json"
            or name.endswith(".txt")
            or ("summary" in name.lower() and name.endswith(".png"))
        ):
            if not (dest / name).exists():
                data = cache.fetch(u, kind="archive", optional=True)
                if data:
                    atomic(dest / name, data)
    print(row["event_name"], location, len(list(dest.iterdir())), flush=True)


if __name__ == "__main__":
    with (ROOT / "catalog/events.csv").open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row["reference"] or row["utc"].startswith(
            ("2016-11-13T11:02", "2002-11-03T22:12")
        ):
            try:
                acquire(row)
            except Exception as e:
                print(row["event_name"], str(e), flush=True)
