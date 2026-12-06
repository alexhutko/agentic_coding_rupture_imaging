"""Common legend for seconds after origin in the rupture maps and movies."""

import numpy as np
from matplotlib import colormaps
from matplotlib.colors import LinearSegmentedColormap

# The Sumatra comparison used viridis through its green range, then orange and red.
_early = colormaps["viridis"]
SOURCE_TIME = LinearSegmentedColormap.from_list(
    "rupture_source_time",
    [(v, _early(v)) for v in np.linspace(0, 0.75, 48)]
    + [(0.87, "#f3a743"), (1.0, "#cf2029")],
)
