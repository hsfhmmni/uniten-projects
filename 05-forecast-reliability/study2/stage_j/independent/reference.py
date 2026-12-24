"""Calendar-based, independent Study 2 reference. No production or source imports."""
from math import fsum, isfinite


def _unroll(blocks, lag, separate):
    """Use issue zero as time origin. Every integer is a calendar month offset."""
    length = len(blocks)-1
    if lag not in (2, 3, 4) or length not in (6, 12, 24) or (separate and length != 12):
        raise ValueError('outside supported calendar')
    matured = tuple(range(-lag-length+1, 1-lag))
    levels = {}
    vintages = {}
    for (energy, index), target in zip(blocks, matured+(3,), strict=True):
        cutoff = target-3-lag
        vintage = {}
        for month, y, x in zip(range(cutoff-36, cutoff+1), energy, index, strict=True):
            if not (isfinite(x) and isfinite(y) and x > 0 and y > 0):
                raise ValueError('invalid input level')
            if levels.setdefault(month, float(y)) != y:
                raise ValueError('inconsistent sales edition')
            vintage[month] = float(x)
        vintages[target] = vintage
    return levels, vintages, matured


def _signal(values, end):
    annual = {t: abs(values[t]/values[t-12]-1) for t in range(end-24, end+1)}
    # Equivalent rank from the counts on either side, leaving ties neutral.
    high = sum(annual[t] > annual[end] for t in annual)
    low = sum(annual[t] < annual[end] for t in annual)
    return (high-low)/24


def inspect(blocks, lag, separate=False):
    sales, vintages, feedback = _unroll(blocks, lag, separate)

    def seasonal(j):
        return sales[j-12]

    def growth(j):
        k = j-3-lag
        return seasonal(j)*sales[k]/sales[k-12]

    def raw(j):
        k = j-3-lag
        penalties = {}
        for f in (seasonal, growth):
            penalties[f] = fsum(abs(sales[m]-f(m)) for m in range(k-11, k+1))
        loss = penalties[seasonal]+penalties[growth]
        b = (penalties[seasonal]-penalties[growth])/loss if loss else 0.
        p = .5 + b/4
        y, i = _signal(sales, k), _signal(vintages[j], k)
        s, g = seasonal(j), growth(j)
        bases = {'S': s, 'G': g}
        for code, w in [('A', .5), ('P', p), ('E', p+y/4), ('F0', p+y/8),
                        ('F1', p+y/8+i/8)]:
            bases[code] = s+w*(g-s)
        return bases, b, y, i

    bases, b, zy, zi = raw(3)
    records = {j: raw(j)[0] for j in feedback}
    shifts, floors = [], []
    for number, code in enumerate(('F0', 'F1')):
        source = code if separate else 'F0'
        errors = sorted(sales[j]-records[j][source] for j in feedback)
        n = len(errors)//2
        correction = (errors[n-1]+errors[n])/2
        shifts.append(correction)
        candidate = bases[code]+correction
        floors.append(candidate < 0)
        bases['C'+str(number)] = max(candidate, 0.)
    return dict(forecast=bases, B=b, Zy=zy, Zi=zi, p=.5+b/4,
                shift0=shifts[0], shift1=shifts[1], floor0=floors[0], floor1=floors[1])


def reference(blocks, lag, separate=False):
    """Return the nine forecasts for a single externally supplied legal history."""
    return inspect(blocks, lag, separate)['forecast']


def assert_matches(blocks, lag, separate, forecasts):
    """Fail closed on missing keys or numerical disagreement beyond binary64 tolerance."""
    from math import isclose
    expected = reference(blocks, lag, separate)
    if set(expected) != set(forecasts):
        raise ValueError('Incomplete or unexpected forecast set')
    for name, value in expected.items():
        other = forecasts[name]
        if type(other) not in (int, float) or not isfinite(other) or not isclose(
                value, other, rel_tol=1e-12, abs_tol=1e-8):
            raise ValueError('Independent reference mismatch for '+name)
