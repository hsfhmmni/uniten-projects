"""Study 2, protocol 2.1.0. Nine deterministic forecasts, H3–H6 and H12.

The caller enforces the calendar and issue-specific source ledger. This module
only receives the allowed data blocks. No fitting, external state or file I/O.
"""
from math import fsum, isfinite
from statistics import median

METHODS = ("S", "G", "A", "P", "E", "F0", "F1", "C0", "C1")


def _series(values):
    if not isinstance(values, (list, tuple)) or len(values) != 37:
        raise ValueError("Expected 37 monthly levels ending at the permitted cutoff")
    if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in values):
        raise ValueError("Expected numeric monthly levels")
    result = tuple(map(float, values))
    if not all(isfinite(x) and x > 0 for x in result):
        raise ValueError("Nonpositive or nonfinite level")
    return result


def _history(blocks, lag, separate):
    if type(lag) is not int or lag not in (2, 3, 4):
        raise ValueError("Unsupported calendar lag")
    if not isinstance(blocks, (list, tuple)) or len(blocks) not in (7, 13, 25):
        raise ValueError("Expected 6, 12 or 24 earlier raw inputs and a current block")
    if type(separate) is not bool or (separate and len(blocks) != 13):
        raise ValueError("The separate correction uses exactly twelve errors")
    history = []
    for index, block in enumerate(blocks):
        if not isinstance(block, (tuple, list)) or len(block) != 2:
            raise ValueError("Expected paired electricity and manufacturing inputs")
        y, i = map(_series, block)
        if history:
            # Sales use the same edition rule at every origin in a call.
            # Dated industrial production can be revised between origins.
            step = lag + 3 if index == len(blocks) - 1 else 1
            if history[-1][0][step:] != y[:-step]:
                raise ValueError("Electricity histories disagree or are misaligned")
        history.append((y, i))
    return history


def _signal(x):
    magnitudes = [abs(x[k] / x[k - 12] - 1.0) for k in range(12, 37)]
    if not all(map(isfinite, magnitudes)):
        raise ArithmeticError("Nonfinite year-on-year magnitude")
    latest = magnitudes[-1]
    smaller = sum(v < latest for v in magnitudes[:-1])
    tied = sum(v == latest for v in magnitudes[:-1])
    return 1.0 - 2.0 * ((smaller + 0.5 * tied) / 24.0)


def _anchors(y, target, cutoff):
    s = y[target - 12]
    g = s * y[cutoff] / y[cutoff - 12]
    if not isfinite(g) or g <= 0.0:
        raise ArithmeticError("Invalid growth anchor")
    return s, g


def _raw(y, i, lag):
    # e has index 36. The nested components need three sales levels only.
    # Index j is the historical target, issued at j-3 with cutoff j-3-lag.
    ls, lg = [], []
    for j in range(25, 37):
        s, g = _anchors(y, j, j - 3 - lag)
        ls.append(abs(y[j] - s))
        lg.append(abs(y[j] - g))
    left, right = fsum(ls), fsum(lg)
    if not isfinite(left + right):
        raise ArithmeticError("Nonfinite loss denominator")
    b = (left - right) / (left + right) if left + right else 0.0
    zy, zi = _signal(y), _signal(i)
    p = 0.5 + 0.25 * b
    s, g = _anchors(y, 36 + lag + 3, 36)
    delta = g - s
    values = {
        "S": s, "G": g, "A": s + 0.5 * delta, "P": s + p * delta,
        "E": s + (p + 0.25 * zy) * delta,
        "F0": s + (p + 0.125 * zy) * delta,
        "F1": s + (p + 0.125 * zy + 0.125 * zi) * delta,
    }
    if not all(map(isfinite, values.values())):
        raise ArithmeticError("Nonfinite raw forecast")
    return values, b, zy, zi, p


def details(blocks, lag, separate=False):
    """Return forecast and audit fields. Call once per eligible issue.

    blocks contains w earlier raw (Y, I) blocks followed by the current
    block. Earlier targets run from e-w+1 through e in ascending order.
    Each block contains two 37-month series, oldest first. Earlier inputs
    must already reflect their correct editions and own cutoff dates.
    """
    histories = _history(blocks, lag, separate)
    # Materialise all raw forecasts before correction. No corrected feedback.
    snapshots = [_raw(y, i, lag) for y, i in histories]
    current, b, zy, zi, p = snapshots[-1]
    observed = histories[-1][0][-(len(histories) - 1):]

    def correction(method):
        return median([target - previous[0][method]
                       for target, previous in zip(observed, snapshots[:-1], strict=True)])

    c0 = correction("F0")
    c1 = correction("F1") if separate else c0
    u0, u1 = current["F0"] + c0, current["F1"] + c1
    if not all(map(isfinite, (c0, c1, u0, u1))):
        raise ArithmeticError("Nonfinite correction")
    return {
        "forecast": {**current, "C0": max(0.0, u0), "C1": max(0.0, u1)},
        "B": b, "Zy": zy, "Zi": zi, "p": p, "shift0": c0, "shift1": c1,
        "floor0": u0 < 0.0, "floor1": u1 < 0.0,
    }


def predict(blocks, lag, separate=False):
    """Return the nine unrounded predictions. For H12 use separate=True."""
    return details(blocks, lag, separate)["forecast"]
