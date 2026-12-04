"""Identify the networks that contributed accepted P records to a published earthquake.

The publisher reads a local extract from the FDSN network registry. To refresh
that extract, save the JSON from https://www.fdsn.org/ws/networks/1/query
and run this file with the JSON path. No waveform requests are involved.
"""

import argparse
import csv
import json
from collections import defaultdict
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "catalog" / "network_citations.tsv"
FIELDS = ("fdsn_code", "start_date", "end_date", "doi", "name")
DATASET_FIELDS = ("network", "distinct_stations", "registered_network_name", "dataset_doi", "fdsn_record")


def used_stations(event_dir, arrays):
    """Count NET.STA once even if both the regional and global arrays used it."""
    networks = defaultdict(set)
    for array in arrays:
        path = event_dir / array / f"stations_{array}.txt"
        with path.open() as file:
            fields = file.readline().lstrip("#").split()
            net, sta, used = (fields.index(key) for key in ("NET", "STA", "USED"))
            for line in file:
                row = line.split()
                if row and row[used] == "1":
                    networks[row[net]].add(row[sta])
    return networks


def active_at(entry, day):
    return (entry["start_date"] or "") <= day <= (entry["end_date"] or "9999-12-31")


@cache
def published_paths():
    """FDSN kept the original link for some deployments whose start date was revised."""
    with (ROOT / "catalog/fdsn_record_paths.tsv").open() as stream:
        return {(row["network"], row["start_year"]): row["fdsn_record"]
                for row in csv.DictReader(stream, delimiter="\t")}


def record_url(row):
    code, year = row["fdsn_code"], (row["start_date"] or "")[:4]
    if (code, year) in published_paths():
        return published_paths()[code, year]
    key = f"{code}_{year}" if code[0] in "0123456789XYZ" else code
    return f"https://www.fdsn.org/networks/detail/{key}/"


def registry_index():
    source = ROOT / ".status/fdsn-network-bibliography.json"
    entries = defaultdict(list)
    if source.is_file():
        with source.open() as f:
            records = json.load(f)["networks"]
    else:
        with (ROOT / "catalog/network_citations.tsv").open() as f:
            records = list(csv.DictReader(f, delimiter="\t"))
    for row in records:
        entries[row["fdsn_code"]].append(row)
    return entries


def network_datasets(networks, day, registry):
    """Identify the deployment in operation on the earthquake date and count its stations once."""
    credits = []
    for code, stas in sorted(networks.items()):
        matches = [r for r in registry.get(code, ()) if active_at(r, day)]
        if len(matches) == 1:
            row = matches[0]
            details = (row["name"], row["doi"] or "", record_url(row))
        else:
            details = (
                "Deployment unverified",
                "",
                "https://www.fdsn.org/ws/networks/1/query?fdsn_code=" + code,
            )
        credits.append((code, len(stas), *details))
    return credits


def update_index(registry_file):
    """Keep all registry matches for the date and network of each public record."""
    with registry_file.open() as file:
        registry = json.load(file)["networks"]
    needed = defaultdict(set)
    for event in (ROOT / "reference_results").iterdir():
        if not event.is_dir():
            continue
        day = event.name[:10].replace("_", "-")
        arrays = [p.parent.name for p in event.glob("*/stations_*.txt")]
        for code in used_stations(event, arrays):
            needed[code].add(day)
    for roster in (ROOT / "catalog_results").glob("*/*/networks.tsv"):
        day = roster.parent.name[:10].replace("_", "-")
        with roster.open() as file:
            for row in csv.DictReader(file, delimiter="\t"):
                needed[row["network"]].add(day)
    for roster in (ROOT / "catalog_comparisons").glob("*/*/full/networks.tsv"):
        day = roster.parent.parent.name[:10].replace("_", "-")
        with roster.open() as file:
            for row in csv.DictReader(file, delimiter="\t"):
                needed[row["network"]].add(day)
    validation = ROOT / "validation" / "network_citations.tsv"
    if validation.exists():
        with validation.open() as file:
            for row in csv.DictReader(file, delimiter="\t"):
                needed[row["network"]].add(row["date_utc"])
    with INDEX.open("w") as file:
        out = csv.DictWriter(
            file, FIELDS, delimiter="\t", lineterminator="\n", extrasaction="ignore"
        )
        out.writeheader()
        for row in sorted(
            registry, key=lambda r: (r["fdsn_code"], r["start_date"] or "")
        ):
            if any(active_at(row, date) for date in needed.get(row["fdsn_code"], ())):
                out.writerow(row)


def write_credits(event_dir, place, day, arrays):
    """Publish registered network names and DOIs, checking reused codes by date."""
    networks = used_stations(event_dir, arrays)
    with INDEX.open() as file:
        registry = list(csv.DictReader(file, delimiter="\t"))
    rows = []
    for code, stations in sorted(networks.items()):
        matches = [r for r in registry if r["fdsn_code"] == code and active_at(r, day)]
        if len(matches) != 1:
            link = f"https://www.fdsn.org/ws/networks/1/query?fdsn_code={code}"
            rows.append(
                f"| {code} | {len(stations)} | Deployment unverified | [Registry records]({link}) |"
            )
            continue
        row = matches[0]
        record = record_url(row)
        dataset = (
            f"[{row['doi']}](https://doi.org/{row['doi']})"
            if row["doi"]
            else "No DOI listed"
        )
        name = row["name"].replace("|", r"\|")
        rows.append(f"| {code} | {len(stations)} | [{name}]({record}) | {dataset} |")
    text = [
        f"# Recording networks for {place}",
        (
            f"On {day}, {sum(map(len, networks.values()))} distinct network–station pairs "
            "contributed P records to the published backprojections. A station used in "
            "two arrays counts once. Each array page gives the exact channels and station decisions. "
            "[Array results](README.md)"
        ),
        (
            "Dataset identifiers belong to the recording networks. The linked FDSN records "
            "provide the operators and their preferred citations. Temporary deployments were "
            "matched by network code and date. [FDSN registry](https://www.fdsn.org/ws/networks/) "
            "· [Registry extract used here](../../catalog/network_citations.tsv)"
        ),
        "| Code | N stations | Seismic network | Dataset DOI |\n|---|---:|---|---|\n"
        + "\n".join(rows),
    ]
    (event_dir / "Network_credits.md").write_text("\n\n".join(text) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry_json", type=Path)
    update_index(parser.parse_args().registry_json)
