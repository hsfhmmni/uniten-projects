"""
test_leakage.py  -  checks that no forecast uses information from the future.

Run from the 02-electricity-forecast folder with:   python tests/test_leakage.py

The idea of the "poison" test: replace every number from some month onwards
with nonsense. If the forecasts up to that month do not move at all, then they
did not use anything from that month or later.
"""

import sys                         # lets us point Python at the src folder
from pathlib import Path           # handles folder paths

import pandas as pd                # the main library for working with tables

# Let Python find the files in src/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import settings as s                                                # our choices
from features import load_monthly, make_features, split             # step 2
from models import BASELINES, MODELS, choose_features, forecast     # step 3

NONSENSE = -999_999.0              # an impossible value, easy to notice


def poison(monthly, month):
    """Copy the table and spoil every value from this month onwards."""
    spoiled = monthly.copy()                   # leave the real table alone
    spoiled.loc[spoiled.index >= month] = NONSENSE
    return spoiled


def test_lags(monthly):
    """Every lag column must equal the value from exactly that many months ago."""
    X = make_features(monthly, "total", s.VARIANTS["main"])
    for column in X.columns:
        if column.startswith("month_"):            # the calendar is not a lag
            continue                               # so skip it
        name, lag = column.rsplit("_lag", 1)       # "cpi_lag3" -> "cpi", "3"
        source = monthly["total" if name == "consumption" else name]
        assert int(lag) >= 1, f"{column} uses the current month"
        for month in X.index:                      # check month by month
            earlier = month - pd.DateOffset(months=int(lag))
            assert X.loc[month, column] == source.loc[earlier], (column, month)


def test_features(monthly):
    """Spoiling month t and later must not change the features of month t."""
    for variant in s.VARIANTS.values():
        for target in s.TARGETS:
            clean = make_features(monthly, target, variant)
            for month in clean.index:              # try every month in turn
                spoiled = make_features(poison(monthly, month), target, variant)
                # This line stops the test if the two rows differ at all.
                pd.testing.assert_series_equal(clean.loc[month], spoiled.loc[month])


def test_split(monthly):
    """Training months must all come before the test months."""
    X = make_features(monthly, "total", s.VARIANTS["main"])
    for year in s.TEST_YEARS:
        X_train, _, X_test, _ = split(X, monthly["total"], year)
        assert X_train.index.max() < X_test.index.min()   # past before future
        assert len(X_test) == 12                   # a whole year is tested


def forecasts_up_to(table, target, year, variant, month):
    """Run selection, training and forecasting. Return forecasts up to a month."""
    X = make_features(table, target, variant)
    X_train, y_train, _, _ = split(X, table[target], year)
    chosen = list(X.columns)                       # start with every feature
    if variant["select"]:                          # then select, if asked to
        chosen = choose_features(X_train, y_train, variant["filter"], seed=0)[1]
    return [forecast(X, table[target], year, model, 0, chosen,
                     variant["predict_change"])[0].loc[:month] for model in MODELS]


def test_whole_pipeline(monthly):
    """Poison the data, run everything again, and compare the forecasts."""
    for year in s.TEST_YEARS:
        # Spoil July onwards. Forecasts for January to July must not move,
        # because July's own forecast may only use data up to June.
        month = pd.Timestamp(year, 7, 1)
        spoiled = poison(monthly, month)
        for target in s.TARGETS:
            for method in BASELINES.values():      # first the simple methods
                pd.testing.assert_series_equal(
                    method(monthly[target], year).loc[:month],
                    method(spoiled[target], year).loc[:month])
            for variant in s.VARIANTS.values():    # then the ML models
                before = forecasts_up_to(monthly, target, year, variant, month)
                after = forecasts_up_to(spoiled, target, year, variant, month)
                for a, b in zip(before, after):    # one pair per model
                    pd.testing.assert_series_equal(a, b)


def test_alarm_works(monthly):
    """Build a leak on purpose. The poison test must notice it."""
    # Lag 0 means "this very month", which is exactly the answer we want to
    # forecast. A check that cannot see this leak would be worthless.
    leaky = {**s.VARIANTS["main"], "consumption_lags": [0, 12]}
    month = pd.Timestamp(2023, 7, 1)               # any month would do
    clean = make_features(monthly, "total", leaky).loc[month]
    spoiled = make_features(poison(monthly, month), "total", leaky).loc[month]
    assert not clean.equals(spoiled), "the poison test cannot see a leak"


if __name__ == "__main__":     # true only when this file is run directly
    data = load_monthly()                          # the tidy table
    for test in (test_lags, test_features, test_split, test_alarm_works,
                 test_whole_pipeline):
        test(data)                                 # stops with an error if it fails
        print(f"passed: {test.__name__}", flush=True)
