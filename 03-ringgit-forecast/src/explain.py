"""
explain.py  -  STEP 6: open the models up and see what drives each prediction.

Run from the 03-ringgit-forecast folder with:   python src/explain.py
(walk_forward.py must be run first)

SHAP (SHapley Additive exPlanations) splits one prediction into parts, one per
feature. Made-up example: "start from 52% for up; add 3 points because the
dollar fell this week; subtract 1 because it is Friday". The parts always add
up to the prediction. The average size of a feature's part, ignoring plus or
minus, is its importance.

SHAP explains what the MODEL did. It does not prove what moves the ringgit.

It makes   output/tables/shap_importance.csv              the main design
           output/tables/shap_importance_price_only.csv   without BNM's indicators
"""

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
import shap                        # the SHAP library
from joblib import Parallel, delayed   # uses every processor core, to save time

import settings as s               # our own choices, from settings.py
from features import load_daily, make_features, make_target
from models import MODELS, train, up_score

BACKGROUND = 100                   # training days SHAP uses as "normal" days


def explain_one(X, y, year, seed, name, chosen, made):
    """SHAP importance of the 6 chosen features for one trained model.

    made: the scores saved in step 5, to check that this is the same model.
    """
    # Train the same model as in step 5 (same data, same seed).
    model, X_train, X_test = train(X, y, year, name, seed, chosen)
    assert np.allclose(up_score(model, X_test), made.loc[X_test.index], atol=1e-5), \
        "not the same model"

    def predict(table):
        """Give SHAP's plain number grid its column names back."""
        return model.predict_proba(pd.DataFrame(table, columns=chosen))[:, 1]

    # SHAP hides a feature by swapping in its values from normal days. We give
    # it 100 training days, evenly spread over the whole training period.
    rows = np.linspace(0, len(X_train) - 1, BACKGROUND).astype(int)
    masker = shap.maskers.Independent(X_train.iloc[rows], max_samples=BACKGROUND)
    # "exact" tries every combination of the 6 features, so the same method
    # works for all three models.
    explainer = shap.Explainer(predict, masker, algorithm="exact")
    parts = explainer(X_test, silent=True)             # test days x 6 features
    # Check that the parts really add up to the predictions.
    rebuilt = parts.base_values + parts.values.sum(axis=1)
    assert np.allclose(rebuilt, up_score(model, X_test)), "SHAP parts do not add up"
    importance = 100 * np.abs(parts.values).mean(axis=0)     # percentage points
    return pd.DataFrame({"model": name, "test_year": year, "seed": seed,
                         "feature": chosen, "importance": importance})


def main():
    """Explain every model of both designs, for every year and seed."""
    daily = load_daily()                               # the tidy table
    y = make_target(daily)                             # the answers
    everything = pd.read_csv(s.TABLES / "selected_features.csv")   # from step 5
    saved = pd.read_csv(s.TABLES / "predictions.csv", parse_dates=["date"])
    for design in (s.RANKING_DESIGN, s.RANKING_CHECK_DESIGN):   # main, then the check
        X = make_features(daily, s.VARIANTS[design])
        kept = everything[(everything["variant"] == design) & everything["survived"]]
        # The saved scores, to check that we explain exactly the same models.
        made = saved[saved["variant"] == design].set_index(["method", "seed", "date"])["score"]
        made = made.sort_index()
        jobs = []                                      # the list of work to do
        for (year, seed), rows in kept.groupby(["test_year", "seed"]):
            for name in MODELS:
                jobs.append(delayed(explain_one)(X, y, year, seed, name,
                                                 rows["feature"].tolist(),
                                                 made.loc[(name, seed)]))
        results = Parallel(n_jobs=-1)(jobs)            # do them all
        pd.concat(results).to_csv(s.TABLES / f"shap_importance{s.ending(design)}.csv",
                                  index=False, float_format="%.5f")
        print(f"{design}: explained {len(results)} trained models")


if __name__ == "__main__":     # true only when this file is run directly
    main()
