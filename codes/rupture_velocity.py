"""Epicentral distance through time for isolated rupture peaks on a common source grid."""

from source_time_colors import SOURCE_TIME
import numpy as np
from scipy.stats import theilslopes

from bp_stack import dist_az, KM_PER_DEG


def distance_km(event, lat, lon):
    return dist_az(event["lat"], event["lon"], lat, lon)[0] * KM_PER_DEG


def slope(time, distance):
    """Median pairwise slope with a free intercept, excluding the first ten seconds."""
    t, d = np.asarray(time), np.asarray(distance)
    use = (t > 10) & np.isfinite(d)
    if use.sum() < 5 or np.ptp(t[use]) < 10:
        return None
    rate, intercept, _, _ = theilslopes(d[use], t[use])
    return float(rate), float(intercept), (t[use].min(), t[use].max())


def draw(ax, time, distance, norm, xmax, ymax, *, label=True):
    """Use identical time and distance scales for all methods in an array."""
    ax.set(xlim=(0, xmax), ylim=(0, ymax), xlabel="Time after origin (s)")
    if label:
        ax.set_ylabel("Epicentral distance (km)")
    for speed in (2, 3, 4):
        end = min(0.91 * xmax, 0.87 * ymax / speed)
        ax.plot([0, end], [0, speed * end], color=".76", lw=0.55, zorder=0)
        ax.annotate(
            f"{speed} km/s",
            (end, speed * end),
            xytext=(2, 1),
            textcoords="offset points",
            fontsize=6,
            color=".38",
            bbox=dict(fc="white", ec="none", alpha=0.75, pad=0),
        )
    ax.scatter(
        time,
        distance,
        c=time,
        cmap=SOURCE_TIME,
        norm=norm,
        s=12,
        edgecolor="white",
        linewidth=0.25,
        zorder=3,
    )
    fit = slope(time, distance)
    if fit is not None:
        speed, intercept, span = fit
        ax.plot(
            span,
            intercept + speed * np.array(span),
            "--",
            lw=1,
            color="#34373b",
            label=f"{speed:.1f} km/s" if abs(speed) >= 0.05 else "0.0 km/s",
        )
        ax.legend(
            loc="upper left",
            fontsize=7,
            handlelength=2,
            borderaxespad=0.2,
            facecolor="white",
            edgecolor="none",
            frameon=True,
        )
    else:
        ax.text(
            0.025,
            0.96,
            "Too few peaks for a best fit line",
            va="top",
            transform=ax.transAxes,
            fontsize=7,
            bbox=dict(fc="white", ec="none", alpha=0.87, pad=1),
        )
    ax.tick_params(labelsize=7)
