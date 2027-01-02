"""Use a larger first line for an earthquake title and keep the array details underneath."""

from matplotlib import rcParams
from matplotlib.transforms import Bbox


def heading(fig, text, **style):
    """Place an event heading above its subtitle and fit each line to the figure width."""
    text = str(text)
    original_size = style.pop(
        "fontsize", style.pop("size", rcParams["figure.titlesize"])
    )
    position = style.pop("y", 0.98)
    first, newline, rest = text.partition("\n")
    artist = fig.suptitle(first, y=position, fontsize=original_size, **style)
    renderer = fig.canvas.get_renderer()
    base = artist.get_fontsize()

    def fit(line, target):
        line.set_fontsize(target)
        extent = line.get_window_extent(renderer)
        if extent.width > 0.96 * fig.bbox.width:
            line.set_fontsize(target * 0.96 * fig.bbox.width / extent.width)
        return line.get_window_extent(renderer)

    first_bounds = fit(artist, base + (1.8 if newline else 0.8))
    bounds = first_bounds
    if newline:
        top = first_bounds.transformed(fig.transFigure.inverted()).y0 - 0.0015
        sub = fig.text(
            artist.get_position()[0],
            top,
            rest,
            ha=artist.get_ha(),
            va="top",
            color=artist.get_color(),
            fontsize=base,
        )
        sub_bounds = fit(sub, min(base, artist.get_fontsize() / 1.14))
        bounds = Bbox.union([first_bounds, sub_bounds])
    return bounds.transformed(fig.transFigure.inverted())
