"""Open the measured records for a published comparison without processing the whole catalog."""

import csv
import hashlib
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

import requests

from federated import atomic, exclusive

YIN_REVISION = "a7cd021c9037928c745497a61fd18e399ff7f37a"
RECORD_REVISION = "4f04dc0d39e335ee39d6d4643daf7682705dea09"
RAW = (
    "https://raw.githubusercontent.com/alexhutko/agentic_coding_rupture_imaging/"
    + RECORD_REVISION
    + "/"
)


def bundle(guide, package, manifest, event, array, cache, offline):
    """Read a local file first. Check downloads against the archived SHA-256."""
    from run_rupture_imaging import distributed_file

    table = distributed_file(guide, package, manifest)
    with table.open() as f:
        row = next(
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["event"] == event and r["array"] == array
        )
    original = table.parent / row["file"]
    saved = Path(cache) / Path(row["file"]).name
    path = original if original.is_file() else saved
    if not path.is_file():
        if offline:
            raise FileNotFoundError(f"Offline replay requires {original} or {saved}")
        reply = requests.get(RAW + guide + "/" + row["file"], timeout=(10, 45))
        reply.raise_for_status()
        data = reply.content
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError("Published seismic record checksum differs")
        atomic(saved, data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"Checksum differs for {path}")
    return path


def restore_p(work, name, array, cache, offline=False):
    """Restore the common unfiltered P records, or the authors’ Tohoku observations."""
    case = cache / name / array
    with exclusive(case / ".restore.lock"):
        if (case / "input.tsv").is_file():
            return
        if (name, array) == ("Tohoku", "NA_az040"):
            source = work / "data/sources/csbp-yin"
            if (source / "data").is_dir():
                return
            if offline:
                raise FileNotFoundError(
                    "Offline Tohoku replay needs the CSBP authors' data in WORK/data/sources/csbp-yin"
                )
            source.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
                checkout = Path(tmp) / "csbp"
                subprocess.run(
                    [
                        "git",
                        "clone",
                        "--quiet",
                        "https://github.com/yinjiuxun/CSBP.git",
                        str(checkout),
                    ],
                    check=True,
                )
                subprocess.run(
                    ["git", "-C", str(checkout), "checkout", "--quiet", YIN_REVISION],
                    check=True,
                )
                checkout.rename(source)
            return
        archive = bundle(
            "validation/compressive-sensing",
            "rupture_imaging_csbp",
            "reference_record_files.tsv",
            name,
            array,
            cache / "downloads",
            offline,
        )
        with ZipFile(archive) as z:
            for item in ("stations.tsv", "records.npy", "input.tsv"):
                atomic(case / item, z.read(item))


def cmt_record(work, name, offline=False):
    return bundle(
        "validation/multi-cmt",
        "rupture_imaging_multicmt",
        "reference_record_files.tsv",
        name,
        "global",
        work / "long_period/downloads",
        offline,
    )
