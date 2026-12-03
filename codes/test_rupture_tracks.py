"""Known positions for the common-station rupture-track measurements."""

import unittest
import numpy as np
from scipy import ndimage

from compare_rupture_tracks import METHODS, anchor, basis, characterize
from radiation_lobes import lobe


class RadiationTracks(unittest.TestCase):
    def test_broadening_boundary_and_separate_arrival(self):
        axis = np.arange(-40, 41, 2)
        x, y = np.meshgrid(axis, axis)
        valid = np.ones(x.shape, bool)
        inside = ndimage.binary_erosion(valid, structure=np.ones((3, 3)))
        for width in (3, 6):
            image = np.exp(-((x - 10) ** 2 + (y + 6) ** 2) / (2 * width**2))
            measured, _ = lobe(image, valid, inside, (axis, axis), 0.5)
            np.testing.assert_allclose(measured[:2], (10, -6), atol=1.0e-10)
            self.assertEqual(measured[-1], 0)
        second = 0.9 * np.exp(-((x + 20) ** 2 + (y - 12) ** 2) / 18)
        measured, _ = lobe(image + second, valid, inside, (axis, axis), 0.5)
        self.assertAlmostEqual(measured[3], 0.9, places=4)
        edge = np.exp(-((x - 40) ** 2 + y**2) / 50)
        self.assertEqual(lobe(edge, valid, inside, (axis, axis), 0.5)[0][-1], 1)

    def test_constant_offset_and_unconfirmed_late_jump(self):
        times = np.arange(0.0, 61.0, 5.0)
        data = {
            m: {
                t: dict(
                    east_km=2.5 * t + 37 * k,
                    north_km=-60 * k,
                    relative_height=1.0 - abs(t - 15) / 100,
                    touches_boundary=0,
                    rival_fraction=0,
                )
                for t in times
            }
            for k, m in enumerate(METHODS)
        }
        pin = anchor(list(data.values()), 0.05)
        self.assertEqual(pin, 15)
        data["MUSIC"][60.0]["north_km"] += 180.0
        _, _, _, speeds, fit, decision = characterize(
            data, times, pin, basis(90), (15, 20, 0), True
        )
        self.assertFalse(fit[-1])
        np.testing.assert_allclose(speeds, (2.5, 2.5))
        self.assertEqual(decision, "resolved forward migration")
        for name in METHODS:
            for r in data[name].values():
                r["touches_boundary"] = 1
        self.assertIsNone(anchor(list(data.values()), 0.05))


if __name__ == "__main__":
    unittest.main()
