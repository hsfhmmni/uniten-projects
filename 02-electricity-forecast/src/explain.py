"""
explain.py  -  STEP 6: open the models up and see what drives each forecast.

Run from the 02-electricity-forecast folder with:   python src/explain.py
(walk_forward.py must be run first)

SHAP (SHapley Additive exPlanations) splits one forecast into parts, one per
feature. Made-up example: "start from the average; add some because last month
was high; subtract some because it is February". The parts always add up to
the forecast. The average size of a feature's part, ignoring plus or minus, is
its importance.

SHAP explains what the MODEL did. It does not prove what causes electricity use.

It makes   output/tables/shap_importance.csv            the main design
           output/tables/shap_importance_original.csv   without the new drivers
"""

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
import shap                        # the SHAP library

import settings as s               # our own choices, from settings.py
from features import load_monthly, make_features
from models import MODELS, forecast


def explain_design(monthly, design, ending):
    """Explain every model of one design, for every year and seed."""
    chosen = pd.read_csv(s.TABLES / "selected_features.csv")   # from step 5
    # Keep only this design, and only the features that survived.
    chosen = chosen[(chosen["variant"] == design) & chosen["survived"]]
    # The saved forecasts, to check that we explain exactly the same models.
    saved = pd.read_csv(s.TABLES / "forecasts.csv", parse_dates=["date"])
    saved = saved[saved["variant"] == design].set_index(
        ["target", "method", "seed", "date"])["forecast"].sort_index()
    rows = []                                          # collects the results
    for target in s.TARGETS:
        print(f"  SHAP: {design}, {target}", flush=True)         # show progress
        X = make_features(monthly, target, s.VARIANTS[design])
        for year in s.TEST_YEARS:
            for seed in s.SEEDS:
                # Pick out the 8 features kept for this target, year and seed,
                # in the same order as the model received them.
                match = ((chosen["target"] == target) & (chosen["test_year"] == year)
                         & (chosen["seed"] == seed))
                names = chosen[match].sort_values("position")["feature"].tolist()
                for model_name in MODELS:
                    # Train the same model as in step 5 (same data, same seed).
                    values, model, X_train, X_test = forecast(
                        X, monthly[target], year, model_name, seed, names)
                    # If this fails, SHAP would be explaining a different model.
                    made = saved.loc[(target, model_name, seed)].loc[values.index]
                    assert np.allclose(values, made, atol=0.001), "not the same model"

                    def predict(table, trained=model):
                        """Give SHAP's plain number grid its column names back."""
                        return trained.predict(pd.DataFrame(table, columns=names))

                    # The "masker" holds the training months. SHAP hides a
                    # feature by swapping in its values from those months.
                    masker = shap.maskers.Independent(X_train, max_samples=len(X_train))
                    # "exact" tries every combination of the 8 features, so
                    # the result has no sampling error, and the same method
                    # works for all three models.
                    explainer = shap.Explainer(predict, masker, algorithm="exact")
                    parts = explainer(X_test, silent=True)   # 12 months x 8 features
                    # Check that the parts really add up to the forecasts.
                    rebuilt = parts.base_values + parts.values.sum(axis=1)
                    assert np.allclose(rebuilt, values), "SHAP parts do not add up"
                    importance = np.abs(parts.values).mean(axis=0)   # in MKWh
                    for name, size in zip(names, importance):
                        rows.append({"target": target, "model": model_name,
                                     "test_year": year, "seed": seed,
                                     "feature": name, "importance": size})
    table = pd.DataFrame(rows)                         # one long table
    table.to_csv(s.TABLES / f"shap_importance{ending}.csv", index=False, float_format="%.4f")


def main():
    """Run step 6 from start to finish."""
    monthly = load_monthly()                           # the tidy table
    for design, ending in s.RANKED_DESIGNS.items():    # main, then the check
        explain_design(monthly, design, ending)


if __name__ == "__main__":     # true only when this file is run directly
    main()
