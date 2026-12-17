"""The two most recent earthquakes for the project page: a picture, the W-phase magnitude and links."""

import csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOW_MANY = 2


def table(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def settings(path):
    return {r["quantity"]: r["value"] for r in table(path)}


def newest(repo=REPO, n=HOW_MANY):
    """The newest catalog earthquakes that have a published page with maps."""
    with (repo / "catalog/events.csv").open() as stream:
        events = sorted(csv.DictReader(stream), key=lambda e: e["utc"], reverse=True)
    chosen = []
    for e in events:
        page = repo / "catalog_comparisons" / e["event_name"][:4] / e["event_name"] / "full"
        if (page / "README.md").is_file() and any(page.glob("*_time_integrated.png")):
            chosen.append((e, page))
        if len(chosen) == n:
            break
    return chosen


def largest_array(page):
    """The regional array with the most stations."""
    found = [(int(settings(f)["accepted_stations"]), f.parent)
             for f in page.glob("*_az*/*_settings.tsv")]
    return max(found, key=lambda x: x[0]) if found else (0, None)


def wphase(repo, name):
    """The W-phase magnitude from the longest record: (Mw, minutes)."""
    rows = []
    page = repo / "guides/wphase/events" / name / "README.md"
    if page.is_file():
        for line in page.read_text().splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if line.startswith("| +") and cells[0].endswith("min"):
                value = cells[3].strip("* ")
                if value.replace(".", "", 1).isdigit():
                    rows.append((int(cells[0].strip("+ min")), value))
    return max(rows)[::-1] if rows else None


def strip(folder, event, destination, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from array_strip import draw_maps, draw_smearing_removed, smearing_removed

    four = smearing_removed(folder) is not None
    fig, axes = plt.subplots(1, 4 if four else 3, figsize=(13.8 if four else 10.5, 4.15))
    right = 0.925 if four else 0.905
    fig.subplots_adjust(left=0.04 if four else 0.05, right=right, top=0.80, bottom=0.07, wspace=0.2)
    dots = draw_maps(axes[:3], folder, event)
    if four:
        draw_smearing_removed(axes[3], folder, event, dots.get_clim())
    box = axes[-1].get_position()
    bar = fig.colorbar(dots, cax=fig.add_axes([right + 0.012, box.y0, 0.01 if four else 0.013, box.height]))
    bar.set_label("Time after origin (s)", fontsize=12)
    fig.suptitle(title, fontsize=16, fontweight="bold", y=0.975)
    fig.savefig(destination, dpi=110, facecolor="white")
    plt.close(fig)


def draw_missing(repo=REPO):
    """Draw the picture of each newest earthquake once."""
    from bp_plots import array_name

    for e, page in newest(repo):
        n, folder = largest_array(page)
        image = repo / "latest" / (e["id"] + ".png")
        if folder is None or image.is_file():
            continue
        image.parent.mkdir(exist_ok=True)
        strip(folder, e, image, f"{e['utc'][:10]}   M{float(e['mag']):.1f}   {place(e)}   ·   "
                                f"{array_name(folder.name).split(' (')[0]}, {n} stations")


def place(event):
    """Short name: the part of the USGS title after the distance."""
    from bp_params import event_place

    text = event_place(event["utc"], event["title"].partition(" - ")[2] or event["title"])
    return text.partition(" of ")[2] or text


def section(repo=REPO):
    """Markdown for the project page."""
    from bp_params import SMEARING_REMOVED

    parts = ["## Latest earthquakes"]
    for e, page in newest(repo):
        link = f"{page.relative_to(repo)}/README.md"
        image = repo / "latest" / (e["id"] + ".png")
        w = wphase(repo, e["event_name"])
        line = f"**[M{float(e['mag']):.1f} {place(e)}]({link})** · {e['utc'][:10]} {e['utc'][11:16]} UTC · [All maps and movies]({link})"
        if w:
            line += f" · [W phase: Mw {float(w[0]):.1f}](guides/wphase/events/{e['event_name']}/README.md)"
        parts.append(line + f" · [USGS](https://earthquake.usgs.gov/earthquakes/eventpage/{e['id']})")
        if image.is_file():
            parts.append(f"[![{place(e)}: maps from BP, MUSIC, CS and {SMEARING_REMOVED}](latest/{image.name})]({link})")
    parts.append("*The two newest earthquakes of M7.0 and larger in the catalog. Circles show where each method finds "
                 "the source, second by second. Red oval: 25% of the peak of the array response function, the image of a synthetic point source. "
                 f"{SMEARING_REMOVED}: the BP sources after the deconvolution, sized by strength, in development.* "
                 "[When is each result ready?](#timing-of-results-after-the-origin-time) · "
                 f"[{SMEARING_REMOVED}, compared with the other methods](validation/bp-smearing-removed/README.md)")
    return "\n\n".join(parts)


if __name__ == "__main__":
    draw_missing()
    print(section())
