"""Colors and circle size for seconds after origin, the same in all rupture maps and movies."""

from matplotlib import colormaps
from matplotlib.colors import ListedColormap

# Turbo runs from dark blue through green and yellow to dark red. It stays bright on
# top of the power maps. Investigator's choice of December 11, 2026.
SOURCE_TIME = ListedColormap(colormaps["turbo"].colors, name="rupture_source_time")

# Circles are 1.5 times as wide as before December 11, 2026, with a thin black edge.
DOT_AREA = 2.25
DOT_EDGE = dict(edgecolors="black", linewidths=0.45)
