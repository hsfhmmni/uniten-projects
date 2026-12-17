"""
test_leakage.py  -  checks that no prediction uses information from the future.

Run from the 03-ringgit-forecast folder with:   python tests/test_leakage.py

The idea of the "poison" test: replace every number that was not yet public
with nonsense. If the features and predictions up to that day do not move at
all, then they did not use anything from the future.
"""

import sys                         # lets us point Python at the src folder
from pathlib import Path           # handles folder paths

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables

# Let Python find the files in src/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import settings as s                                                  # our choices
from features import load_daily, make_features, make_target, split    # step 3
from models import BASELINES, MODELS, choose_features, train, up_score   # step 4

NONSENSE = -999_999.0              # an impossible value, easy to notice


def poison(daily, day):
    """Copy the table and spoil everything that was not public on this day.

    The reference rate of the day itself is public, so it is spoiled from the
    NEXT day onwards. Every other series is spoiled from this day onwards,
    because we only allow ourselves yesterday's value.
    """
    spoiled = daily.astype(float)                    # a copy; the original stays
    for column in spoiled.columns:
        lag = s.LAGS.get(column, 1)                  # 0 for the rate, else 1
        too_new = spoiled.index > day if lag == 0 else spoiled.index >= day
        spoiled.loc[too_new, column] = NONSENSE
    return spoiled


def test_waiting_times(daily):
    """Only the reference rate may be used on the same day.

    The other tests trust the waiting times in settings.py. This one makes sure
    that nobody sets one of them to zero by mistake.
    """
    assert s.LAGS["usd"] == 0                        # out at 15:30, the same day
    for name, lag in s.LAGS.items():
        assert name == "usd" or lag >= 1, f"{name} must wait at least one day"
    # Every column must have a waiting time, or be one that is never a feature.
    assert set(daily.columns) - set(s.LAGS) == {"volume", "opr_decision"}


def test_lags(daily):
    """Recalculate every feature by hand, by counting rows back from each day."""
    X = make_features(daily, s.FAMILIES)
    values = {name: daily[name].to_numpy() for name in s.LAGS}    # plain lists
    for day, row in X.iterrows():                    # check day by day
        today = daily.index.get_loc(day)             # this day's row number

        def ago(name, days):
            """The value exactly this many trading days before the newest one."""
            return values[name][today - s.LAGS[name] - days]

        expected = {}                                # the answers by hand
        for days in s.USD_RETURNS:
            expected[f"usd_return_{days}"] = ago("usd", 0) / ago("usd", days) - 1
        moves = [ago("usd", i) / ago("usd", i + 1) - 1 for i in range(s.WINDOW)]
        expected["usd_volatility"] = np.std(moves, ddof=1)
        for name in ("overnight", "islamic"):
            expected[f"{name}_level"] = ago(name, 0)
            expected[f"{name}_change"] = ago(name, 0) - ago(name, s.RATE_CHANGE)
        expected["overnight_minus_opr"] = ago("overnight", 0) - ago("opr", 0)
        for name in ("turnover", "swaps"):
            average = np.mean([ago(name, i) for i in range(s.WINDOW)])
            expected[f"{name}_ratio"] = ago(name, 0) / average
        for days in s.GOLD_RETURNS:
            expected[f"gold_return_{days}"] = ago("gold", 0) / ago("gold", days) - 1
        # Walk back until the policy rate is different: that is the last change.
        steps = 0
        while ago("opr", steps) == ago("opr", steps + 1):
            steps += 1
        expected["opr_days_since_change"] = steps
        expected["opr_last_move"] = ago("opr_move", 0)
        for number, name in enumerate(["monday", "tuesday", "wednesday", "thursday", "friday"]):
            expected[f"weekday_{name}"] = float(day.weekday() == number)
        assert set(expected) == set(X.columns), "a feature is not being checked"
        for name, value in expected.items():
            assert abs(row[name] - value) < 1e-9, (name, day, row[name], value)


def features_survive_poison(daily, make, days):
    """True if no feature moves when the future is spoiled."""
    clean = make(daily)
    for day in days:
        spoiled = make(poison(daily, day))
        # Compare all the rows up to and including this day.
        if not np.allclose(clean.loc[:day], spoiled.loc[:day], rtol=0, atol=1e-12):
            return False                             # something moved: a leak
    return True


def test_features(daily):
    """Spoiling the future must not change today's or any earlier features."""
    X = make_features(daily, s.FAMILIES)
    # Every 10th day keeps the test quick, and still covers every year.
    assert features_survive_poison(
        daily, lambda table: make_features(table, s.FAMILIES), X.index[::10])


def test_gap(daily):
    """No training answer may depend on a rate from the test year."""
    X, y = make_features(daily, s.FAMILIES), make_target(daily)
    for year in s.TEST_YEARS:
        X_train, y_train, X_test, y_test = split(X, y, year)
        first_test = daily.index.get_loc(X_test.index[0])     # row numbers
        last_train = daily.index.get_loc(X_train.index[-1])
        # The last training answer looks HORIZON rows ahead. That row must
        # still be before the first test day.
        assert last_train + s.HORIZON < first_test
        assert first_test - last_train - 1 == s.GAP           # exactly 5 left out
        assert y_test.notna().all() and y_train.notna().all()
        # Spoil every rate from the first test day onwards, once with a very
        # low number and once with a very high one. Together they would flip
        # any answer that depends on the test year, whether it was 0 or 1.
        no_gap = X.index[X.index.year < year]        # training WITHOUT the gap
        moved = False                                # did those answers change?
        for nonsense in (NONSENSE, -NONSENSE):
            spoiled = daily.copy()
            spoiled.loc[X_test.index[0]:, "usd"] = nonsense
            answers = make_target(spoiled)
            # With the gap, the training answers must all stay the same.
            assert answers.loc[X_train.index].equals(y_train)
            moved |= not answers.loc[no_gap].equals(y.loc[no_gap])
        assert moved, "the gap makes no difference, so this test proves nothing"


def test_alarm_works(daily):
    """Build a leak on purpose. The poison test must notice it."""
    def leaky(table):
        """The real features plus tomorrow's rate, which nobody knows today."""
        X = make_features(table, s.FAMILIES)
        X["usd_tomorrow"] = table["usd"].shift(-1).loc[X.index]
        return X.iloc[:-1]                           # the last day has no tomorrow
    days = leaky(daily).index[[300, 1000, 1700]]     # any days would do
    assert not features_survive_poison(daily, leaky, days), "the test cannot see a leak"


def predictions_up_to(daily, year, day):
    """Run selection, training and prediction. Return the scores up to a day."""
    X, y = make_features(daily, s.FAMILIES), make_target(daily)
    X_train, y_train, X_test, _ = split(X, y, year)
    _, chosen = choose_features(X_train, y_train, seed=0)
    scores = [up_score(model, days) for model, _, days in
              (train(X, y, year, name, 0, chosen) for name in MODELS)]
    scores += [method(daily["usd"], y_train, X_test.index, 0)
               for method in BASELINES.values()]
    return [score.loc[:day] for score in scores]


def test_whole_pipeline(daily):
    """Poison the data, run everything again, and compare the predictions."""
    for year in s.TEST_YEARS:
        # A day in the middle of the year: the first trading day of July.
        day = daily.loc[f"{year}-07-01":].index[0]
        before = predictions_up_to(daily, year, day)
        after = predictions_up_to(poison(daily, day), year, day)
        for a, b in zip(before, after):              # one pair per method
            assert len(a) > 100                      # really half a year
            pd.testing.assert_series_equal(a, b)


if __name__ == "__main__":     # true only when this file is run directly
    data = load_daily()                              # the tidy table
    for test in (test_waiting_times, test_lags, test_features, test_gap,
                 test_alarm_works, test_whole_pipeline):
        test(data)                                   # stops with an error if it fails
        print(f"passed: {test.__name__}", flush=True)
