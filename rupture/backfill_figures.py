"""Rebuild observation figures from saved inversions and staged waveforms, entirely offline."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import fcntl
from functools import lru_cache
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from .backprojection import density_weights
from .catalog import event_dir, event_keys, event_name, events
from .data_figures import long_period, short_period
from .products import DATA_FIGURES, install_products, link_overviews, product_bytes
from .transport import data_root, save_json


@lru_cache(maxsize=1)
def catalog_index():
    return {key: event for event in events() for key in event_keys(event)}


def read_arrays(path, keys):
    with np.load(path, allow_pickle=False) as bundle:
        return {key: bundle[key] for key in keys if key in bundle}


def restore(summary_path):
    output = summary_path.parent
    with (output / ".run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        summary = json.loads(summary_path.read_text())
        catalog = catalog_index()
        event = catalog.get(summary.get("event_id"))
        if event is None:
            event = next((catalog[p.name] for p in output.parents if p.name in catalog), None)
        if event is None:
            raise ValueError(f"Cannot identify event for {output}")
        method = summary.get("method", output.name)
        with TemporaryDirectory(dir=output) as tmp:
            work = Path(tmp)
            figures = work / "figures"
            if method == "cmt":
                fit = read_arrays(output / "fit.npz", ("ids", "lat", "lon", "time", "windows",
                                   "selection", "holdout", "observed", "predicted"))
                long_period(event, fit, figures)
            elif method in ("bp", "music", "cs"):
                prep = event_dir(data_root() / "prepared", event) / summary.get("array", "") / "array.npz"
                data = read_arrays(prep, ("ids", "lat", "lon", "time", "raw", "aligned"))
                image = read_arrays(output / "image.npz", ("stations", "station_ids", "weights", "heldout_station_indices"))
                ix = image["stations"]
                if (len(ix) != summary["stations"] or len(data["ids"]) != summary.get("sites_qc",len(data["ids"]))
                        or len(set(ix)) != len(ix) or np.any((ix < 0) | (ix >= len(data["ids"])))):
                    raise ValueError(f"Station counts or saved indices disagree with {prep}")
                if "station_ids" in image:
                    matched = np.array_equal(image["station_ids"], data["ids"][ix])
                else:
                    matched = np.allclose(density_weights(data["lat"][ix],data["lon"][ix]), image["weights"])
                if not matched:
                    raise ValueError(f"Saved station selection disagrees with {prep}")
                short_period(event, method, data, image, figures)
            else:
                raise ValueError(f"Unknown method in {summary_path}")
            link_overviews(figures)
            summary.update(event_id=event["id"], event_name=event_name(event), method=method,
                           data_figures=DATA_FIGURES, data_figure_bytes=product_bytes(figures))
            # Preserve the as-run byte counts and timing measurements in historical summaries.
            save_json(work / "summary.json", summary)
            heading = f"{method} {event_name(event)}" + ("/" + summary["array"] if summary.get("array") else "")
            (work / "summary.txt").write_text(heading + "\n" + "".join(f"{k} = {v}\n" for k, v in summary.items()))
            install_products(work, output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="method directory or tree of completed results")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    paths = sorted(p for p in args.root.rglob("summary.json")
                   if (p.parent / "fit.npz").is_file() or (p.parent / "image.npz").is_file())
    if not paths or args.workers < 1:
        parser.error("Supply a completed result tree and a positive worker count")
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for output in pool.map(restore, paths):
            print(f"Restored {output}", flush=True)
    print(f"Verified inputs and rebuilt station maps and waveforms for {len(paths)} results.")


if __name__ == "__main__":
    main()
