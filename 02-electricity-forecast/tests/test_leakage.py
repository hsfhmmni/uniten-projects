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
from joblib import Parallel, delayed   # uses every processor core, to save time

# Let Python find the files in src/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import settings as s                                                # our choices
from features import load_monthly, make_features, split             # step 3
from models import BASELINES, MODELS, choose_features, forecast     # step 4

NONSENSE = -999_999.0              # an impossible value, easy to notice


# The "perfect weather" run uses the future on purpose, so it must FAIL the
# poison test. It is tested on its own, in test_alarm_works.
HONEST = {name: v for name, v in s.VARIANTS.items() if name not in s.USES_THE_FUTURE}


def poison(monthly, month):
    """Copy the table and spoil every value from this month onwards.

    Working days and Ramadan stay as they are, because a calendar really is
    known in advance.
    """
    spoiled = monthly.copy()                   # leave the real table alone
    measured = [c for c in monthly if c not in s.KNOWN_IN_ADVANCE]
    spoiled[measured] = spoiled[measured].astype(float)
    spoiled.loc[spoiled.index >= month, measured] = NONSENSE
    return spoiled


def test_lags(monthly):
    """Every lag column must equal the value from exactly that many months ago."""
    X = make_features(monthly, "total", s.VARIANTS["main"])
    for column in X.columns:
        # The calendar is known in advance, so it is not a lag.
        if column.startswith("month_") or column in s.KNOWN_IN_ADVANCE:
            continue                               # so skip it
        name, lag = column.rsplit("_lag", 1)       # "cpi_lag3" -> "cpi", "3"
        source = monthly["total" if name == "consumption" else name]
        assert int(lag) >= 1, f"{column} uses the current month"
        for month in X.index:                      # check month by month
            earlier = month - pd.DateOffset(months=int(lag))
            assert X.loc[month, column] == source.loc[earlier], (column, month)


def test_features(monthly):
    """A forecast h months ahead must not move if the last h - 1 months and
    everything after them are spoiled. Checked for every horizon."""
    for horizon in s.HORIZONS:                     # 1, 3 and 12 months ahead
        for variant in HONEST.values():
            for target in s.TARGETS:
                clean = make_features(monthly, target, variant, horizon)
                for month in clean.index:          # try every month in turn
                    # The first month that is NOT yet known when forecasting.
                    unknown = month - pd.DateOffset(months=horizon - 1)
                    spoiled = make_features(poison(monthly, unknown), target, variant, horizon)
                    # This line stops the test if the two rows differ at all.
                    pd.testing.assert_series_equal(clean.loc[month], spoiled.loc[month])


def test_split(monthly):
    """Training may only use months known when the first forecast is made."""
    for horizon in s.HORIZONS:
        X = make_features(monthly, "total", s.VARIANTS["main"], horizon)
        for year in s.TEST_YEARS:
            X_train, _, X_test, _ = split(X, monthly["total"], year, horizon)
            first = X_test.index.min()             # January of the test year
            assert X_train.index.max() <= first - pd.DateOffset(months=horizon)
            assert len(X_test) == 12               # a whole year is tested


def forecasts_up_to(table, target, year, variant, month, horizon):
    """Run selection, training and forecasting. Return forecasts up to a month."""
    X = make_features(table, target, variant, horizon)
    X_train, y_train, _, _ = split(X, table[target], year, horizon)
    chosen = list(X.columns)                       # start with every feature
    if variant["select"]:                          # then select, if asked to
        chosen = choose_features(X_train, y_train, variant["filter"], seed=0)[1]
    return [forecast(X, table[target], year, model, 0, chosen,
                     variant["predict_change"], horizon)[0].loc[:month] for model in MODELS]


def check_one(monthly, year, horizon):
    """Poison the data, run everything again, and compare the forecasts."""
    # The forecast for July is made "horizon" months earlier. Spoil everything
    # that was unknown at that moment. January to July must not move.
    month = pd.Timestamp(year, 7, 1)
    spoiled = poison(monthly, month - pd.DateOffset(months=horizon - 1))
    for target in s.TARGETS:
        for method in BASELINES.values():          # first the simple methods
            pd.testing.assert_series_equal(
                method(monthly[target], year, horizon).loc[:month],
                method(spoiled[target], year, horizon).loc[:month])
        # Every design is checked 1 month ahead. Only the main design is ever
        # used for longer horizons, so only that one is checked there.
        variants = HONEST if horizon == 1 else {"main": HONEST["main"]}
        for variant in variants.values():          # then the ML models
            before = forecasts_up_to(monthly, target, year, variant, month, horizon)
            after = forecasts_up_to(spoiled, target, year, variant, month, horizon)
            for a, b in zip(before, after):        # one pair per model
                pd.testing.assert_series_equal(a, b)


def test_whole_pipeline(monthly):
    """Check every test year and every horizon, using every processor core."""
    Parallel(n_jobs=-1)(delayed(check_one)(monthly, year, horizon)
                        for year in s.TEST_YEARS for horizon in s.HORIZONS)


def test_alarm_works(monthly):
    """Build leaks on purpose. The poison test must notice each one."""
    month = pd.Timestamp(2023, 7, 1)               # any month would do
    leaks = [
        # Lag 0 means "this very month", which is exactly the answer.
        ({**s.VARIANTS["main"], "consumption_lags": [0, 12]}, 1),
        # The "perfect weather" run knows this month's temperature.
        (s.VARIANTS["perfect_weather"], 1),
        # Lag 2 is not known yet when forecasting 3 months ahead.
        ({**s.VARIANTS["main"], "consumption_lags": [0, 12]}, 3),
    ]
    for leaky, horizon in leaks:
        unknown = month - pd.DateOffset(months=horizon - 1)
        clean = make_features(monthly, "total", leaky, horizon).loc[month]
        spoiled = make_features(poison(monthly, unknown), "total", leaky, horizon).loc[month]
        assert not clean.equals(spoiled), "the poison test cannot see a leak"


if __name__ == "__main__":     # true only when this file is run directly
    data = load_monthly()                          # the tidy table
    for test in (test_lags, test_features, test_split, test_alarm_works,
                 test_whole_pipeline):
        test(data)                                 # stops with an error if it fails
        print(f"passed: {test.__name__}", flush=True)
