"""Draw the fixed geographic detail once in an Agg/FFmpeg backprojection movie."""

from matplotlib.animation import FFMpegWriter
from matplotlib.backends.backend_agg import RendererAgg
import numpy as np


class BeamMovieWriter(FFMpegWriter):
    """Replace the two power maps, peak markers, time label and cursor at each second.

    Coastlines and the scale bar must remain visible above the changing power
    maps. Paint them once onto a transparent layer. The array arrows and power
    legend occupy a second foreground layer, above the moving symbols. The
    frame size, image interpolation, map normalization and encoder are the
    same ones used for a complete Matplotlib redraw.
    """

    def __init__(self, *, maps, markers, time_label, cursor, legend, **options):
        super().__init__(**options)
        self.maps = maps
        self.moving = [*markers, time_label, cursor]
        self.map_detail = []
        self.foreground = [legend]
        for image in maps:
            ax = image.axes
            content = [*ax.lines, *ax.texts, *ax.spines.values()]
            for artist in sorted(content, key=lambda a: a.get_zorder()):
                if artist in self.moving:
                    continue
                if artist.get_zorder() < 9:
                    self.map_detail.append(artist)
                else:
                    self.foreground.append(artist)
        self.background = None

    def _fixed_page(self):
        """Draw the page furniture once at the pixel size requested by FFmpeg."""
        self.fig.set_dpi(self.dpi)
        canvas = self.fig.canvas
        artists = self.maps + self.moving + self.map_detail + self.foreground
        visible = [a.get_visible() for a in artists]
        for artist in artists:
            artist.set_visible(False)
        try:
            canvas.draw()
            self.background = canvas.copy_from_bbox(self.fig.bbox)
        finally:
            for artist, previous in zip(artists, visible, strict=True):
                artist.set_visible(previous)

        self.overlays = []
        width, height = canvas.get_width_height()
        for group in (self.map_detail, self.foreground):
            overlay = RendererAgg(width, height, self.dpi)
            overlay.clear()
            for artist in group:
                if artist.get_visible():
                    artist.draw(overlay)
            # Agg buffers count rows downward. draw_image counts them upward.
            self.overlays.append(
                np.ascontiguousarray(np.asarray(overlay.buffer_rgba())[::-1])
            )

    def grab_frame(self, **savefig_kwargs):
        if self.background is None:
            self._fixed_page()
        canvas = self.fig.canvas
        canvas.restore_region(self.background)
        renderer = canvas.get_renderer()
        for image in self.maps:
            image.draw(renderer)
        gc = renderer.new_gc()
        renderer.draw_image(gc, 0, 0, self.overlays[0])
        for artist in self.moving:
            if artist.get_visible():
                artist.draw(renderer)
        renderer.draw_image(gc, 0, 0, self.overlays[1])
        gc.restore()
        # FFMpegWriter consumes an RGBA frame on this pipe in grab_frame().
        self._proc.stdin.write(canvas.buffer_rgba())
