"""
removal.py  -  STEP 8: do the features a model relies on really help it?

Run from the 03-ringgit-forecast folder with:   python src/removal.py
(explain.py must be run first)

This is a RemOve And Retrain (ROAR) style test, after Hooker et al. (2019),
"A Benchmark for Interpretability Methods in Deep Neural Networks",
https://arxiv.org/abs/1806.10758. SHAP (SHapley Additive exPlanations) says
which features a model relied on most. We take those away, train the model
again, and see whether its predictions get worse.

For every model, test year and seed:
    1. remove the top 1, 2 and 3 SHAP features, retrain, measure the new score
    2. do the same for EVERY possible choice of 1, 2 or 3 of the 6 features
    3. compare step 1 with the average of step 2

It shows whether the top features are USEFUL for predicting unseen years. It
does not show whether SHAP describes the model correctly: the retrained model is
a new one, and can lean on other features that carry the same information.

It makes   output/tables/removal_runs.csv   every removal, summarised
           output/tables/removal.csv        one row per model
           The same two files ending in _price_only, for the design without
           BNM's (Bank Negara Malaysia's) market indicators.

Words used in this file
  Balanced accuracy = the average of two shares: "up" days got right and
         "not up" days got right. A coin flip scores 50%.
  Harm = how many points the balanced accuracy falls after a removal. Below zero
         means that the predictions got better without those features.
"""

from itertools import combinations  # makes every possible choice from a list

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
from joblib import Parallel, delayed   # uses every processor core, to save time

import settings as s               # our own choices, from settings.py
from features import load_daily, make_features, make_target
from models import MODELS, train, up_score
from walk_forward import balanced_accuracy


def score(X, y, year, model_name, seed, names):
    """Balanced accuracy, in %, when the model may only use these features."""
    model, _, X_test = train(X, y, year, model_name, seed, list(names))
    return 100 * balanced_accuracy(y.loc[X_test.index], up_score(model, X_test))


def one_run(X, y, rows, year, seed, model):
    """All the removals for one trained model. rows = its SHAP importance."""
    # The features in the order the model received them, so that "nothing
    # removed" is exactly the same model as in step 5.
    order = rows["feature"].tolist()
    # The same features, most important first. "stable" keeps ties in order.
    ranked = rows.sort_values("importance", ascending=False, kind="stable")["feature"].tolist()
    full = score(X, y, year, model, seed, order)               # nothing removed
    results = []                                               # one row per count
    for count in s.REMOVE_TOP:                                 # remove 1, 2, 3
        harm = {removed: full - score(X, y, year, model, seed,
                                      [n for n in order if n not in removed])
                for removed in map(frozenset, combinations(order, count))}
        top = harm[frozenset(ranked[:count])]                  # the SHAP choice
        everything = np.array(list(harm.values()))             # every choice
        results.append({"model": model, "test_year": year, "seed": seed, "removed": count,
                        "score_full": full, "harm_top": top, "harm_random": everything.mean(),
                        # How many choices hurt at least as much as the top ones?
                        "choices_as_harmful_pct": 100 * (everything >= top - 1e-12).mean()})
    return results


def summarise(runs):
    """One row per model, with the value used in the ranking and the verdict."""
    runs = runs.assign(excess=runs["harm_top"] - runs["harm_random"])
    by_count = runs.groupby(["model", "removed"])["excess"].mean().unstack()
    by_year = runs.groupby(["model", "test_year"])["excess"].mean().unstack()
    groups = runs.groupby("model")                             # one for each model
    table = pd.DataFrame({
        "harm_top": groups["harm_top"].mean(), "harm_random": groups["harm_random"].mean(),
        "usefulness": groups["excess"].mean(),                 # used in the ranking
        "choices_as_harmful_pct": groups["choices_as_harmful_pct"].mean(),
        "years_top_hurts_more": (by_year > 0).sum(axis=1)})
    # Our rule, from settings.py: all three counts, and enough of the years.
    table["top_features_useful"] = ((by_count > 0).all(axis=1)
                                    & (table["years_top_hurts_more"] >= s.USEFUL_YEARS))
    return table.loc[MODELS].reset_index()


def main():
    """Run step 8 from start to finish."""
    daily = load_daily()                                       # the tidy table
    y = make_target(daily)                                     # the answers
    for design in (s.RANKING_DESIGN, s.RANKING_CHECK_DESIGN):  # main, then the check
        ending = s.ending(design)                              # for the file names
        X = make_features(daily, s.VARIANTS[design])
        shap = pd.read_csv(s.TABLES / f"shap_importance{ending}.csv")   # from step 6
        results = Parallel(n_jobs=-1)(
            delayed(one_run)(X, y, rows, year, seed, model)
            for (model, year, seed), rows in shap.groupby(["model", "test_year", "seed"]))
        runs = pd.DataFrame([row for result in results for row in result])
        runs.to_csv(s.TABLES / f"removal_runs{ending}.csv", index=False, float_format="%.5f")
        table = summarise(runs)
        table.round(5).to_csv(s.TABLES / f"removal{ending}.csv", index=False)
        print(f"\nDesign: {design}\n{table.round(2).to_string(index=False)}")


if __name__ == "__main__":     # true only when this file is run directly
    main()
