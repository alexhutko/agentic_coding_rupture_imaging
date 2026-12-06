"""Station symbols on white maps, from indigo through magenta and coral to burnt orange as the fit improves."""

from matplotlib.colors import LinearSegmentedColormap

STATION_CMAP = LinearSegmentedColormap.from_list(
    "station_fit", ["#273487", "#6542a2", "#a03990", "#cb486d", "#df6248", "#df8636"]
)
