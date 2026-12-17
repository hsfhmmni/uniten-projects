"""
walk_forward.py  -  STEP 5: test every method the way it would really be used.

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
           output/tables/horizon_forecasts.csv  1, 3 and 12 months ahead
           output/tables/driver_tests.csv       each new driver added alone
           output/tables/driver_placebos.csv    the three drivers, shuffled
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


def run_baselines(monthly, horizon=1):
    """Forecast with the simple methods. They have no randomness, so seed 0."""
    rows = []                                          # collects the results
    for target in s.TARGETS:                           # total, commercial, domestic
        for year in s.TEST_YEARS:                      # 2022, 2023, 2024
            for name, method in BASELINES.items():     # each simple method
                values = method(monthly[target], year, horizon)
                rows.append(rows_for("baseline", target, name, 0, values, monthly[target]))
    return pd.concat(rows).assign(horizon=horizon)     # stack into one table


def run_one(monthly, variant_name, target, year, horizon=1):
    """Forecast one target in one test year, with every model and every seed."""
    variant = s.VARIANTS[variant_name]                 # the design to use
    rows, chosen_rows = [], []                         # collect the results
    y = monthly[target]                                # the series to forecast
    X = make_features(monthly, target, variant, horizon)   # its inputs
    for seed in s.SEEDS:
        # Selection sees the training months ONLY. Selecting on all the data
        # first is a common and serious form of leakage.
        X_train, y_train, _, _ = split(X, y, year, horizon)
        if variant["select"]:
            after_filter, chosen = choose_features(X_train, y_train, variant["filter"], seed)
        else:                                          # no selection: keep all
            after_filter = chosen = list(X.columns)
        for feature in X.columns:                      # record what happened
            chosen_rows.append({
                "variant": variant_name, "target": target, "test_year": year,
                "seed": seed, "feature": feature,
                "passed_filter": feature in after_filter, "survived": feature in chosen,
                # The place in the model's list of inputs. Tree models break ties by
                # this order, so later steps must use exactly the same one.
                "position": chosen.index(feature) if feature in chosen else None})
        for model_name in MODELS:                      # train and forecast
            # "*_" ignores the other things forecast() returns.
            values, *_ = forecast(X, y, year, model_name, seed, chosen,
                                  variant["predict_change"], horizon)
            rows.append(rows_for(variant_name, target, model_name, seed, values, y))
    return pd.concat(rows).assign(horizon=horizon), pd.DataFrame(chosen_rows)


def run_models(monthly, jobs):
    """Run many (variant, target, year, horizon) jobs, using every core."""
    # n_jobs=-1 means "use every core". The answers come back in the same order,
    # and every job has fixed seeds, so the number of cores changes nothing.
    results = Parallel(n_jobs=-1)(delayed(run_one)(monthly, *job) for job in jobs)
    return pd.concat([r[0] for r in results]), pd.concat([r[1] for r in results])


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
        variant = {**s.VARIANTS["original"], "indicators": [added] if added else []}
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
    variant = {**s.VARIANTS["original_predict_change"], "indicators": list(fakes.columns)}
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


def shuffled(monthly, seed):
    """Copy the table, but put the three drivers' values in a random order.

    The numbers stay realistic, but each belongs to the wrong month. Every
    driver gets its own random order.
    """
    generator = np.random.default_rng(s.DRIVER_PLACEBO_SEED + seed)   # repeatable
    return monthly.assign(**{name: generator.permutation(monthly[name].to_numpy())
                             for name in s.DRIVERS})


def test_drivers(monthly, copy):
    """Test the new drivers, real (copy 0) or shuffled (copies 1 to 20).

    Alone:    consumption lags + months + one driver, without feature selection
    Together: the full design with all three drivers, with feature selection
    """
    table = monthly if copy == 0 else shuffled(monthly, copy)
    alone, together = [], []                           # collect the results
    for design in ("main", "predict_change"):
        base = {**s.VARIANTS[design], "indicators": [], "select": False}
        for target in s.TARGETS:
            y = monthly[target]
            for year in s.TEST_YEARS:
                for added in [None, *s.DRIVERS]:       # None = nothing added
                    if added is None and copy > 0:     # the same for every copy
                        continue
                    X = make_features(table, target, {**base, "drivers": [added] if added else []})
                    for model_name in MODELS:
                        # Linear Regression gives the same answer for every seed.
                        seeds = [0] if model_name == "Linear Regression" else s.SEEDS
                        errors = [(forecast(X, y, year, model_name, seed, list(X.columns),
                                            base["predict_change"])[0] - y).abs().mean()
                                  for seed in seeds]
                        alone.append({"copy": copy, "design": design, "added": added or "nothing",
                                      "target": target, "test_year": year,
                                      "model": model_name, "mae": np.mean(errors)})
                if copy > 0:                           # the real ones already ran
                    rows, _ = run_one(table, design, target, year)
                    rows["mae"] = (rows["forecast"] - rows["actual"]).abs()
                    for model_name, part in rows.groupby("method"):
                        together.append({"copy": copy, "design": design, "target": target,
                                         "test_year": year, "model": model_name,
                                         "mae": part["mae"].mean()})
    return pd.DataFrame(alone), pd.DataFrame(together)


def main():
    """Run step 5 from start to finish."""
    monthly = load_monthly()                           # the tidy table
    print("Every design", flush=True)
    jobs = [(v, t, y) for v in s.VARIANTS for t in s.TARGETS for y in s.TEST_YEARS]
    baselines = run_baselines(monthly)
    models, chosen = run_models(monthly, jobs)
    everything = pd.concat([baselines, models])        # one long table
    everything.drop(columns="horizon").to_csv(s.TABLES / "forecasts.csv", index=False,
                                              float_format="%.4f")
    chosen.to_csv(s.TABLES / "selected_features.csv", index=False)

    print("Longer horizons", flush=True)
    longer = [h for h in s.HORIZONS if h != 1]         # 1 month ahead is done
    jobs = [("main", t, y, h) for h in longer for t in s.TARGETS for y in s.TEST_YEARS]
    horizons = [baselines, models[models["variant"] == "main"],
                *[run_baselines(monthly, h) for h in longer], run_models(monthly, jobs)[0]]
    pd.concat(horizons).to_csv(s.TABLES / "horizon_forecasts.csv", index=False,
                               float_format="%.4f")

    print("One indicator at a time, real and placebo", flush=True)
    # Run the test twice: once for each way of setting up the forecast.
    tests = pd.concat(Parallel(n_jobs=-1)(delayed(test_indicators)(monthly, change)
                                          for change in (False, True)))
    tests.to_csv(s.TABLES / "indicator_tests.csv", index=False, float_format="%.4f")
    print("Groups of five placebo indicators", flush=True)
    groups = Parallel(n_jobs=-1)(delayed(test_one_group)(monthly, g)
                                 for g in range(1, s.PLACEBO_GROUPS + 1))
    pd.concat(groups).to_csv(s.TABLES / "placebo_groups.csv", index=False, float_format="%.4f")

    print("The new drivers, real and shuffled", flush=True)
    results = Parallel(n_jobs=-1)(delayed(test_drivers)(monthly, copy)
                                  for copy in range(s.DRIVER_PLACEBOS + 1))
    pd.concat([r[0] for r in results]).to_csv(s.TABLES / "driver_tests.csv", index=False,
                                              float_format="%.4f")
    pd.concat([r[1] for r in results]).to_csv(s.TABLES / "driver_placebos.csv", index=False,
                                              float_format="%.4f")


if __name__ == "__main__":     # true only when this file is run directly
    main()
