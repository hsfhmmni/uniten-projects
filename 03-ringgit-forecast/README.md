# Can machine learning predict the ringgit?

**No. No machine learning model beat the best simple rule at predicting whether the US dollar would cost more ringgit 5 trading days later.**

**Random data errors changed the models' explanations more than their accuracy, while a white-box stress test did the opposite.**

By Hasif Hammani Mohd Alizam

**[Open the live page](https://hsfhmmni.github.io/uniten-projects/03-ringgit-forecast/)**, or download
[forecast.html](output/forecast.html), which works without internet.

Machine learning (ML) models used market data from Bank Negara Malaysia (BNM), the central bank, and were tested on
2019 to 2024.

## The answer

1. **ML did not win.** Random Forest, the best model, scored 51.4% (a coin flip scores 50%). The rule that the last
   5-day direction continues (momentum) scored 53.1%, and even that could be luck.
2. **No BNM indicator carried a signal we can trust.** Random numbers often did as well.
3. **Nothing was stable.** Random Forest scored 61.5% in 2020 and 44.5% in 2022.
4. **Data errors moved the explanations more than the accuracy.** With noise of 0.5% on every day, only about 1 of
   each model's top 3 SHAP (SHapley Additive exPlanations) features stayed the same. A stress test cut accuracy by up to
   3.3 points but left the top features almost unchanged.

![Balanced accuracy of every method in every year](output/charts/balanced_accuracy.png)

| Method | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Average |
|---|---|---|---|---|---|---|---|
| Momentum | 52.8 | 48.3 | 57.5 | 46.0 | 56.8 | 57.1 | **53.1** |
| *Random Forest* | 50.3 | 61.5 | 49.9 | 44.5 | 50.6 | 51.8 | **51.4** |
| Most common class | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | **50.0** |
| Random guess | 49.3 | 50.5 | 49.9 | 50.9 | 49.5 | 47.4 | **49.6** |
| *Logistic Regression* | 47.5 | 50.2 | 50.0 | 48.9 | 46.9 | 51.2 | **49.1** |
| *AdaBoost* | 45.0 | 49.6 | 45.3 | 47.8 | 50.3 | 45.7 | **47.3** |
| Mean reversion | 47.2 | 51.7 | 42.5 | 54.0 | 43.2 | 42.9 | **46.9** |

Balanced accuracy in %. ML models are in italics. The multi-criteria ranking is in
[DETAILS.md](DETAILS.md#results-of-the-fuzzy-ranking).

## Robustness to data errors

![Change in balanced accuracy and SHAP overlap against the size of the error](output/charts/robustness.png)

| Rank | Model | Score | First in | Warning |
|---|---|---|---|---|
| 1 | *Random Forest* | 1.404 | 21 of 24 settings | - |
| 2 | *Logistic Regression* | 1.323 | 3 of 24 | no skill shown |
| 3 | *AdaBoost* | 1.284 | 0 of 24 | no skill shown |

A ranking of the ML models on skill, robustness and stability, with rule-based opinions defined by the author, not
expert opinions. The details are in [DETAILS.md](DETAILS.md#7-robustness-to-data-errors).

## How it was tested

- Each year is predicted from earlier years only, with a 5-day gap. A test checks that no prediction sees the future.
- The rule for beats was fixed first. **No model passed.**

## Main limitations

1. BNM's reference rate starts in June 2016, not January 2015 as planned.
2. US interest rates, oil prices and world news are not included.
3. There are only six test years, and the differences are small.

## How to run it

With Python from python.org, in this folder (about 20 minutes; the robustness study, `python src/robustness.py`, takes
about 4.5 hours more), run these commands.

```
python -m pip install -r requirements.txt
python src/run_all.py
```

## Data

The data comes from Bank Negara Malaysia. It was downloaded on 17 December 2026 and is included here. Data and information are subject to
[Terms of Use for BNM Datasets](https://data.bnm.gov.my/terms-of-use).

**Read more:** [EXPLAINED.md](EXPLAINED.md) for beginners, [DETAILS.md](DETAILS.md) for every table and limitation.

I built this project with help from AI coding tools. Every number here is produced by the code in this folder, and I checked the results and the leakage test myself.
