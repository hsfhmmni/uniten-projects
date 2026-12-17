"""
walk_forward.py  -  STEP 5: test every method the way it would really be used.

Run from the 03-ringgit-forecast folder with:   python src/walk_forward.py

Walk-forward validation:
    train on 2016-2018 -> test on 2019
    train on 2016-2019 -> test on 2020
    ... and so on, up to ...
    train on 2016-2023 -> test on 2024
The past always predicts the future, and the days are never shuffled. The last
5 trading days before each test year are left out (the gap).

It makes   output/tables/predictions.csv        every prediction of every method
           output/tables/selected_features.csv  what feature selection kept
           output/tables/indicator_tests.csv    each indicator added alone, real and fake
           output/tables/placebo_groups.csv     all indicators replaced by fakes
"""

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
from joblib import Parallel, delayed   # uses every processor core, to save time

import settings as s               # our own choices, from settings.py
from features import family_of, load_daily, make_features, make_target, split
from models import BASELINES, MODELS, choose_features, train, up_score


def balanced_accuracy(actual, score):
    """Average of two shares: "up" days got right and "not up" days got right."""
    up = actual == 1                                   # True on the "up" days
    right = (score > 0.5) == up                        # True where we were right
    return (right[up].mean() + right[~up].mean()) / 2


def rows_for(variant, method, seed, score, y):
    """Turn one year of scores into table rows, ready to be saved."""
    return pd.DataFrame({"variant": variant, "method": method, "seed": seed,
                         "date": score.index, "score": score.to_numpy(),
                         "actual": y.loc[score.index].astype(int).to_numpy()})


def run_baselines(daily, X, y):
    """Predict with the simple methods. Only the random guess uses seeds."""
    rows = []                                          # collects the results
    for year in s.TEST_YEARS:
        _, y_train, X_test, _ = split(X, y, year)      # the same days as the models
        for name, method in BASELINES.items():
            for seed in s.SEEDS if name == "Random guess" else [0]:
                score = method(daily["usd"], y_train, X_test.index, seed)
                rows.append(rows_for("baseline", name, seed, score, y))
    return pd.concat(rows)                             # stack into one table


def run_once(X, y, variant, year, seed):
    """One test year and one seed: select, train all three models, predict."""
    # Selection sees the training days ONLY. Selecting on all the data first
    # is a common and serious form of leakage.
    X_train, y_train, _, _ = split(X, y, year)
    after_filter, chosen = choose_features(X_train, y_train, seed)
    record = pd.DataFrame({"variant": variant, "test_year": year, "seed": seed,
                           "feature": X.columns,
                           "passed_filter": X.columns.isin(after_filter),
                           "survived": X.columns.isin(chosen)})
    rows = []                                          # one table per model
    for name in MODELS:
        model, _, X_test = train(X, y, year, name, seed, chosen)
        rows.append(rows_for(variant, name, seed, up_score(model, X_test), y))
    return pd.concat(rows), record


def make_placebos(daily, number):
    """Replace every BNM series with random numbers. They mean nothing.

    Like a sugar pill in a medical trial: if a real indicator does no better
    than its fake twin, then its "help" could easily be luck. The fakes are
    only used for this check, never as data. Each fake is given the same size
    of daily movement as the real series, then goes through the same
    make_features() function, so it is treated in exactly the same way.
    """
    generator = np.random.default_rng([s.PLACEBO_SEED, number])   # repeatable
    fake = daily.copy()                                # USD/MYR stays real
    n = len(daily)                                     # how many days
    # Interest rates: start at the real level, then add random daily steps.
    for name in ("overnight", "islamic"):
        steps = generator.normal(0, daily[name].diff().std(), n)
        steps[0] = 0                                   # no step on the first day
        fake[name] = daily[name].iloc[0] + steps.cumsum()
    # Gold: the same idea, but with percentage steps, so it stays above zero.
    steps = generator.normal(0, np.log(daily["gold"]).diff().std(), n)
    steps[0] = 0
    fake["gold"] = daily["gold"].iloc[0] * np.exp(steps.cumsum())
    # Turnover and swaps: a random busy or quiet day around the usual level.
    for name in ("turnover", "swaps"):
        logs = np.log(daily[name])                     # logs keep it above zero
        fake[name] = np.exp(generator.normal(logs.mean(), logs.std(), n))
    # OPR: keep the meeting days, but draw each decision at random from the
    # list of real decisions. The first one stays real (a cut in July 2016), so
    # that "days since the last change" is known from the same day.
    meeting = daily["opr_decision"] == 1               # True on meeting days
    change = daily["opr"].diff().where(meeting, 0).fillna(0)
    real = change[meeting].to_numpy()                  # the real list
    drawn = generator.choice(real, size=len(real))     # random, may repeat
    drawn[0] = real[0]
    change[meeting] = drawn
    fake["opr"] = daily["opr"].iloc[0] + change.cumsum()
    # The direction of the latest decision, carried forward until the next one.
    fake["opr_move"] = np.sign(change).where(meeting).ffill().fillna(daily["opr_move"].iloc[0])
    return fake


def score_model(X, y, year, name, seeds, chosen):
    """Balanced accuracy of one model in one year, averaged over the seeds."""
    values = []                                        # one value per seed
    for seed in seeds:
        model, _, X_test = train(X, y, year, name, seed, chosen)
        values.append(balanced_accuracy(y.loc[X_test.index], up_score(model, X_test)))
    return np.mean(values)


def test_alone(daily, y, number):
    """Add ONE indicator family at a time to the price and weekday features.

    number 0 uses the real series. Numbers 1 to 100 use fake ones. Feature
    selection is off here, so the added family is always really used.
    """
    table = daily if number == 0 else make_placebos(daily, number)
    base = make_features(daily, s.VARIANTS["price_only"])      # always real
    rows = []                                          # collects the results
    # "nothing" is the starting point. It only has to be measured once.
    for added in (["nothing"] if number == 0 else []) + list(s.INDICATORS):
        X = base
        if added != "nothing":
            # Only the added family may be fake. The interbank rate is compared
            # with the OPR, so keep the real OPR there.
            one = daily.copy()
            for column in (["opr", "opr_move"] if added == "opr" else [added]):
                one[column] = table[column]
            X = base.join(make_features(one, [added]), how="inner")
        for year in s.TEST_YEARS:
            for name in MODELS:
                # Logistic Regression gives the same answer for every seed.
                seeds = [0] if name == "Logistic Regression" else s.SEEDS
                rows.append({"number": number, "added": added, "test_year": year, "model": name,
                             "balanced_accuracy": score_model(X, y, year, name, seeds,
                                                              list(X.columns))})
    return pd.DataFrame(rows)


def test_together(daily, y, number):
    """Swap ALL the BNM indicators for fake ones and run the main experiment."""
    fake = make_placebos(daily, number)
    X = make_features(fake, s.FAMILIES)                # same steps as the real ones
    rows = []                                          # collects the results
    for year in s.TEST_YEARS:
        for seed in s.SEEDS:
            X_train, y_train, _, _ = split(X, y, year)        # past days only
            _, chosen = choose_features(X_train, y_train, seed)
            # How many of the 6 chosen features are fakes?
            fakes = sum(family_of(name) in s.INDICATORS for name in chosen)
            for name in MODELS:
                rows.append({"number": number, "model": name, "test_year": year, "seed": seed,
                             "fakes_chosen": fakes, "balanced_accuracy":
                             score_model(X, y, year, name, [seed], chosen)})
    return pd.DataFrame(rows)


def main():
    """Run step 5 from start to finish."""
    daily = load_daily()                               # the tidy table
    y = make_target(daily)                             # the answers
    # n_jobs=-1 means "use every core". The results do not depend on the number
    # of cores, because every job has its own fixed seed.
    parallel = Parallel(n_jobs=-1)

    print("Baselines", flush=True)
    tables = [run_baselines(daily, make_features(daily, s.FAMILIES), y)]
    records = []                                       # what selection kept
    for variant, families in s.VARIANTS.items():
        print(f"ML models: {variant}", flush=True)
        X = make_features(daily, families)
        results = parallel(delayed(run_once)(X, y, variant, year, seed)
                           for year in s.TEST_YEARS for seed in s.SEEDS)
        for predictions, record in results:
            tables.append(predictions)
            records.append(record)
    pd.concat(tables).to_csv(s.TABLES / "predictions.csv", index=False, float_format="%.6f")
    pd.concat(records).to_csv(s.TABLES / "selected_features.csv", index=False)

    print("One indicator at a time, real and fake", flush=True)
    alone = parallel(delayed(test_alone)(daily, y, n) for n in range(s.PLACEBO_COUNT + 1))
    pd.concat(alone).to_csv(s.TABLES / "indicator_tests.csv", index=False, float_format="%.5f")
    print("All indicators replaced by fakes", flush=True)
    groups = parallel(delayed(test_together)(daily, y, n)
                      for n in range(1, s.PLACEBO_COUNT + 1))
    pd.concat(groups).to_csv(s.TABLES / "placebo_groups.csv", index=False, float_format="%.5f")


if __name__ == "__main__":     # true only when this file is run directly
    main()
