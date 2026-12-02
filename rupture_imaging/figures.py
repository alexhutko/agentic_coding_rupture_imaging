"""Write the same scientific artwork for web display and typeset publication."""

import csv
from html import escape
import json
from pathlib import Path
import re
import shutil
import matplotlib as mpl
from PIL import Image, PngImagePlugin


def save_figure(figure, path):
    """Export a 300 dpi preview and a scalable master with selectable text.

    Keep the same physical layout in both versions. Mesh colors may be raster
    layers at print resolution. Lines, contours, coastlines and type stay vector.
    """
    path = Path(path)
    with mpl.rc_context({"svg.fonttype": "none", "svg.hashsalt": "rupture_imaging"}):
        figure.savefig(path.with_suffix(".png"), dpi=300, facecolor="white")
        figure.savefig(
            path.with_suffix(".svg"),
            dpi=300,
            facecolor="white",
            metadata={"Date": None},
        )
    svg = path.with_suffix(".svg")
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")


def embed_caption(preview, caption):
    """Keep the caption with a downloaded PNG and in the SVG accessibility description."""
    meta = PngImagePlugin.PngInfo()
    with Image.open(preview) as im:
        for key, value in im.text.items():
            if key != "Description":
                meta.add_itxt(key, value)
        meta.add_itxt("Description", caption)
        pixels = im.copy()
        dpi = im.info.get("dpi", (300, 300))
    pixels.save(preview, pnginfo=meta, dpi=dpi)
    svg = preview.with_suffix(".svg")
    text = re.sub(r' <desc id="figure-caption">.*?</desc>\n', "", svg.read_text(), flags=re.S)
    text = text.replace(
        " <metadata>", ' <desc id="figure-caption">' + escape(caption) + "</desc>\n <metadata>", 1
    )
    svg.write_text("\n".join(x.rstrip() for x in text.splitlines()) + "\n")


def collect_figures(run, tag, reference):
    """Assemble the event's figure gallery with captions derived from its actual run.

    Native media stay with the solver output. Use the displayed map crop for
    stills and the full search grid in movies. Leave a record of whether the
    synthetic recovery passed even when an event produces a weak image.
    """
    folder = run / "figures"
    folder.mkdir(exist_ok=True)
    manifest = json.loads((run / "root2/manifest.json").read_text())
    pairs = json.loads((run / "paired/paired-images.json").read_text())
    with (run / "root2/figures/accepted-stations.csv").open() as stream:
        stations = list(csv.DictReader(stream))
    band = re.search(r"\.(\d+\.\d+)to(\d+\.\d+)Hz\.", reference.name)
    event = manifest["event"]
    context = f"{event['Region']}, Mw {event['Magnitude']}, {event['Time']} UTC. {manifest['array']} array, N stations = {len(stations)}, {band[1]}–{band[2]} Hz."
    gallery = []

    def entry(stem, src, caption, ext=".png"):
        target = folder / f"{tag}-{stem}{ext}"
        shutil.copyfile(run / (src + ext), target)
        if ext == ".png":
            shutil.copyfile(run / (src + ".svg"), target.with_suffix(".svg"))
            embed_caption(target, context + " " + caption)
        label = stem + ' movie' if ext == '.mp4' else stem
        gallery.append(f"[{label}]({target.name})\n\n{context} {caption}")

    entry(
        "stations",
        "root2/figures/stations",
        "The star marks the epicenter. Triangles and circles distinguish BHZ and HHZ at the accepted sites. Dashed arcs give epicentral distance in degrees.",
    )
    entry(
        "waveforms",
        "root2/figures/waveforms",
        "Left shows P-wave wiggles relative to predicted P, right after empirical MCCC alignment. The red line marks zero on each clock. Each row names its channel and uses a common divisor, the largest magnitude in its two −5 to +30 s windows.",
    )
    entry(
        "comparison",
        "comparison/earthscope-comparison",
        "Archive and replay peak locations are colored by source time and sized by relative beam power. The star marks the archived epicenter. Maps include post-origin frames at or above 15% of each series maximum. The lower panel shows both complete post-origin peak histories.",
    )
    if (run / "comparison/migration.png").exists():
        entry(
            "migration",
            "comparison/migration",
            "Displacements from the epicenter are projected along 174° and across toward 264°. Circles and crosses show archived and replay square-root peaks at ≥15% relative power. Guide lines show 2, 3 and 4 km/s.",
        )
    entry(
        "point-source",
        "paired/root2/point-source",
        "Square-root response of the native synthetic arm and an independent station-weighted source on the same grid at the native peak time. The plus marks the injection, white encloses half power and cyan marks coastlines. Decibels are relative to the peak in each map at that time.",
    )
    for name, estimator in [("root2", "Square-root"), ("linear", "Linear-power")]:
        fit = pairs["roots"][name]
        result = "passed" if fit["point_source_recovery"]["recovered"] else "failed"
        source = f"paired/{name}/data-and-point-source"
        entry(
            name,
            source,
            f"{estimator} stack. Left shows observed power at {fit['observed_peak_s']:g} s and right the weighted point source at {fit['weighted_point_source_peak_s']:g} s. The plus marks the injection and cyan marks coastlines. Decibels refer to each panel's full-sequence peak, with a −20 dB floor. The one-cell-diagonal and one-frame recovery test {result}.",
        )
        entry(
            name,
            source,
            f"{estimator} stack, {pairs['first_time_s']:g} to {pairs['last_time_s']:g} s relative to origin at six frames per second. Left shows the observations and right the response of a stationary pulse at the plus. Both maps cover the full grid and keep their individual movie-wide power scales. Curves show the global peak histories and the vertical line marks the frame.",
            ".mp4",
        )
    (folder / "captions.md").write_text("# Figures and movies\n\n" + "\n\n".join(gallery) + "\n")
