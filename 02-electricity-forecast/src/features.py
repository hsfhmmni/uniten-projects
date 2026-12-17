"""
features.py  -  STEP 3: build the inputs (features) for each month.

THE RULE: a row for month t may only contain facts about months BEFORE t.
Using anything from month t or later is called "leakage". It is like seeing the
exam answers first: the test score looks great, but the model is useless in
real life. tests/test_leakage.py checks this rule.

This file is a toolbox: the other files use it, so it is not run by itself.
"""

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py

# The twelve calendar-month column names: month_01 ... month_12.
MONTH_COLUMNS = [f"month_{m:02d}" for m in range(1, 13)]


def load_monthly():
    """Read the tidy tables made by load_clean.py and drivers.py, side by side."""
    monthly = pd.read_csv(s.CLEAN / "monthly.csv", index_col="date", parse_dates=True)
    drivers = pd.read_csv(s.CLEAN / "drivers.csv", index_col="date", parse_dates=True)
    return monthly.join(drivers)


def lags_for(lags, horizon):
    """Move the lags back when we forecast further ahead.

    One month ahead uses lags 1, 2, 3 and 12. Three months ahead cannot know
    the last two months, so it uses 3, 4, 5 and 12. "12 months ago" stays,
    because it is still known when forecasting up to 12 months ahead.
    """
    moved = [lag if lag == 12 else lag + horizon - 1 for lag in lags]
    return list(dict.fromkeys(moved))          # drop repeats, keep the order


def make_features(monthly, target, variant, horizon=1):
    """Return the feature table (X) for one target. One row per month.

    horizon: how many months ahead we forecast. The newest fact used is from
    "horizon" months before the month being forecast.
    """
    X = pd.DataFrame(index=monthly.index)      # empty table, one row per month

    # shift(1) moves a column down one row, so each month sees the value from
    # the month before. shift(12) shows the same month one year earlier.
    for lag in lags_for(variant["consumption_lags"], horizon):
        X[f"consumption_lag{lag}"] = monthly[target].shift(lag)

    # The same idea for every economic indicator.
    for name in variant["indicators"]:
        for lag in variant["indicator_lags"]:
            lag = lag + horizon - 1            # move back for longer horizons
            X[f"{name}_lag{lag}"] = monthly[name].shift(lag)

    # The new drivers. The calendar is known in advance, so working days and
    # Ramadan use the forecast month itself. Temperature is not, so it uses
    # the newest month we could have measured.
    for name in variant["drivers"]:
        if name in s.KNOWN_IN_ADVANCE:
            X[name] = monthly[name]
        elif variant["known_temperature"]:     # only in the "perfect weather" run
            X[f"{name}_lag0"] = monthly[name]
        else:
            X[f"{name}_lag{horizon}"] = monthly[name].shift(horizon)

    # One-hot encoding: twelve yes/no columns. In March, month_03 is 1 and the
    # other eleven are 0. We do not use the plain number 3, because that would
    # tell a model that December (12) is "bigger" than January (1).
    # The calendar is known in advance, so this is not leakage.
    for number, column in enumerate(MONTH_COLUMNS, start=1):
        X[column] = (monthly.index.month == number).astype(float)

    # 2018 rows have no value 12 months earlier, because our data starts in
    # January 2018. They are dropped, never filled in. 72 rows remain when
    # forecasting one month ahead, and a few less for longer horizons.
    return X.dropna()


def last_training_month(test_year, horizon=1):
    """The newest month whose result was known when the first forecast was made.

    The forecast for January is made "horizon" months earlier. One month ahead,
    that allows training up to December. Twelve months ahead, it only allows
    training up to January of the year before.
    """
    return pd.Timestamp(test_year, 1, 1) - pd.DateOffset(months=horizon)


def split(X, y, test_year, horizon=1):
    """Cut the rows by time: the known past for training, one year for testing."""
    train = X.index <= last_training_month(test_year, horizon)
    test = X.index.year == test_year           # True for months in the test year
    y = y.loc[X.index]                         # keep the same months as X
    return X[train], y[train], X[test], y[test]
