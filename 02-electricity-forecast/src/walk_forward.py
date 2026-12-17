"""
walk_forward.py  -  STEP 4: test every method the way it would really be used.

Run from the 02-electricity-forecast folder with:   python src/walk_forward.py

Walk-forward validation:
    train on 2019-2021 -> test on 2022
    train on 2019-2022 -> test on 2023
    train on 2019-2023 -> test on 2024
The past always predicts the future, and the months are never shuffled.
(2018 is used up by the 12-month lag. The trend baseline can still use it.)

Within a test year, every month is forecast one step ahead: the forecast for
June may use May's consumption, but the model is not retrained until January.

It makes   output/tables/forecasts.csv          every forecast of every method
           output/tables/selected_features.csv  what feature selection kept
           output/tables/indicator_tests.csv    each indicator added alone
           output/tables/placebo_groups.csv     five fake indicators together
"""

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
from joblib import Parallel, delayed   # uses every processor core, to save time

import settings as s               # our own choices, from settings.py
from features import load_monthly, make_features, split
from models import BASELINES, MODELS, choose_features, forecast


def rows_for(variant, target, method, seed, values, actual):
    """Turn 12 forecasts into 12 table rows, ready to be saved."""
    return pd.DataFrame({"variant": variant, "target": target, "method": method,
                         "seed": seed, "date": values.index,
                         "forecast": values.to_numpy(),
                         "actual": actual.loc[values.index].to_numpy()})


def run_baselines(monthly):
    """Forecast with the simple methods. They have no randomness, so seed 0."""
    rows = []                                          # collects the results
    for target in s.TARGETS:                           # total, commercial, domestic
        for year in s.TEST_YEARS:                      # 2022, 2023, 2024
            for name, method in BASELINES.items():     # each simple method
                values = method(monthly[target], year)
                rows.append(rows_for("baseline", target, name, 0, values, monthly[target]))
    return pd.concat(rows)                             # stack into one table


def run_models(monthly):
    """Forecast with every ML model, in every variant, with every seed."""
    rows, chosen_rows = [], []                         # collect the results
    for variant_name, variant in s.VARIANTS.items():
        print(f"  variant: {variant_name}", flush=True)   # show progress
        for target in s.TARGETS:
            y = monthly[target]                        # the series to forecast
            X = make_features(monthly, target, variant)   # its inputs
            for year in s.TEST_YEARS:
                for seed in s.SEEDS:
                    # Selection sees the training months ONLY. Selecting on all
                    # the data first is a common and serious form of leakage.
                    X_train, y_train, _, _ = split(X, y, year)
                    if variant["select"]:
                        after_filter, chosen = choose_features(
                            X_train, y_train, variant["filter"], seed)
                    else:                              # no selection: keep all
                        after_filter = chosen = list(X.columns)
                    for feature in X.columns:          # record what happened
                        chosen_rows.append({
                            "variant": variant_name, "target": target,
                            "test_year": year, "seed": seed, "feature": feature,
                            "passed_filter": feature in after_filter,
                            "survived": feature in chosen,
                            # The place in the model's list of inputs. Tree models
                            # break ties by this order, so explain.py needs it.
                            "position": chosen.index(feature) if feature in chosen else None})
                    for model_name in MODELS:          # train and forecast
                        # "*_" ignores the other things forecast() returns.
                        values, *_ = forecast(X, y, year, model_name, seed,
                                              chosen, variant["predict_change"])
                        rows.append(rows_for(variant_name, target, model_name,
                                             seed, values, y))
    return pd.concat(rows), pd.DataFrame(chosen_rows)


def make_placebos(monthly, count, seed):
    """Make FAKE indicators from random numbers. They mean nothing.

    Like a sugar pill in a medical trial: if a real indicator does no better
    than these, then its "help" could easily be luck. The fake series are only
    used for this check, never as data.
    """
    generator = np.random.default_rng(seed)            # fixed random numbers
    steps = generator.normal(size=(len(monthly), count))
    # Adding up random steps gives a wandering line, which looks much like a
    # real economic series. Each fake series wanders on its own.
    return pd.DataFrame(steps.cumsum(axis=0), index=monthly.index,
                        columns=[f"placebo_{i:02d}" for i in range(1, count + 1)])


def test_indicators(monthly, predict_change):
    """Add ONE indicator at a time and see whether the error falls.

    The starting point is consumption lags + calendar months. Feature selection
    is off here, so that the added indicator is always really used.
    predict_change: False = forecast the level, True = the change since last year.
    """
    placebos = make_placebos(monthly, s.PLACEBO_COUNT, s.PLACEBO_SEED)
    table = pd.concat([monthly, placebos], axis=1)     # real and fake together
    rows = []                                          # collects the results
    for added in [None, *s.INDICATORS, *placebos.columns]:   # None = nothing added
        variant = {**s.VARIANTS["main"], "indicators": [added] if added else []}
        for target in s.TARGETS:
            y = monthly[target]                        # the series to forecast
            X = make_features(table, target, variant)  # its inputs
            for year in s.TEST_YEARS:
                for model_name in MODELS:
                    # Linear Regression gives the same answer for every seed.
                    seeds = [0] if model_name == "Linear Regression" else s.SEEDS
                    errors = []                        # one error per seed
                    for seed in seeds:
                        values, *_ = forecast(X, y, year, model_name, seed,
                                              list(X.columns), predict_change)
                        # MAE: the average size of the miss, in MKWh.
                        errors.append((values - y.loc[values.index]).abs().mean())
                    rows.append({"design": "change" if predict_change else "level",
                                 "added": added or "nothing", "target": target,
                                 "test_year": year, "model": model_name,
                                 "mae": np.mean(errors)})
    return pd.DataFrame(rows)


def test_one_group(monthly, group):
    """Swap the five real indicators for five fake ones and run everything."""
    # A different seed per group gives every group its own five fake series.
    fakes = make_placebos(monthly, len(s.INDICATORS), s.PLACEBO_SEED + group)
    table = pd.concat([monthly, fakes], axis=1)        # real data + the fakes
    variant = {**s.VARIANTS["predict_change"], "indicators": list(fakes.columns)}
    rows = []                                          # collects the results
    for target in s.TARGETS:
        y = monthly[target]
        X = make_features(table, target, variant)
        for year in s.TEST_YEARS:
            for seed in s.SEEDS:
                X_train, y_train, _, _ = split(X, y, year)   # past months only
                _, chosen = choose_features(X_train, y_train, variant["filter"], seed)
                for model_name in MODELS:
                    values, *_ = forecast(X, y, year, model_name, seed, chosen, True)
                    rows.append({"group": group, "target": target, "model": model_name,
                                 "test_year": year, "seed": seed,
                                 "mae": (values - y.loc[values.index]).abs().mean()})
    return pd.DataFrame(rows)


def main():
    """Run step 4 from start to finish."""
    monthly = load_monthly()                           # the tidy table
    print("Baselines", flush=True)
    baselines = run_baselines(monthly)
    print("ML models", flush=True)
    models, chosen = run_models(monthly)
    everything = pd.concat([baselines, models])        # one long table
    everything.to_csv(s.TABLES / "forecasts.csv", index=False, float_format="%.4f")
    chosen.to_csv(s.TABLES / "selected_features.csv", index=False)
    print("One indicator at a time, real and placebo", flush=True)
    # Run the test twice: once for each way of setting up the forecast.
    tests = pd.concat([test_indicators(monthly, False), test_indicators(monthly, True)])
    tests.to_csv(s.TABLES / "indicator_tests.csv", index=False, float_format="%.4f")
    print("Groups of five placebo indicators", flush=True)
    # n_jobs=-1 means "use every core". The results do not depend on the number
    # of cores, because every group has its own fixed seed.
    groups = Parallel(n_jobs=-1)(delayed(test_one_group)(monthly, g)
                                 for g in range(1, s.PLACEBO_GROUPS + 1))
    pd.concat(groups).to_csv(s.TABLES / "placebo_groups.csv", index=False, float_format="%.4f")


if __name__ == "__main__":     # true only when this file is run directly
    main()
