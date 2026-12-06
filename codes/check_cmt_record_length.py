"""Predict early W phases and nine-hour mantle waves with each frozen Sumatra source model.

Use only new three-component stations shared by the two recording windows. No
tensor is re-estimated on these observations. Each column of the comparison
therefore ranks both models against exactly the same samples and station gains.
"""

from figure_titles import heading as figure_heading
import argparse
from pathlib import Path

from source_time_colors import SOURCE_TIME
import numpy as np
from cmt_inversion import Fit, Greens, KM, UNIT_MOMENT, geometry, read_records
from compare_cmt_arrays import settings, rows
from run_multi_cmt import reference_event, table


def compare(root, greens):
    event = reference_event("Sumatra")
    folders = [root / "source-tests/Sumatra", root / "events/Sumatra"]
    files = ["Sumatra_first_hour_independent.npz", "Sumatra_new_stations_displacement.npz"]
    windows = ["W", "orbits"]
    obs = [read_records(folder / file, event, (200, 500), mode)
           for folder, file, mode in zip(folders, files, windows, strict=True)]
    training = np.array([[float(s["latitude"]), float(s["longitude"])]
                         for folder in folders for s in rows(folder / "stations.tsv")])
    shared = set(obs[0].ids) & set(obs[1].ids)
    shared = sorted(sid for sid in shared if min(geometry(*obs[0].sites[list(obs[0].ids).index(sid)], training)[0]) * KM >= 2)
    if not shared:
        raise ValueError("No shared independent stations in both windows")
    scores = []
    for mode, data in zip(windows, obs, strict=True):
        indices = np.array([list(data.ids).index(sid) for sid in shared])
        fit = Fit(event, data, Greens(greens, (200, 500), mode == "orbits"), indices,
                  step=32 if mode == "orbits" else 12)
        for model_window, folder in zip(windows, folders, strict=True):
            choice = settings(folder / "settings.tsv")["preferred"]
            src = [s for s in rows(folder / "centroids.tsv") if s["model"] == choice]
            pos = np.array([[float(s[k]) for k in ("east_km","north_km","centroid_s","depth_km","half_duration_s")] for s in src])
            mt = np.array([[float(s[k+"_Nm"]) / UNIT_MOMENT for k in ("Mrr","Mtt","Mrt","Mrp","Mtp")] for s in src])
            scores.append((mode, model_window, choice, len(shared), f"{fit.misfit(pos, mt):.5f}", ",".join(shared)))
    table(folders[0] / "common_station_predictions.tsv",
          "observed_window model_window model N_stations relative_residual_energy stations", scores)


def figure(root):
    """Use common map bounds and time and moment scales for the three Sumatra solutions."""
    import matplotlib.pyplot as plt
    from cmt_figures import region, mechanism_symbols, size_mechanisms, bounds, caption, save
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    early, late = root / "source-tests/Sumatra", root / "events/Sumatra"
    sets = []
    for folder, model in ((early, settings(early/"settings.tsv")["preferred"]),
                          (late, settings(late/"settings.tsv")["preferred"]),
                          (late, "published_double_couples")):
        sets.append([r for r in rows(folder/"centroids.tsv") if r["model"] == model])
    xy = [np.array([[float(r["east_km"]),float(r["north_km"])] for r in data]) for data in sets]
    ext = bounds(np.vstack(xy))
    biggest = max(float(r["scalar_moment_Nm"]) for model in sets for r in model)
    counts = [settings(folder / "settings.tsv")["stations"] for folder in (early, late)]
    titles = (f"W phase, first hour (N={counts[0]})", f"Mantle waves, nine hours (N={counts[1]})",
              "Tsai et al. (2005; N=81)")
    fig, axes = plt.subplots(1,3,figsize=(10.9,5.0))
    fig.subplots_adjust(left=.075,right=.975,top=.82,bottom=.34,wspace=.38)
    figure_heading(fig, "2004-12-26 M9.1 Sumatra–Andaman  ·  Subevent mechanisms and centroid times", fontsize=14, y=.96)
    norm=Normalize(0,500);cmap=SOURCE_TIME
    for i,(ax, model, centers, title) in enumerate(zip(axes, sets, xy, titles, strict=True)):
        region(ax,3.295,95.982,ext)
        if i: ax.set_ylabel("")
        t=np.array([float(r["centroid_s"]) for r in model])
        m=np.array([float(r["scalar_moment_Nm"]) for r in model])
        tensors=np.array([[float(r[k+"_Nm"]) for k in ("Mrr","Mtt","Mpp","Mrt","Mrp","Mtp")] for r in model])
        symbols=mechanism_symbols(ax,tensors,centers,cmap(norm(t)))
        size_mechanisms(symbols,m/biggest,(ext[1]-ext[0])*.175)
        ax.set_title(title+f"\n{len(m)} centroids  ·  {m.sum()/1.e22:.2f} × 10²² N m", fontsize=9)
        ax.tick_params(labelsize=7)
    cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=fig.add_axes([.32,.197,.36,.023]),orientation="horizontal")
    cb.set_label("Centroid time after origin (s)",fontsize=9)
    caption(fig,"Lower-hemisphere beachballs show the deviatoric mechanisms. Area is proportional to scalar moment on the same scale in all panels. The first-hour fit's northernmost centroid moves 1,131 km when fitted to separate stations.")
    save(fig,early,"Sumatra_first_hour_nine_hours_and_Tsai")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("greens", type=Path)
    parser.add_argument("--results", type=Path, default=Path("validation/multi-cmt"))
    args = parser.parse_args()
    compare(args.results, args.greens)
    figure(args.results)
