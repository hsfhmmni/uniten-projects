# The project explained, step by step

This guide assumes no background in machine learning. For the results, see the
[README](README.md).

## The idea in one minute

Suppose you must guess next month's electricity use for Malaysia. The lazy guess is
that it will be the same as this month last year. Machine learning (ML) means letting a program
find patterns in past months and use them to guess. The question is whether the
clever guess is really better than the lazy one, and whether knowing about the
economy helps.

## Step 1: Load, clean and line up the data

**File:** `src/load_clean.py`

Five files from DOSM (Department of Statistics Malaysia) are put into one table, with
one row per month and one column per series. The electricity file comes from
[project 1](../01-energy-dashboard/README.md), which checks and documents it, so there is
only one copy. The four economic files are in this project. The code stops with an error if a value is
missing, if a month appears twice, or if the two sectors do not add up to the total.
Nothing was missing, so nothing had to be filled in.

**File:** `src/drivers.py`

Three more inputs, called the new drivers, are prepared here.

- **Temperature.** The average of the previous month, from a worldwide weather record called ERA5. Five
  cities are combined, and a city counts more if more people live near it.
- **Working days.** Monday to Friday, minus public holidays. Holidays announced at the last minute are
  left out, because a forecaster could not have known them.
- **Ramadan.** The share of the month's days that fall in Ramadan.

## Step 2: Build the features

**File:** `src/features.py`

A **feature** is one piece of information given to the model. Each month gets the 29 below.

| Features | How many | Why |
|---|---|---|
| Consumption 1, 2, 3 and 12 months ago | 4 | Recent level, and the same season last year |
| Five economic indicators, 1 and 3 months ago | 10 | The state of the economy |
| Calendar month | 12 | Some months are regularly higher or lower |
| Temperature last month, working days, Ramadan | 3 | Air conditioning, office hours, changed routines |

An older value used as a feature is called a **lag**.

The calendar month is **one-hot encoded**, which means it becomes twelve yes/no columns. If we wrote
December as 12 and January as 1, the model would think December is 12 times bigger.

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

Here is an example of the third, with made-up numbers. If last June was 100, and May this year
was 5% above May last year, guess 105.

Without baselines, a claim that our model is only 5% wrong sounds good. With them, we can see
that a one-line formula does better.

## Step 4: Choose the features (hybrid selection)

**File:** `src/models.py`, function `choose_features`

With 29 features and only 36 months, a model can easily find patterns that are just
coincidence. So we cut the list down in two stages.

1. **Filter.** Score each feature on its own by **correlation** (how closely it moves
   with consumption, from 0 to 1 when direction is ignored). Keep the best 15. This is
   quick, but looks at each feature alone.
2. **Wrapper.** Use **recursive feature elimination (RFE)**. Train a Random Forest, drop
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
in order to forecast 2022. Learning starts in 2019 because the 12-month lag needs
a year of history.

**Forecasting further ahead.** We also forecast 3 and 12 months ahead. To forecast June three months
early, you are standing in March, so nothing from April or May may be used. The same goes for training, so the
model may only learn from months that were already known. The leakage test checks this too.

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

A small win can be luck. The **bootstrap** checks this. It re-draws the 36 test months
10,000 times and sees how the saving varies. If the middle 95% of the results includes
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

One possible reason, which we did not test, is that the extra series push some weaker
calendar-month columns out of the final eight features.

The new drivers get their own version of this test. Their real values are shuffled, so that each number is
realistic but belongs to the wrong month.

## Step 10: Does the design matter?

The main experiment was repeated with one thing changed each time.

| Name in the tables | What changes |
|---|---|
| `main` | Nothing. This is the main design, with the new drivers |
| `publication_delay` | Much older data, because official figures are published late |
| `predict_change` | Forecast the change since last year, not the level |
| `perfect_weather` | The real temperature of the forecast month. **Not a real forecast**, only an upper limit |
| `original` and the rest | The designs from before the new drivers. They are in the appendix of DETAILS.md |

Linear Regression gives exactly the same answer for the level and for the change whenever last year's value is
one of its features, because the two are the same sum written in two ways.

## Step 11: Is the difference more than luck?

**File:** `framework/significance.py`

The **Diebold-Mariano test** compares two methods month by month. If one is better by a steady amount, the
difference is probably real. If the advantage jumps up and down, it may be luck.

The answer is a **p-value**, which is the chance of seeing a difference at least this big if the two methods were really
equally good. Below 5% is usually called significant. We use a correction for small samples, because 36 months is
not many. We also use **Holm's correction**. If you run many tests, some look significant by luck alone, so the bar
is raised.

## Step 12: Do the top features really help?

**File:** `src/removal.py`

SHAP says which features the model relied on most. Suppose a student says one textbook helped them most. Take the
book away, let them study again, and repeat the exam. If the marks go up, the book was not helping.

We remove the top 1, 2 and 3 features, train again, and compare with removing every other possible choice. This is
called a **RemOve And Retrain (ROAR)** style test. For total and commercial use, the forecasts got better without the
top features. That suggests **overfitting**, which means the model learned patterns that were true only in the past.

This does not mean that SHAP was wrong about the model. It means that what the model relied on was not useful.

## Step 13: Judge on several criteria at once (fuzzy ranking)

**Files:** `framework/fuzzy_ranking.py` and `src/ranking.py`

A method can be accurate but unstable. How do we combine the two? We use **2TLFFDOSM**, the 2-Tuple Linguistic
Fermatean Fuzzy Decision by Opinion Score Method. The name is long, but the idea is simple. Turn every number into an
opinion in words, then turn the words into one score.

The example below uses **made-up numbers** for three models and three criteria. You can follow it with a calculator.

| Model | MAPE | Seed spread | Top-3 features shared |
|---|---|---|---|
| A | 4.0 | 0.20 | 2.5 |
| B | 4.3 | 0.06 | 2.3 |
| C | 5.0 | 0.03 | 1.8 |

**1. How far is each from the ideal?**

- For accuracy, the ideal is the lowest MAPE, 4.0. For B, (4.3 - 4.0) / 4.0 = 7.5%.
- For seed spread, the ideal is 0. Divide by one fixed number for everybody. In the real project that is the MAPE of same
  month last year. Here we pretend it is 4.0. For B, 0.06 / 4.0 = 1.5%.
- For top-3 shared, the ideal is 3. For B, (3 - 2.3) / 3 = 23.3%.

**2. Turn each distance into an opinion.** These are rule-based opinions defined by the author, not expert opinions.

| Distance | Opinion | Good | Bad |
|---|---|---|---|
| up to 5% | Negligible deviation | 5 | 1 |
| up to 10% | Minimal difference | 4 | 2 |
| up to 20% | Moderate discrepancy | 3 | 3 |
| up to 40% | Substantial variation | 2 | 4 |
| over 40% | Considerable shift | 1 | 5 |

| Model | MAPE | Seed spread | Top-3 shared |
|---|---|---|---|
| A | 0%, negligible | 5%, negligible | 16.7%, moderate |
| B | 7.5%, minimal | 1.5%, negligible | 23.3%, substantial |
| C | 25%, substantial | 0.8%, negligible | 40%, substantial |

**3. Combine the opinions.** For B the good grades are 4, 5 and 2, and the bad grades are 2, 1 and 4. The weights are
equal.

- For the good part, work out 1 - (grade / 6)^3 for each, which gives 0.7037, 0.4213 and 0.9630. Multiplying them gives 0.2855. The cube root is
  0.6585. Subtracting that from 1 gives **0.3415**.
- For the bad part, (2/6) x (1/6) x (4/6) = **0.0370**. (With three equal weights, a cube root and a cube cancel out.)

**4. Score** = 1 + good part - bad part = 1 + 0.3415 - 0.0370 = **1.305**.

| Model | Sum | Score | Rank |
|---|---|---|---|
| A | 1 + 0.4625 - 0.0139 | 1.449 | 1 |
| B | 1 + 0.3415 - 0.0370 | 1.305 | 2 |
| C | 1 + 0.2690 - 0.0741 | 1.195 | 3 |

The test file checks this exact example. We then repeat the real ranking with other weights and wider or narrower bands.
If the winner changes, we should not trust it. Here the winner never changed.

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
No. They ask a different question, which is what moves together over decades. We ask what
improves a forecast for next month.

**Did the fuzzy ranking change the answer?**
No. It confirmed it. Its extra value is that it compares the ML models with each other and shows stability and
explanations, not only accuracy.

**Are the opinions from experts?**
No. They come from a fixed rule that I set. The code can read real expert opinions from a file later.

**Does temperature help?**
There is weak evidence. It helped in 3 of 18 tests, all with Random Forest. That fits what we would expect, because
hot months mean more air conditioning, but it is not strong proof.

**What would you do next?**
Ask real experts for their opinions, use the same framework for the ringgit project, use more years once DOSM
publishes them, and repeat the test with the data exactly as it was published at the time.
