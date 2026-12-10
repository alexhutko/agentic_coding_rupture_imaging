"""The arrow toward the array lies on top, over a small half-transparent box."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import bp_plots


def test_box_is_under_the_arrow_and_only_a_little_larger():
    for az in (0, 45, 90, 200, 345):
        fig, ax = plt.subplots()
        bp_plots.array_arrow(ax, az, "")
        (box,) = ax.patches
        arrow = next(t for t in ax.texts if getattr(t, "arrow_patch", None))
        assert box.get_alpha() == 0.5
        assert box.get_zorder() < arrow.get_zorder()
        tail, tip = arrow.get_position(), arrow.xy
        for k, low, size in ((0, box.get_x(), box.get_width()), (1, box.get_y(), box.get_height())):
            span = abs(tip[k] - tail[k])
            assert low < min(tip[k], tail[k]) and low + size > max(tip[k], tail[k])
            assert size <= span + 0.05
        plt.close(fig)
