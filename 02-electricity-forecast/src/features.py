"""
features.py  -  STEP 2: build the inputs (features) for each month.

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
    """Read the tidy table made by load_clean.py."""
    return pd.read_csv(s.CLEAN / "monthly.csv", index_col="date", parse_dates=True)


def make_features(monthly, target, variant):
    """Return the feature table (X) for one target. One row per month."""
    X = pd.DataFrame(index=monthly.index)      # empty table, one row per month

    # shift(1) moves a column down one row, so each month sees the value from
    # the month before. shift(12) shows the same month one year earlier.
    for lag in variant["consumption_lags"]:
        X[f"consumption_lag{lag}"] = monthly[target].shift(lag)

    # The same idea for every economic indicator.
    for name in variant["indicators"]:
        for lag in variant["indicator_lags"]:
            X[f"{name}_lag{lag}"] = monthly[name].shift(lag)

    # One-hot encoding: twelve yes/no columns. In March, month_03 is 1 and the
    # other eleven are 0. We do not use the plain number 3, because that would
    # tell a model that December (12) is "bigger" than January (1).
    # The calendar is known in advance, so this is not leakage.
    for number, column in enumerate(MONTH_COLUMNS, start=1):
        X[column] = (monthly.index.month == number).astype(float)

    # 2018 rows have no value 12 months earlier, because our data starts in
    # January 2018. They are dropped, never filled in. 72 rows remain.
    return X.dropna()


def split(X, y, test_year):
    """Cut the rows by time: all earlier years for training, one for testing."""
    train = X.index.year < test_year           # True for months before test year
    test = X.index.year == test_year           # True for months in the test year
    y = y.loc[X.index]                         # keep the same months as X
    return X[train], y[train], X[test], y[test]
