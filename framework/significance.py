"""
significance.py  -  is one forecast really better, or just luckier?

Any project in this repository can use it.

The Diebold-Mariano test looks at the misses of two methods month by month. If
one method is usually better by a steady amount, the difference is probably
real. If the advantage jumps up and down, it may be luck.

The answer is a p-value: the chance of seeing a difference at least this big if
the two methods were really equally good. Below 5% is usually called significant.

With few months the plain test finds "differences" too easily. Harvey,
Leybourne and Newbold (1997) corrected it for small samples, and we use that.

Sources
  Diebold and Mariano (1995), https://doi.org/10.1080/07350015.1995.10524599
  Harvey, Leybourne and Newbold (1997),
  https://doi.org/10.1016/S0169-2070(96)00719-4
"""

import math                        # square roots
from collections import namedtuple  # a small labelled bundle of results

import numpy as np                 # fast maths on lists of numbers
from scipy import stats            # knows the shape of the t distribution

Result = namedtuple("Result", "difference statistic p_value")


def diebold_mariano(loss_a, loss_b, horizon=1):
    """Compare two methods. A negative difference means A has smaller misses.

    loss_a, loss_b: the size of each miss, in the same month order
    horizon:        how many months ahead the forecasts were made
    """
    gap = np.asarray(loss_a, float) - np.asarray(loss_b, float)
    n = len(gap)                                       # number of months
    average = gap.mean()                               # the typical advantage
    centred = gap - average                            # ups and downs around it
    # Forecasts made h months ahead overlap, so neighbouring misses are alike.
    # The spread therefore also counts links up to h - 1 months apart.
    spread = sum((centred[lag:] * centred[:n - lag]).sum() / n * (1 if lag == 0 else 2)
                 for lag in range(horizon))
    if spread <= 0:                                    # can happen by chance when
        return Result(average, math.nan, math.nan)     # h is large: no valid answer
    statistic = average / math.sqrt(spread / n)        # the Diebold-Mariano number
    # The small-sample correction makes the number a little smaller.
    correction = (n + 1 - 2 * horizon + horizon * (horizon - 1) / n) / n
    statistic *= math.sqrt(correction)
    p_value = 2 * stats.t.sf(abs(statistic), df=n - 1)  # both directions count
    return Result(average, statistic, p_value)


def holm(p_values):
    """Make p-values stricter, because many tests give more chances for luck.

    Holm's method multiplies the smallest p-value by the number of tests, the
    next one by one less, and so on. A missing p-value stays missing.
    """
    p = np.asarray(p_values, float)
    result = np.full(len(p), np.nan)                   # start with "missing"
    valid = np.flatnonzero(~np.isnan(p))               # positions with a value
    highest = 0.0                                      # a later one is never smaller
    for place, index in enumerate(valid[np.argsort(p[valid])]):
        highest = max(highest, min(1.0, p[index] * (len(valid) - place)))
        result[index] = highest
    return result
