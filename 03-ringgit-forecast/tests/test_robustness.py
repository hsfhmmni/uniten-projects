"""
test_robustness.py  -  checks the robustness experiment (step 11).

Run from the 03-ringgit-forecast folder with:   python tests/test_robustness.py

It checks that:
  1. every error touches only the days it should, and data/raw never changes
  2. with no error at all, every robustness measure is exactly zero
  3. with the validation checks on, every corrupted day of steps 2a and 2c is
     caught, or the test says exactly which days were missed and why
  4. the stress test finds the same move as FGSM (the Fast Gradient Sign
     Method) for Logistic Regression, as settings.py promises
  5. the committed ranking files are byte-for-byte the same as when they
     were committed (line endings ignored)
"""

import hashlib                     # makes a fingerprint of a file
import json                        # reads the saved fingerprints
import sys                         # lets us point Python at the src folder
from pathlib import Path           # handles folder paths

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))       # let Python find src/

import robustness as r             # the experiment
import settings as s               # our choices
from features import load_daily, make_features, make_target, split
from models import choose_features, new_model


def test_errors_touch_only_their_days():
    """Each kind of error changes exactly what it should, and nothing in data/raw."""
    before = r.fingerprint()
    clean = r.clean_rate()
    for kind, size in r.SETTINGS:
        for repeat in range(s.CORRUPTION_REPEATS):
            rng = np.random.default_rng([s.CORRUPTION_SEED, r.SETTINGS.index((kind, size)), repeat])
            out, changed = r.corrupt(clean, kind, size, rng)
            if kind == "shift":
                differ = out.index[out != clean]       # the days that are different
                assert out.index.equals(clean.index) and differ.equals(changed)
                assert len(changed) == size            # exactly k days
                ratio = out[changed] / clean[changed]  # each one moved by 5%
                assert np.allclose(np.abs(ratio - 1), s.SHIFT_SIZE)
            elif kind == "noise":
                assert out.index.equals(clean.index)   # no day added or removed
            else:                                      # weekend rows
                assert len(changed) == size and (changed.day_of_week >= 5).all()
                assert out.drop(changed).equals(clean)  # the real days are untouched
                assert out.index.equals(clean.index.union(changed))
    assert clean.equals(r.clean_rate()), "the clean copy was changed"
    assert before == r.fingerprint(), "a file in data/raw changed"


def test_no_error_means_no_change():
    """With zero corruption every measure is zero, and the model is the published one."""
    daily = r.build_daily(r.clean_rate())
    published = load_daily()
    # The rebuilt clean table is exactly the published one, so every feature,
    # answer and model built from it is the same too.
    pd.testing.assert_frame_equal(daily, published, check_freq=False, check_names=False,
                                  check_dtype=False)
    year, seed = s.TEST_YEARS[-1], s.SEEDS[0]          # one test year is enough here
    first, tops_a = r.one_year(r.clean_rate(), year, seed)
    second, tops_b = r.one_year(r.clean_rate(), year, seed)
    pd.testing.assert_frame_equal(first.reset_index(drop=True), second.reset_index(drop=True))
    assert tops_a == tops_b                            # every top 3 overlaps fully (3 of 3)
    saved = pd.read_csv(s.TABLES / "predictions.csv", parse_dates=["date"])
    saved = saved[saved["variant"].isin(["baseline", s.ROBUSTNESS_DESIGN])
                  & (saved["date"].dt.year == year) & (saved["seed"] == seed)]
    mine = first.set_index(["method", "date"])["score"].sort_index()
    theirs = saved.set_index(["method", "date"])["score"].sort_index()
    assert np.allclose(mine, theirs.loc[mine.index], atol=1e-6), "not the published model"
    # A stress test with a budget of zero changes nothing.
    X = make_features(published, s.VARIANTS[s.ROBUSTNESS_DESIGN])
    X_train, y_train, X_test, y_test = split(X, make_target(published), year)
    _, chosen = choose_features(X_train, y_train, seed)
    model = new_model("Random Forest", seed).fit(X_train[chosen], y_train)
    movable = [c for c in chosen if c not in s.NOT_ATTACKED]
    same = r.worst_nudge(model, X_test[chosen], y_test, X_train[chosen].std(), 0.0, movable)
    pd.testing.assert_frame_equal(same, X_test[chosen])


def test_checks_catch_corrupted_days():
    """With the checks on, every shifted day and fake weekend row is caught,
    apart from shifted days that BNM gives no traded range for."""
    missed_list = []                                   # every day that was missed
    for kind, size in r.SETTINGS:
        if kind not in s.CHECKED_STEPS:
            continue
        for repeat in range(s.CORRUPTION_REPEATS):
            rng = np.random.default_rng([s.CORRUPTION_SEED, r.SETTINGS.index((kind, size)), repeat])
            out, changed = r.corrupt(r.clean_rate(), kind, size, rng)
            flagged = r.flag_days(out)
            missed = changed[~changed.isin(flagged.index)]
            for day in missed:
                has_range = not np.isnan(r.traded_range()["highest_rate"].get(day, np.nan))
                # The only allowed reason to miss a day: no range to check it against.
                assert not has_range, f"{kind} {size} repeat {repeat}: {day.date()} missed"
                missed_list.append((kind, size, repeat, day.date()))
            # And nothing clean is flagged by mistake.
            assert flagged.index.isin(changed).all(), "a clean day was flagged"
    print(f"  missed {len(missed_list)} days, all without a published traded range:")
    for item in missed_list:
        print("   ", *item)


def test_grid_matches_fgsm_for_logistic_regression():
    """For Logistic Regression, the worst corner is the FGSM move."""
    daily = load_daily()
    X = make_features(daily, s.VARIANTS[s.ROBUSTNESS_DESIGN])
    year, seed = s.TEST_YEARS[0], s.SEEDS[0]
    X_train, y_train, X_test, y_test = split(X, make_target(daily), year)
    _, chosen = choose_features(X_train, y_train, seed)
    model = new_model("Logistic Regression", seed).fit(X_train[chosen], y_train)
    movable = [c for c in chosen if c not in s.NOT_ATTACKED]
    spread = X_train[chosen].std()
    budget = s.ATTACK_BUDGETS[-1]
    nudged = r.worst_nudge(model, X_test[chosen], y_test, spread, budget, movable)
    # FGSM: move each feature by the budget, in the direction that makes the
    # true answer less likely. For this model that is the sign of its weight
    # (in the original units), down for an "up" day and up for a "not up" day.
    scaler, logistic = model.named_steps.values()
    weight = pd.Series(logistic.coef_[0] / scaler.scale_, index=chosen)
    direction = np.where(y_test.to_numpy()[:, None] == 1, -1, 1) * np.sign(weight[movable].to_numpy())
    fgsm = X_test[chosen].copy()
    fgsm[movable] = fgsm[movable] + direction * budget * spread[movable].to_numpy()
    assert np.allclose(nudged.to_numpy(), fgsm.to_numpy()), "the grid does not find the FGSM move"


def test_committed_ranking_unchanged():
    """The committed ranking files must be exactly as they were committed."""
    saved = json.loads((HERE / "committed_ranking.json").read_text())
    for name in s.COMMITTED_RANKING_FILES:
        content = (s.TABLES / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(content).hexdigest() == saved[name], f"{name} has changed"


if __name__ == "__main__":     # true only when this file is run directly
    for test in (test_committed_ranking_unchanged, test_errors_touch_only_their_days,
                 test_checks_catch_corrupted_days, test_grid_matches_fgsm_for_logistic_regression,
                 test_no_error_means_no_change):
        test()                                         # stops with an error if it fails
        print(f"passed: {test.__name__}", flush=True)
