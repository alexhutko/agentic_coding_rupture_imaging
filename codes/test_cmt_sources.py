"""The search for several sources must find known ones, and the choice and the grades must follow their rules."""

import unittest

import numpy as np

import cmt_sources as cs
from cmt_inversion import Fit, Records


class SyntheticGreens:
    """Smooth pulses that arrive at 4 km/s, with a different shape for each part of the mechanism."""

    def pulse(self, depth, half):
        return self.bank

    def __init__(self):
        distance = np.arange(10.0, 100.0, 1.0)
        time = np.arange(0.0, 4000.0, 4.0)
        bank = np.zeros((len(distance), 5, 3, len(time)))
        arrival = distance * 111.2 / 4.0
        for k in range(5):
            late = (time[None, :] - arrival[:, None] - 30 * k) / 120
            for c in range(3):
                bank[:, k, c] = (1 + 0.3 * k) * np.exp(-(late**2)) * np.cos(2.2 * late + c + 0.7 * k)
        self.bank = distance, time, np.ascontiguousarray(bank)


def geometry():
    event = dict(lat="0", lon="0", depth_km="30", mag="8.4")
    azimuth = np.linspace(0, 350, 30)
    delta = np.where(np.arange(30) % 2, 45.0, 70.0)
    lat = np.degrees(np.arcsin(np.sin(np.radians(delta)) * np.cos(np.radians(azimuth))))
    lon = np.degrees(np.arctan2(np.sin(np.radians(delta)) * np.sin(np.radians(azimuth)), np.cos(np.radians(delta))))
    time = np.arange(0.0, 3600.0, 4.0)
    return event, Records(
        ids=np.array([f"XX.S{k:02}." for k in range(30)]), sites=np.column_stack((lat, lon)),
        p=np.full(30, 400.0), time=time, zne=np.zeros((30, 3, len(time))), delta=delta, az=azimuth,
        rms=np.ones(30), snr=np.full(30, 50.0), fold=np.arange(30) % 5, ends=np.full(30, 3000.0))


TENSOR = np.array([1.0, -0.2, 0.4, 0.8, 0.1])


class Search(unittest.TestCase):
    def setUp(self):
        self.event, self.records = geometry()
        self.green = SyntheticGreens()
        self.known = [(-40.0, 30.0, 40.0, 30.0, 20.0), (-60.0, 260.0, 120.0, 30.0, 20.0)]
        self.put(np.array([TENSOR, 0.5 * TENSOR]))

    def put(self, tensors):
        fit = Fit(self.event, self.records, self.green, np.arange(30), step=4)
        values = fit.design(self.known) @ tensors.ravel() / fit.w
        index = np.rint((fit.t - self.records.time[0]) / 4).astype(int)
        self.records.zne[fit.s, fit.c, index] = values

    def test_shared_mechanism_is_found(self):
        fit = cs.OneMechanism(self.event, self.records, self.green, np.arange(30))
        tensors, cost = fit.tensors(self.known)
        self.assertLess(cost, 1e-3)
        np.testing.assert_allclose(tensors, [TENSOR, 0.5 * TENSOR], rtol=0.03, atol=0.02)
        # The same direction for both, whatever the data say.
        np.testing.assert_allclose(tensors[0] / np.linalg.norm(tensors[0]), tensors[1] / np.linalg.norm(tensors[1]))

    def test_mechanisms_turn_only_a_little(self):
        other = 0.5 * np.array([0.6, -0.5, 0.9, 0.8, 0.4])
        self.put(np.array([TENSOR, other]))
        shared = cs.OneMechanism(self.event, self.records, self.green, np.arange(30))
        turned = cs.TurnedMechanisms(self.event, self.records, self.green, np.arange(30))
        a, b = shared.tensors(self.known)[0], turned.tensors(self.known)[0]
        self.assertLess(turned.misfit(self.known, b), shared.misfit(self.known, a))
        self.assertLess(np.linalg.norm(b[1] - other), np.linalg.norm(a[1] - other))

    def test_two_sources_are_found_and_chosen(self):
        found = [cs.search(self.event, self.records, self.green, 30.0, 8.3, half, 2, full=False)
                 for half in (-1, 0, 1)]
        models = {name: cs.Model(name, found[0][name], (found[1][name], found[2][name])) for name in found[0]}
        best = cs.choose(models, cs.allowed_move(8.3))
        self.assertEqual(models[best].count, 2)
        for source, known in zip(models[best].all.sources, self.known):
            self.assertLess(np.hypot(*(source[:2] - np.array(known[:2]))), 30)
            self.assertLess(abs(source[2] - known[2]), 8)
        np.testing.assert_allclose(models[best].all.shares, [2 / 3, 1 / 3], atol=0.06)


def model(count, left_out, move=5.0, shares=None, opposite=False, kind="shared"):
    size = np.ones(count) / count if shares is None else np.array(shares)
    tensors = size[:, None] * TENSOR
    if opposite:
        tensors[-1] *= -1
    first = np.column_stack((100.0 * np.arange(count), np.zeros((count, 4))))
    second = first + np.array([move, 0, 0, 0, 0])
    make = lambda s: cs.Solution(s, tensors, left_out, left_out)
    return cs.Model(f"{kind}_{count}", make(first), (make(first), make(second)))


class Rules(unittest.TestCase):
    def choose(self, *models, limit=50.0):
        return cs.choose({m.name: m for m in models}, limit)

    def test_another_source_must_earn_its_place(self):
        self.assertEqual(self.choose(model(1, 0.80), model(2, 0.81)), "shared_1")  # gain too small
        self.assertEqual(self.choose(model(1, 0.80), model(2, 0.83)), "shared_2")
        self.assertEqual(self.choose(model(1, 0.80), model(2, 0.90, move=60)), "shared_1")  # not steady
        self.assertEqual(self.choose(model(1, 0.80), model(2, 0.90, move=60), limit=100), "shared_2")
        self.assertEqual(self.choose(model(1, 0.80), model(2, 0.90, shares=(0.96, 0.04))), "shared_1")  # too small

    def test_turning_must_beat_the_shared_mechanism(self):
        one, two = model(1, 0.80), model(2, 0.85)
        self.assertEqual(self.choose(one, two, model(2, 0.86, kind="turned")), "shared_2")
        self.assertEqual(self.choose(one, two, model(2, 0.88, kind="turned")), "turned_2")

    def test_grades(self):
        grade = lambda m, stations=40, gap=40, limit=50.0: cs.grade(m, stations, gap, limit)[0]
        self.assertEqual(grade(model(1, 0.9)), "A")
        self.assertEqual(grade(model(1, 0.69)), "B")
        self.assertEqual(grade(model(1, 0.49)), "C")
        self.assertEqual(grade(model(1, 0.9, move=26)), "B")
        self.assertEqual(grade(model(1, 0.9, move=51)), "C")
        self.assertEqual(grade(model(1, 0.69, move=51)), "D")
        self.assertEqual(grade(model(1, 0.9), stations=24), "B")
        self.assertEqual(grade(model(1, 0.9), gap=91), "B")
        letter, reasons = cs.grade(model(2, 0.9, shares=(0.7, 0.3), opposite=True), 40, 40, 50.0)
        self.assertEqual((letter, reasons), ("B", ["sources partly cancel"]))

    def test_halves_alternate_around_the_earthquake(self):
        half = cs.halves(np.array([350.0, 10.0, 200.0, 90.0]))
        self.assertEqual(list(half), [1, 0, 0, 1])
        self.assertEqual(cs.largest_gap(np.array([350.0, 10.0, 200.0, 90.0])), 150.0)


if __name__ == "__main__":
    unittest.main()
