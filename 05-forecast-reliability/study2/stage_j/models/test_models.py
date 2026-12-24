"""Synthetic model fixtures only. Run python -B -m unittest models.test_models."""
from copy import deepcopy
from math import inf, nan, nextafter
import unittest

from . import METHODS, details, predict


def fixture(lag=3, window=12, tail=(), curved=False):
    # Origins range over w consecutive windows and then the current window.
    final = window - 1 + lag + 3
    y = [float(100 + (k*k if curved else 0)) for k in range(final + 37)]
    if tail:
        y[-len(tail):] = tail
    return [(y[k:k + 37], [100.0]*37) for k in [*range(window), final]]


class ForecastTests(unittest.TestCase):
    def test_constant_zero_losses_all_windows(self):
        for lag in (2, 3, 4):
            for w in (6, 12, 24):
                row = details(fixture(lag, w), lag)
                self.assertEqual(row["forecast"], dict.fromkeys(METHODS, 100.0))
                self.assertEqual((row["B"], row["Zy"], row["Zi"], row["p"]), (0, 0, 0, 0.5))
                self.assertEqual((row["shift0"], row["shift1"]), (0, 0))

    def test_manufacturing_ablation_hand_calculation(self):
        for d in (2, 3, 4):
            blocks = fixture(d, tail=[200])
            self.assertEqual(predict(blocks, d), dict(S=100, G=200, A=150, P=150, E=125,
                                                     F0=137.5, F1=137.5, C0=137.5, C1=137.5))
            blocks[-1][1][-1] = 300
            self.assertEqual(predict(blocks, d), dict(S=100, G=200, A=150, P=150, E=125,
                                                     F0=137.5, F1=125, C0=137.5, C1=125))

    def test_near_tie_is_not_a_tie(self):
        blocks = fixture()
        blocks[-1][1][-1] = nextafter(100.0, inf)
        self.assertEqual(details(blocks, 3)["Zi"], -1.0)
        # Equal-magnitude movement in either direction has the same rank.
        blocks[-1][1][-1] = 50
        a = details(blocks, 3)
        blocks[-1][1][-1] = 150
        self.assertEqual(a, details(blocks, 3))

    def test_nested_growth_clock(self):
        for d in (2, 3, 4):
            # A single spike exactly at the last nested cutoff appears once
            # as a target and once as an input. Ls=100 and Lg=200.
            data = fixture(d, tail=[200]+[100]*(d+3))
            self.assertEqual(details(data, d)["B"], -1.0/3.0)
            later = fixture(d, tail=[200]+[100]*(d+2))
            self.assertEqual(details(later, d)["B"], 0.0)

    def test_signed_median_and_maturity(self):
        # Earlier raw forecasts are all 100. Verify the last target enters,
        # and averaging of the two central residuals, even with a large miss.
        row = details(fixture(3, 6, [101, 102, 103, 104, 5000, 108]), 3)
        self.assertEqual(row["shift0"], 3.5)
        self.assertEqual(row["shift1"], 3.5)
        changed = details(fixture(3, 6, [101, 102, 103, 104, 5000, 99]), 3)
        self.assertEqual(changed["shift0"], 2.5)

    def test_reversal_and_floor(self):
        row = details(fixture(3, 6, [1]*6), 3)
        self.assertEqual(row["shift0"], -99.0)
        self.assertEqual(row["Zy"], 1-2*(19+2.5)/24)
        for k in (0, 1):
            self.assertTrue(row[f"floor{k}"])
            self.assertEqual(row["forecast"][f"C{k}"], 0.0)
            self.assertGreater(row["forecast"][f"F{k}"], 0.0)
        # A +10 shift worsens the error on a sudden downward reversal.
        up = predict(fixture(3, 6, [110]*6), 3)
        self.assertEqual(up["C0"] - up["F0"], 10.0)
        self.assertGreater(abs(80-up["C0"]), abs(80-up["F0"]))

    def test_separate_shift_uses_original_industrial_editions(self):
        data = fixture(curved=True)
        ordinary = details(data, 3)
        for _, series in data[:-1]:
            series[-1] = 400.0
        self.assertEqual(details(data, 3), ordinary)
        aside = details(data, 3, separate=True)
        self.assertGreater(aside["shift1"], ordinary["shift1"])
        self.assertEqual(aside["shift0"], ordinary["shift0"])
        for k in METHODS:
            if k != "C1":
                self.assertEqual(aside["forecast"][k], ordinary["forecast"][k])
        self.assertGreater(aside["forecast"]["C1"], ordinary["forecast"]["C1"])

    def test_signal_identity_and_deterministic_replay(self):
        for d in (2, 3, 4):
            for w in (6, 12, 24):
                data = fixture(d, w, curved=True)
                data[-1][1][-1] = 101.0
                frozen = deepcopy(data)
                row = details(data, d)
                f = row["forecast"]
                self.assertEqual(data, frozen)
                self.assertEqual(f, predict(frozen, d))
                self.assertEqual(tuple(f), METHODS)
                self.assertAlmostEqual(f["F1"]-f["F0"], 0.125*row["Zi"]*(f["G"]-f["S"]))
                self.assertAlmostEqual(f["C1"]-f["C0"], f["F1"]-f["F0"])

    def test_validation_gates(self):
        for invalid in (inf, nan, 0, -2, True, "123", None):
            data = fixture()
            data[0][1][0] = invalid
            with self.assertRaises(ValueError):
                predict(data, 3)
        for lag in (1, 5, 3.0, True):
            with self.assertRaises(ValueError):
                predict(fixture(), lag)
        with self.assertRaises(ValueError):
            predict(fixture(window=6), 3, separate=True)
        with self.assertRaises(ValueError):
            predict(fixture(window=10), 3)
        data = fixture(curved=True)
        data[1], data[2] = data[2], data[1]
        with self.assertRaises(ValueError):
            predict(data, 3)
        data = fixture()
        data[-1][1].append(99999)
        with self.assertRaises(ValueError):
            predict(data, 3)
        data = fixture()
        data[-1][1][0] = 1e-320
        with self.assertRaises(ArithmeticError):
            predict(data, 3)


if __name__ == "__main__":
    unittest.main()
