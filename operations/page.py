"""Write results/<id>/index.html for each earthquake, and results/index.html, the list of all of them.

Plain HTML files: open them in a browser, or let a web server show the results folder.
"""
import csv
from html import escape
import os
import time

import events
import settings

STYLE = """<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<style>body{font:17px/1.45 sans-serif;max-width:1100px;margin:1.5em auto;padding:0 1em;color:#222}
img{max-width:100%;border:1px solid #ccc}table{border-collapse:collapse}td,th{padding:.3em .8em;border-bottom:1px solid #ddd;
text-align:left}.note{background:#e8f1fb;padding:.6em 1em}</style>
"""
# Figures shown on the page of an earthquake, in this order, with one caption for each type.
FIGURES = (
    ("images", "*_time_integrated.png", "Rupture images summed over time",
     "Columns: BP, MUSIC and compressive sensing (CS), from the same P waves. Rows: arrays. Dots: isolated peaks, colored by "
     "time after the origin. Red oval: image of a synthetic point source, at 25% of its peak; details smaller than it are not resolved."),
    ("images", "*_rupture_velocity.png", "Distance from the epicenter against time",
     "Lines show constant apparent rupture speeds."),
    ("images", "*_deconvolved.png", "BP smearing removed, beside BP (in development)",
     "The BP sources after the smearing of the array is taken out."),
    ("images", "*_equal_and_quality_weighted_arrays.png", "Arrays combined", "Source positions from all arrays together."),
    ("images", "*_station_arrays.png", "Stations", "Gray: stations whose records were rejected."),
    ("wphase", "*_W_phase_station_fits.png", "W phase: recorded and computed long-period waves",
     "One moment tensor for the whole earthquake."),
    ("multi-cmt", "*.png", "Several moment tensors (multi-CMT)", "When and where moment was released, from 90 minutes of long-period waves."),
)
STEPS = (("images", "BP, MUSIC and CS images"), ("wphase_30", "first W phase (30 min of records)"),
         ("wphase_45", "W phase (45 min of records)"), ("multi-cmt", "several moment tensors"),
         ("final_images", "images made again"))


def save(path, text):
    part = path.with_name(f"{path.name}.{os.getpid()}.part")
    part.write_text(text)
    os.replace(part, path)


def w_phase_magnitude(results):
    """(Mw, minutes of records, stations) from the longest record that gave a result, or None."""
    table = results / "wphase/magnitudes.tsv"
    if not table.is_file():
        return None
    with table.open() as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r.get("Mw")]
    if not rows:
        return None
    best = max(rows, key=lambda r: int(r["minutes"]))
    return f"{float(best['Mw']):.1f}", best["minutes"], best["stations"]


def status_rows(e):
    """(step, words) for each step that has started."""
    out = []
    for step, words in STEPS:
        r = events.read(events.folder(e["id"]) / (step + ".json"))
        if not r:
            continue
        if r["result"] == "ok":
            age = (r["ended"] - events.datetime.fromisoformat(e["utc"]).timestamp()) / 60
            text = f"finished {time.strftime('%Y-%m-%d %H:%M', time.gmtime(r['ended']))} UTC"
            text += f", {age:.0f} minutes after the earthquake" if age < 1440 else ""
            text += f"; took {(r['ended'] - r['started']) / 60:.0f} min"
        elif r["result"] == "failed":
            text = f"failed {r['attempts']} times: {r['why']}"
        else:
            text = "running, or stopped before it ended"
        out.append((words, text))
    return out


def earthquake_page(e):
    results = settings.RESULTS_DIR / e["id"]
    utc = e["utc"][:19].replace("T", " ")
    title = f"M{e['mag']:.1f} {events.place_name(e)}"
    mw = w_phase_magnitude(results)
    html = [STYLE, f"<title>{escape(title)}</title><p><a href='../index.html'>All earthquakes</a></p>",
            f"<h1>{escape(title)}</h1><p>{utc} UTC · {e['lat']:.2f}°, {e['lon']:.2f}° · {e['depth_km']:.0f} km deep · "
            f"<a href='https://earthquake.usgs.gov/earthquakes/eventpage/{e['id']}'>USGS page</a> · USGS {escape(e['mag_type'])} {e['mag']:.1f}"
            + (f" · <b>W phase here: Mw {mw[0]}</b> ({mw[1]} min of records, {mw[2]} stations)" if mw else "") + "</p>",
            "<p class='note'>Made automatically and not reviewed. The methods are still in development. Trust most what several "
            "arrays and methods show alike.</p>"]
    first = events.read(events.folder(e["id"]) / "images.json", {})
    final = events.read(events.folder(e["id"]) / "final_images.json", {})
    used = final if final.get("result") == "ok" else first
    if used.get("result") == "ok" and events.changed(e, used["event"]):
        html.append(f"<p class='note'><b>USGS has changed the origin since these images were made</b> with M{used['event']['mag']:.1f}, "
                    f"{used['event']['lat']:.2f}°, {used['event']['lon']:.2f}°, {used['event']['depth_km']:.0f} km.</p>")
    n = used.get("stations")
    if n:
        failed = n["unanswered"] > settings.REPEAT_IF_UNANSWERED * n["wanted"]
        html.append(f"<p{' class=note' if failed else ''}>Stations between 30° and 90°: {n['wanted']} wanted, {n['received']} sent P waves, "
                    f"{n['no_data']} had no data, {n['unanswered']} got no answer from their data center."
                    + (" <b>Many downloads failed, so arrays are missing.</b>" if failed else "") + "</p>")
    for folder, pattern, heading, caption in FIGURES:
        pictures = sorted((results / folder).glob(pattern))
        if pictures:
            html.append(f"<h2>{heading}</h2><p>{caption}</p>")
            for p in pictures:
                link = f"{folder}/{p.name}"
                html.append(f"<p><a href='{link}'><img src='{link}' alt='{escape(heading)}'></a></p>")
    html.append("<h2>Every figure, movie and table</h2><ul>")
    for folder in sorted(p for p in results.iterdir() if p.is_dir() and not p.name.endswith(".unfinished")):
        here = [folder, *sorted(p for p in folder.rglob("*") if p.is_dir())]
        for sub in here:
            files = sorted(p for p in sub.iterdir() if p.suffix in (".png", ".pdf", ".mp4", ".tsv"))
            if files:
                name = sub.relative_to(results)
                links = " · ".join(f"<a href='{p.relative_to(results)}'>{escape(p.name.replace(events.name(e) + '_', ''))}</a>" for p in files)
                html.append(f"<li><b>{escape(str(name))}</b>: {links}</li>")
    html.append("</ul><h2>Steps</h2><table>")
    html += [f"<tr><td>{a}</td><td>{escape(b)}</td></tr>" for a, b in status_rows(e)]
    html.append("</table><p>Seismograms: EarthScope, ORFEUS/EIDA, SCEDC, NCEDC and other FDSN data centers; the networks are listed in "
                "the station tables. Earthquake: USGS ComCat. Methods and references: REFERENCES.md in the program folder.</p>")
    save(results / "index.html", "\n".join(html) + "\n")


def write():
    settings.RESULTS_DIR.mkdir(exist_ok=True)
    rows = []
    for e in events.all_known():
        results = settings.RESULTS_DIR / e["id"]
        if not results.is_dir():
            continue
        earthquake_page(e)
        mw = w_phase_magnitude(results)
        ready = [name for folder, name in (("images", "images"), ("wphase", "W phase"), ("multi-cmt", "multi-CMT")) if (results / folder).is_dir()]
        rows.append(f"<tr><td>{e['utc'][:16].replace('T', ' ')}</td><td><a href='{e['id']}/index.html'>M{e['mag']:.1f} "
                    f"{escape(events.place_name(e))}</a></td><td>{mw[0] if mw else ''}</td><td>{', '.join(ready) or 'nothing yet'}</td></tr>")
    save(settings.RESULTS_DIR / "index.html", STYLE + "<title>Rupture imaging</title><h1>Large earthquakes, newest first</h1>"
         f"<p>Written {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC. Made automatically and not reviewed.</p>"
         "<table><tr><th>UTC</th><th>Earthquake (USGS magnitude)</th><th>W-phase Mw here</th><th>Ready</th></tr>" + "\n".join(rows) + "</table>\n")


if __name__ == "__main__":
    write()
