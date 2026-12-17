"""
removal.py  -  STEP 7: do the features a model relies on really help it?

Run from the 02-electricity-forecast folder with:   python src/removal.py
(explain.py must be run first)

This is a RemOve And Retrain (ROAR) style test, after Hooker et al. (2019),
"A Benchmark for Interpretability Methods in Deep Neural Networks",
https://arxiv.org/abs/1806.10758. SHAP (SHapley Additive exPlanations) says
which features a model relied on most. We take those away, train the model
again, and see whether its forecasts get worse.

For every model, sector, test year and seed:
    1. remove the top 1, 2 and 3 SHAP features, retrain, measure the new error
    2. do the same for EVERY possible choice of 1, 2 or 3 of the 8 features
    3. compare step 1 with the average of step 2

What this can and cannot show
    It shows whether the top features are USEFUL for forecasting unseen years.
    It does not show whether SHAP describes the model correctly: the retrained
    model is a new one, and can lean on other features that carry the same
    information.

It makes   output/tables/removal_runs.csv   every removal, summarised
           output/tables/removal.csv        one row per model and sector
           The same two files ending in _original, for the design without the
           new drivers.

Words used in this file
  MAPE   = Mean Absolute Percentage Error: the average miss, in %
  Harm   = how much the error rises after a removal. Below zero means that the
           forecasts got better without those features
"""

from itertools import combinations  # makes every possible choice from a list

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
from joblib import Parallel, delayed   # uses every processor core, to save time

import settings as s               # our own choices, from settings.py
from features import load_monthly, make_features
from models import MODELS, forecast


def error(X, y, year, model, seed, names):
    """MAPE in one test year when the model may only use these features."""
    values, *_ = forecast(X, y, year, model, seed, list(names))
    return 100 * ((values - y.loc[values.index]).abs() / y.loc[values.index]).mean()


def one_run(monthly, design, shap, target, year, seed, model):
    """All the removals for one trained model."""
    X = make_features(monthly, target, s.VARIANTS[design])     # its inputs
    y = monthly[target]                                        # the true values
    rows = shap[(shap["target"] == target) & (shap["test_year"] == year)
                & (shap["seed"] == seed) & (shap["model"] == model)]
    # The 8 features, most important first. "stable" keeps ties in order.
    names = rows.sort_values("importance", ascending=False, kind="stable")["feature"].tolist()
    # The order the model received them in, so that "all 8" is exactly the same
    # model as in step 5.
    order = rows["feature"].tolist()
    full = error(X, y, year, model, seed, order)               # nothing removed
    results = []                                               # one row per count
    for count in s.REMOVE_TOP:                                 # remove 1, 2, 3
        harm = {removed: error(X, y, year, model, seed, [n for n in order if n not in removed])
                - full for removed in map(frozenset, combinations(order, count))}
        top = harm[frozenset(names[:count])]                   # the SHAP choice
        everything = np.array(list(harm.values()))             # every choice
        results.append({"target": target, "model": model, "test_year": year, "seed": seed,
                        "removed": count, "mape_full": full, "harm_top": top,
                        "harm_random": everything.mean(),
                        # How many choices hurt at least as much as the top ones?
                        "choices_as_harmful_pct": 100 * (everything >= top - 1e-12).mean()})
    return results


def summarise(runs):
    """One row per sector and model, with the score and the verdict."""
    runs = runs.assign(excess=runs["harm_top"] - runs["harm_random"])
    keys = ["target", "model"]                                 # one row for each
    by_count = runs.groupby([*keys, "removed"])["excess"].mean().unstack()
    by_year = runs.groupby([*keys, "test_year"])["excess"].mean().unstack()
    table = pd.DataFrame({
        "harm_top": runs.groupby(keys)["harm_top"].mean(),
        "harm_random": runs.groupby(keys)["harm_random"].mean(),
        "usefulness": runs.groupby(keys)["excess"].mean(),   # used in the ranking
        "choices_as_harmful_pct": runs.groupby(keys)["choices_as_harmful_pct"].mean(),
        "years_top_hurts_more": (by_year > 0).sum(axis=1),
    })
    # Our rule, from settings.py: all three counts, and enough of the years.
    table["top_features_useful"] = ((by_count > 0).all(axis=1)
                         & (table["years_top_hurts_more"] >= s.USEFUL_YEARS))
    return table.reset_index()


def main():
    """Run step 7 from start to finish."""
    monthly = load_monthly()                                   # the tidy table
    jobs = [(t, y, seed, m) for t in s.TARGETS for y in s.TEST_YEARS
            for seed in s.SEEDS for m in MODELS]
    for design, ending in s.RANKED_DESIGNS.items():            # main, then the check
        shap = pd.read_csv(s.TABLES / f"shap_importance{ending}.csv")   # from step 6
        results = Parallel(n_jobs=-1)(delayed(one_run)(monthly, design, shap, *job)
                                      for job in jobs)
        runs = pd.DataFrame([row for result in results for row in result])
        runs.to_csv(s.TABLES / f"removal_runs{ending}.csv", index=False, float_format="%.5f")
        table = summarise(runs)
        table.round(5).to_csv(s.TABLES / f"removal{ending}.csv", index=False)
        print(f"\nDesign: {design}\n{table.round(2).to_string(index=False)}")


if __name__ == "__main__":     # true only when this file is run directly
    main()
