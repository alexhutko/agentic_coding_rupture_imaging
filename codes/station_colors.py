"""Station symbols on white maps, from light teal to dark blue as the fit improves."""

from matplotlib.colors import LinearSegmentedColormap

STATION_CMAP = LinearSegmentedColormap.from_list(
    "station_fit", ["#68a6ad", "#43899f", "#306989", "#26496e", "#19274e"]
)
