"""
features.py  -  STEP 3: build the inputs (features) and the answer (target).

THE RULE: a row for day t may only contain facts that were public when day t's
reference rate came out, at 15:30. The reference rate itself may be used on the
same day. Every other series waits one more trading day (see settings.py).
Breaking this rule is called "leakage". It is like seeing the exam answers
first. tests/test_leakage.py checks the rule.

This file is a toolbox: the other files use it, so it is not run by itself.
"""

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]


def load_daily():
    """Read the tidy table made by load_clean.py."""
    return pd.read_csv(s.CLEAN / "daily.csv", index_col="date", parse_dates=True)


def make_target(daily):
    """1 if the rate is higher 5 trading days later, 0 if not."""
    later = daily["usd"].shift(-s.HORIZON)     # bring the future rate up 5 rows
    answer = (later > daily["usd"]).astype(float)    # True/False -> 1/0
    # The last 5 days have no "5 days later" yet, so their answer stays blank.
    return answer.where(later.notna()).rename("target")


def days_since_change(level):
    """Count the trading days since a series last changed its value."""
    position = pd.Series(np.arange(len(level)), index=level.index, dtype=float)
    changed = level.diff().fillna(0) != 0            # True on days with a change
    # Keep the row number on those days and carry it forward. Before the first
    # change the answer is unknown, so it stays blank.
    return position - position.where(changed).ffill()


def make_features(daily, families):
    """Return the feature table (X). One row per day, for the chosen families."""
    # "known" holds, on each row, the newest value that was already public.
    # shift(1) moves a column down one row, so a day sees the day before.
    known = pd.DataFrame({name: daily[name].shift(lag) for name, lag in s.LAGS.items()})
    X = {}                                     # collects the feature columns

    if "usd" in families:                      # past moves of USD/MYR itself
        for days in s.USD_RETURNS:             # change over 1, 5 and 20 days
            X[f"usd_return_{days}"] = known["usd"] / known["usd"].shift(days) - 1
        one_day = known["usd"] / known["usd"].shift(1) - 1
        # Volatility = how much the daily changes jump around.
        X["usd_volatility"] = one_day.rolling(s.WINDOW).std()

    for name in ("overnight", "islamic"):      # the two interbank rates
        if name in families:
            X[f"{name}_level"] = known[name]
            X[f"{name}_change"] = known[name] - known[name].shift(s.RATE_CHANGE)
    if "overnight" in families:
        # How far the market rate is from the rate BNM aims for.
        X["overnight_minus_opr"] = known["overnight"] - known["opr"]

    for name in ("turnover", "swaps"):         # is the market busier than usual?
        if name in families:                   # 1.2 means 20% above average
            X[f"{name}_ratio"] = known[name] / known[name].rolling(s.WINDOW).mean()

    if "gold" in families:
        for days in s.GOLD_RETURNS:            # change over 1 and 5 days
            X[f"gold_return_{days}"] = known["gold"] / known["gold"].shift(days) - 1

    if "opr" in families:                      # BNM's policy rate decisions
        X["opr_days_since_change"] = days_since_change(known["opr"])
        X["opr_last_move"] = known["opr_move"]       # 1 hike, -1 cut, 0 hold

    if "weekday" in families:
        # One-hot encoding: five yes/no columns. On a Monday, weekday_monday
        # is 1 and the others are 0. The calendar is known in advance.
        for number, day in enumerate(WEEKDAYS):
            X[f"weekday_{day}"] = pd.Series((daily.index.day_of_week == number).astype(float),
                                            index=daily.index)

    # The first 20 or so days have no 20-day history. They are dropped.
    return pd.DataFrame(X).dropna()


def family_of(feature):
    """Which family does a feature belong to? 'gold_return_5' -> 'gold'."""
    return feature.split("_")[0]


def split(X, y, test_year):
    """Cut the days by time: the past for training, one year for testing."""
    y = y.loc[X.index]                         # keep the same days as X
    # The target looks 5 days ahead, so the last 5 days before the test year
    # would peek into it. Leave them out: this is the "gap".
    train = np.flatnonzero(X.index.year < test_year)[:-s.GAP]
    test = (X.index.year == test_year) & y.notna()   # days with a known answer
    return X.iloc[train], y.iloc[train], X[test], y[test]
