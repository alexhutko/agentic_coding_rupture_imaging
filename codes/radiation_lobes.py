"""Locate coherent radiation by the area enclosed by a spatial contour.

Follow the centroid of the connected lobe containing the maximum. Retain its
width, competing lobes, boundary contact and signal level separately. This
lets a reader distinguish migration from a change between two broad lobes.
"""

import numpy as np
from scipy import ndimage
from scipy.spatial import ConvexHull
from contourpy import contour_generator

from bp_stack import KM_PER_DEG


# Coordinates on the same local tangent plane as the source search grid.
def grid_axes(geometry, event):
    _, _, lat, lon = geometry
    return (
        (lon - event["lon"]) * KM_PER_DEG * np.cos(np.radians(event["lat"])),
        (lat - event["lat"]) * KM_PER_DEG,
    )


HEADER = (
    "trial",
    "method",
    "source_time_s",
    "contour_fraction",
    "relative_height",
    "east_km",
    "north_km",
    "area_km2",
    "rival_fraction",
    "touches_boundary",
)
OUTLINE = ("method", "source_time_s", "vertex", "east_km", "north_km")


def lobe(field, valid, inside, xy, fraction):
    """Area centroid and strongest disjoint rival at this fraction of the map maximum."""
    peak = field.max()
    if peak <= 0:
        return None
    labels, count = ndimage.label(
        valid & (field >= fraction * peak), structure=np.ones((3, 3))
    )
    primary = labels.flat[field.argmax()]
    mask = labels == primary
    iy, ix = np.nonzero(mask)
    x, y = xy
    rival = (
        field[(labels != primary) & (labels != 0)].max() / peak if count > 1 else 0.0
    )
    dx, dy = abs(x[1] - x[0]), abs(y[1] - y[0])
    return (
        x[ix].mean(),
        y[iy].mean(),
        mask.sum() * dx * dy,
        rival,
        int(np.any(~inside[mask])),
    ), mask


def outline(mask, xy):
    """Exterior of the connected lobe, simplified only for plotting on the 2 km grid."""
    lines = contour_generator(x=xy[0], y=xy[1], z=mask.astype(float)).lines(0.5)
    if not lines:
        return []
    line = max(lines, key=len)
    stride = max(1, len(line) // 100)
    return np.vstack((line[:-1:stride], line[-1]))


def measure_lobes(fields, names, floors, times, geometry, event, valid, arf, trial):
    """Keep compact measurements and baseline half-height outlines, never the grid history."""
    xy = grid_axes(geometry, event)
    shape = (len(xy[1]), len(xy[0]))
    valid = valid.reshape(shape)
    inside = ndimage.binary_erosion(valid, structure=np.ones((3, 3)))
    response = np.where(valid, arf.reshape(shape), 0.0)
    _, mask = lobe(response, valid, inside, xy, 0.50)
    iy, ix = np.nonzero(mask)
    # The hull vertices recover the full projected width along any chosen strike.
    pts = np.column_stack((xy[0][ix], xy[1][iy]))
    if len(pts) > 2 and np.linalg.matrix_rank(pts - pts[0]) == 2:
        pts = pts[ConvexHull(pts).vertices]
    resp = [(trial, *p, int(np.any(~inside[mask]))) for p in pts]
    rows, paths = [], []
    for name, field, floor in zip(names, fields, floors, strict=True):
        if name not in ("second_root_BP", "MUSIC", "CS"):
            continue
        highest = np.max(field[:, valid.ravel()]) - floor
        for t, raw in zip(times, field, strict=True):
            image = np.where(valid, np.maximum(raw.reshape(shape) - floor, 0.0), 0.0)
            rel = image.max() / highest if highest > 0 else 0.0
            for level in (0.40, 0.50, 0.60):
                found = lobe(image, valid, inside, xy, level)
                if found is None:
                    rows.append(
                        (trial, name, t, level, rel, np.nan, np.nan, 0.0, 0.0, 1)
                    )
                    continue
                measurements, mask = found
                rows.append((trial, name, t, level, rel, *measurements))
                if (
                    trial == "common"
                    and level == 0.50
                    and rel >= 0.05
                    and not measurements[-1]
                ):
                    paths.extend(
                        (name, t, j, *p) for j, p in enumerate(outline(mask, xy))
                    )
    return rows, paths, resp
