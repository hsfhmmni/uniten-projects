# The project explained, step by step

This guide assumes no background in machine learning. For the results, see the
[README](README.md).

## The idea in one minute

Suppose you must guess next month's electricity use for Malaysia. The lazy guess is
"the same as this month last year". Machine learning (ML) means letting a program
find patterns in past months and use them to guess. The question is whether the
clever guess is really better than the lazy one, and whether knowing about the
economy helps.

## Step 1: Load, clean and line up the data

**File:** `src/load_clean.py`

Five files from DOSM (Department of Statistics Malaysia) are put into one table:
one row per month, one column per series. The electricity file comes from
[project 1](../01-energy-dashboard/README.md), which checks and documents it, so there is
only one copy. The four economic files are in this project. The code stops with an error if a value is
missing, if a month appears twice, or if the two sectors do not add up to the total.
Nothing was missing, so nothing had to be filled in.

## Step 2: Build the features

**File:** `src/features.py`

A **feature** is one piece of information given to the model. Each month gets 26:

| Features | How many | Why |
|---|---|---|
| Consumption 1, 2, 3 and 12 months ago | 4 | Recent level, and the same season last year |
| Five economic indicators, 1 and 3 months ago | 10 | The state of the economy |
| Calendar month | 12 | Some months are regularly higher or lower |

An older value used as a feature is called a **lag**.

The calendar month is **one-hot encoded**: twelve yes/no columns. If we wrote
December as 12 and January as 1, the model would think December is "12 times bigger".

**Leakage** means using information you would not have had at the time. It is like
seeing the exam answers first. `tests/test_leakage.py` checks for it by replacing
every number from a chosen month onwards with nonsense and running everything again.
The earlier forecasts must not change at all, and they do not. The test also builds
a leak on purpose, to prove that it would notice one.

## Step 3: The simple methods (baselines)

**File:** `src/models.py`

| Method | The guess |
|---|---|
| Seasonal naive | Same month last year |
| Trend + month | A straight line through time, plus a fixed amount for each month |
| Naive + latest growth | Same month last year, multiplied by last month's yearly growth |

Example of the third, with made-up numbers: if last June was 100, and May this year
was 5% above May last year, guess 105.

Without baselines, "our model is only 5% wrong" sounds good. With them, we can see
that a one-line formula does better.

## Step 4: Choose the features (hybrid selection)

**File:** `src/models.py`, function `choose_features`

With 26 features and only 36 months, a model can easily find patterns that are just
coincidence. So we cut the list down in two stages:

1. **Filter.** Score each feature on its own by **correlation** (how closely it moves
   with consumption, from 0 to 1 when direction is ignored). Keep the best 15. This is
   quick, but looks at each feature alone.
2. **Wrapper.** Use **recursive feature elimination (RFE)**: train a Random Forest, drop
   the feature it used least, and repeat until 8 are left. This is slower, but sees how
   features work together.

Using a filter and then a wrapper is called **hybrid** selection. It is done again for
every training period and only sees the training months. Choosing features with all the
data first is a common form of leakage.

## Step 5: The three ML models

| Model | How it works | Weakness seen here |
|---|---|---|
| Linear Regression | Multiplies each feature by a weight and adds them up | Can go badly wrong when a feature moves outside its past range |
| Random Forest | Averages 100 decision trees (flow charts of yes/no questions), each grown on a random re-draw of the months | Cannot guess higher than anything it has seen |
| AdaBoost | Builds 50 small trees in a row, each focusing on the months the earlier ones got wrong | The same, and easily upset by unusual months |

They are kept small because large models memorise small data.

## Step 6: Test fairly (walk-forward validation)

**File:** `src/walk_forward.py`

| Learn from | Then forecast |
|---|---|
| 2019-2021 | 2022 |
| 2019-2022 | 2023 |
| 2019-2023 | 2024 |

The months are never shuffled, because shuffling would let a model learn from 2024
in order to "forecast" 2022. Learning starts in 2019 because the 12-month lag needs
a year of history.

## Step 7: Judge on three axes

**File:** `src/report.py`

1. **Accuracy.** MAE (mean absolute error) is the average miss in MKWh (millions of
   kilowatt-hours). MAPE (mean absolute percentage error) is the same as a percentage,
   so that sectors of different size can be compared.
2. **Stability.** Random Forest and AdaBoost use random numbers. A **seed** fixes them.
   We run five seeds and three test years. If the score jumps around, we cannot rely
   on it.
3. **Explainability.** Can we say why the model gave its answer, and is the reason the
   same each year?

A small win can be luck. The **bootstrap** checks this: re-draw the 36 test months
10,000 times and see how the saving varies. If the middle 95% of the results includes
zero, the win is not convincing. Months are drawn in runs of six, because neighbouring
months tend to have similar errors.

## Step 8: Explain the model with SHAP

**File:** `src/explain.py`

SHAP (SHapley Additive exPlanations) splits each forecast between the features, like
splitting a restaurant bill fairly. It starts from the average and shows how much each
feature pushed the forecast up or down. The code checks that the pieces add up to the
forecast. A feature with large pushes is important **to the model**. It may still be a
misleading feature.

## Step 9: Is the help real? The sugar-pill test

**Files:** `src/walk_forward.py` and `src/report.py`

In a medical trial, a real pill is compared with a sugar pill (a **placebo**). Here the
placebo is a made-up series of random numbers that has nothing to do with electricity.
If adding exports lowers the error, but random series lower it just as often, we cannot
say that exports helped.

This check changed the conclusion. Five real indicators together seemed to cut one
model's error by 40%, but groups of five random series did at least as well 30% of the
time.

One possible reason, which we did not test: the extra series push some weaker
calendar-month columns out of the final eight features.

## Step 10: Does the design matter?

The main experiment was repeated with one thing changed each time:

| Name in the tables | What changes |
|---|---|
| `main` | Nothing. This is the original design |
| `no_economics` | No economic data |
| `publication_delay` | Only older data: consumption 12 months ago, indicators 3 months ago |
| `predict_change` | Forecast the change since last year, not the level |
| `predict_change_no_economics` | The same, without economic data |
| `mutual_information` | A different filter, which can also find links that are not straight lines |
| `no_selection` | Use all 26 features |

When all features are used, Linear Regression gives the same answer for the level and
for the change. Last year's value is already one of its features, so the two are the
same sum written in two ways.

## Questions you may be asked

**Why did ML not win?**
Consumption was growing 5-7% a year, tree models cannot forecast above what they have
seen, and there were only 36 to 60 months to learn from.

**Does that mean ML is useless for electricity?**
No. It means it did not help with this small monthly data. Hourly data with weather
would be a very different problem.

**Why is CPI important in SHAP but not useful?**
CPI (Consumer Price Index) rises almost every month, and so does consumption over the
years. The model uses CPI like a clock. That fits the past, but it does not reliably
improve the next forecast.

**Why not use GDP (Gross Domestic Product)?**
It is published every three months. Spreading it over months would mean inventing
values.

**Why add a baseline that nobody asked for?**
The ML models see last month's consumption, and the original baselines do not. Without
a simple method that also sees it, ML could win just by having fresher data.

**Do the results contradict earlier studies linking the economy and energy?**
No. They ask a different question: what moves together over decades. We ask what
improves a forecast for next month.

**What would you do next?**
Add temperature, working days and festive dates, use more years once DOSM publishes
them, and repeat the test with the data exactly as it was published at the time.
