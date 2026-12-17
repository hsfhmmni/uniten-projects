"""
test_significance.py  -  checks the Diebold-Mariano test.

Run from the repository's main folder with:
    python framework/tests/test_significance.py
"""

import math                        # square roots
import sys                         # lets us point Python at the framework folder
from pathlib import Path           # handles folder paths

import numpy as np                 # fast maths on lists of numbers
from scipy import stats            # an independent, well-tested library

# Let Python find significance.py.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from significance import diebold_mariano, holm  # the functions being tested

generator = np.random.default_rng(1)           # fixed random numbers
A = np.abs(generator.normal(1.0, 1.0, 36))     # made-up misses of method A
B = np.abs(generator.normal(1.6, 1.0, 36))     # made-up misses of method B


def test_one_step_ahead():
    """One month ahead, the corrected test is exactly a paired t-test."""
    ours = diebold_mariano(A, B)
    known = stats.ttest_rel(A, B)              # worked out by the scipy library
    assert math.isclose(ours.statistic, known.statistic)
    assert math.isclose(ours.p_value, known.pvalue)


def test_by_hand():
    """Two months ahead, with numbers small enough to check by hand."""
    # Gaps: 1, 2, 3, 2. Average 2. Around it: -1, 0, 1, 0.
    # Spread at lag 0: (1 + 0 + 1 + 0) / 4 = 0.5. At lag 1: 0 / 4 = 0.
    # Statistic: 2 / sqrt(0.5 / 4) = 5.6569.
    # Correction: sqrt((4 + 1 - 4 + 2 / 4) / 4) = sqrt(0.375) = 0.61237.
    result = diebold_mariano([1, 2, 3, 2], [0, 0, 0, 0], horizon=2)
    assert math.isclose(result.statistic, 5.656854 * 0.612372, rel_tol=1e-5)


def test_direction_and_missing():
    """Swapping the methods flips the sign. An impossible spread is not hidden."""
    assert math.isclose(diebold_mariano(A, B, 3).statistic, -diebold_mariano(B, A, 3).statistic)
    zigzag = diebold_mariano([1, -1] * 10, [0] * 20, horizon=2)   # negative spread
    assert math.isnan(zigzag.p_value)


def test_holm():
    """A textbook-sized example: 0.01, 0.04 and 0.03 become 0.03, 0.06, 0.06."""
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    assert np.isnan(holm([0.01, np.nan])[1])   # missing stays missing


if __name__ == "__main__":     # true only when this file is run directly
    for test in (test_one_step_ahead, test_by_hand, test_direction_and_missing, test_holm):
        test()                                 # stops with an error if it fails
        print(f"passed: {test.__name__}")
