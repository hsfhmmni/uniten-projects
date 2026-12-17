# Details

By Hasif Hammani Mohd Alizam. The results and limitations are in the [README](README.md).

## Corrections

### 17 December 2026: the SHAP step explained slightly different models

**What was wrong.** SHAP (SHapley Additive exPlanations) shows how much each input mattered to a
model. The forecasting step gave each model its 8 chosen features in one order. The SHAP step
listed the same 8 features in another order. Random Forest and AdaBoost can give slightly
different results when the order changes, because the order affects how ties between equally good
splits are broken. In this project both models consider all 8 features at every split, so ties are
the only reason. So SHAP was explaining models that were close to, but not exactly, the ones that
made the forecasts.

**What changed.** Only the SHAP results for Random Forest and AdaBoost. This is the average number
of top-three features that two test years share, out of 3:

| Sector | Model | Before | After |
|---|---|---|---|
| Total | Random Forest | 0.87 | 0.93 |
| Total | AdaBoost | 0.93 | 0.73 |
| Commercial | Random Forest | 1.27 | 1.20 |
| Commercial | AdaBoost | 1.00 | 0.80 |
| Domestic | Random Forest | 3.00 | 3.00 |
| Domestic | AdaBoost | 2.87 | 2.60 |

In the chart of what the Random Forest relied on, no three-year average share moved by more than 1
percentage point. The most important input changed in one case. For total consumption in 2023 it was
exports (32%, with consumer prices at 30%), and it is now consumer prices (31%, with exports at
30%). The web page therefore now says that consumer prices mattered most in all three years.

**What did not change.** Every forecast, every error, the choice of features, the tests of the
economic indicators and the conclusions. The saved tables for these are identical before and
after. Linear Regression's SHAP results did not change either, because the order of the features does not
matter to it.

**How it was fixed.** `walk_forward.py` now saves the order of the features, and `explain.py` uses
it. `explain.py` also stops with an error if the model it explains does not give exactly the saved
forecasts, so this cannot happen again unnoticed.
