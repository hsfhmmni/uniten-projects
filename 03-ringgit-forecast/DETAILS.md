# Details: every table, limitation and reference

By Hasif Hammani Mohd Alizam. For the short version, read the [README](README.md). For a
beginner's walk-through, read [EXPLAINED.md](EXPLAINED.md).

**Words used here.** USD/MYR is the price of one US dollar (USD) in ringgit (MYR). BNM is Bank
Negara Malaysia. OPR is the Overnight Policy Rate, the interest rate BNM sets. FX is foreign
exchange. ML is machine learning.

## 1. Main results

| Method | Balanced accuracy | F1 | AUC | Year range | Seed spread | Gain over momentum (95% range) | Years better | Meaningfully beats? |
|---|---|---|---|---|---|---|---|---|
| Momentum | 53.1 | 56.5 | 53.1 | 11.5 | 0.00 | (reference) | - | - |
| Random Forest | 51.4 | 47.3 | 50.6 | 17.1 | 0.51 | -1.7 (-5.6 to +3.3) | 1 of 6 | No |
| Most common class | 50.0 | 69.6 | 50.0 | 0.0 | 0.00 | - | - | - |
| Random guess | 49.6 | 52.6 | 49.3 | 3.5 | 0.66 | - | - | - |
| Logistic Regression | 49.1 | 40.6 | 54.7 | 4.4 | 0.10 | -4.0 (-8.1 to +1.0) | 2 of 6 | No |
| AdaBoost | 47.3 | 50.6 | 48.8 | 5.4 | 0.66 | -5.8 (-10.6 to +0.1) | 2 of 6 | No |
| Mean reversion | 46.9 | 45.9 | 46.9 | 11.5 | 0.00 | - | - | - |

- **Balanced accuracy:** the average of the share of up days and the share of not up days
  answered correctly. A coin flip scores 50%.
- **F1:** one score that punishes both false up calls and missed up days. Always answering
  up gives a high F1 here without any skill, so it should not be read alone.
- **AUC** (area under the ROC, or receiver operating characteristic, curve): the chance that a
  random up day gets a higher score than a random not up day. 50% means no skill.
- **Year range:** best year minus worst year, in percentage points. **Seed spread:** the
  standard deviation across five random seeds (fixed starting points for randomness).

**The rule, fixed before any result.** A model must have higher balanced accuracy than the best
baseline in at least 5 of 6 years, and the 95% block-bootstrap range for the gain must stay
above zero. Best baseline means the simple method with the highest six-year average, which
was momentum. No model passed. Random Forest did score above the other three simple methods, but
none of those gains passed the rule either.

### Every score in every year

Averages over five seeds, in %.

| Method | Score | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Momentum | Balanced accuracy | 52.8 | 48.3 | 57.5 | 46.0 | 56.8 | 57.1 |
|  | F1 | 54.2 | 41.7 | 60.6 | 61.1 | 61.8 | 59.6 |
|  | AUC | 52.8 | 48.3 | 57.5 | 46.0 | 56.8 | 57.1 |
| Random Forest | Balanced accuracy | 50.3 | 61.5 | 49.9 | 44.5 | 50.6 | 51.8 |
|  | F1 | 60.2 | 63.6 | 0.0 | 34.8 | 69.4 | 55.5 |
|  | AUC | 53.0 | 61.0 | 42.3 | 41.9 | 52.9 | 52.2 |
| Most common class | Balanced accuracy | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
|  | F1 | 68.1 | 60.7 | 70.2 | 77.6 | 72.3 | 68.7 |
|  | AUC | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 |
| Random guess | Balanced accuracy | 49.3 | 50.5 | 49.9 | 50.9 | 49.5 | 47.4 |
|  | F1 | 51.6 | 48.2 | 53.3 | 58.3 | 54.3 | 50.1 |
|  | AUC | 48.7 | 49.5 | 49.5 | 51.3 | 50.1 | 46.6 |
| Logistic Regression | Balanced accuracy | 47.5 | 50.2 | 50.0 | 48.9 | 46.9 | 51.2 |
|  | F1 | 58.0 | 1.1 | 0.0 | 61.1 | 66.7 | 56.5 |
|  | AUC | 48.5 | 66.6 | 56.1 | 45.3 | 53.2 | 58.5 |
| AdaBoost | Balanced accuracy | 45.0 | 49.6 | 45.3 | 47.8 | 50.3 | 45.7 |
|  | F1 | 53.3 | 59.2 | 19.4 | 62.4 | 69.3 | 39.7 |
|  | AUC | 46.0 | 57.0 | 44.1 | 47.1 | 52.8 | 45.7 |
| Mean reversion | Balanced accuracy | 47.2 | 51.7 | 42.5 | 54.0 | 43.2 | 42.9 |
|  | F1 | 47.3 | 50.8 | 42.7 | 49.2 | 43.5 | 42.0 |
|  | AUC | 47.2 | 51.7 | 42.5 | 54.0 | 43.2 | 42.9 |

Logistic Regression has the highest AUC, mainly because of 2020. In that year it ranked the
days fairly well, but almost never answered up, so its balanced accuracy stayed near 50%. We did not
test whether this AUC could be luck.

### Every model against every simple method

Gain in balanced accuracy, in percentage points.

| Model | Against | Gain | 95% range | Years better | Passes the rule? |
|---|---|---|---|---|---|
| Logistic Regression | Random guess | -0.5 | -3.6 to +2.4 | 2 of 6 | No |
| Logistic Regression | Most common class | -0.9 | -4.1 to +2.1 | 2 of 6 | No |
| Logistic Regression | Momentum | -4.0 | -8.1 to +1.0 | 2 of 6 | No |
| Logistic Regression | Mean reversion | +2.2 | -3.7 to +6.7 | 4 of 6 | No |
| Random Forest | Random guess | +1.8 | -1.1 to +4.5 | 4 of 6 | No |
| Random Forest | Most common class | +1.4 | -1.4 to +4.0 | 4 of 6 | No |
| Random Forest | Momentum | -1.7 | -5.6 to +3.3 | 1 of 6 | No |
| Random Forest | Mean reversion | +4.5 | -1.1 to +8.6 | 5 of 6 | No |
| AdaBoost | Random guess | -2.3 | -5.4 to +0.9 | 1 of 6 | No |
| AdaBoost | Most common class | -2.7 | -5.7 to +0.4 | 1 of 6 | No |
| AdaBoost | Momentum | -5.8 | -10.6 to +0.1 | 2 of 6 | No |
| AdaBoost | Mean reversion | +0.4 | -4.5 to +4.1 | 3 of 6 | No |

## 2. When the models broke down

This is how often each method answered up, in % of days.

| Method | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|
| Random guess | 52.9 | 52.8 | 52.8 | 52.8 | 52.9 | 52.9 |
| Most common class | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| Momentum | 51.2 | 43.5 | 53.3 | 64.6 | 54.9 | 53.5 |
| Mean reversion | 48.8 | 56.5 | 46.7 | 35.4 | 45.1 | 46.5 |
| Logistic Regression | 72.0 | 0.3 | 0.0 | 60.7 | 88.0 | 59.0 |
| Random Forest | 71.6 | 69.8 | 0.1 | 29.6 | 88.8 | 55.6 |
| AdaBoost | 65.2 | 94.0 | 17.1 | 64.6 | 91.1 | 38.8 |

A model that gives the same answer almost every day cannot do better than about 50%. The
reasons below are **possible explanations, not proven causes**.

| Year | What happened | Possible explanation |
|---|---|---|
| 2019 | AdaBoost had its worst year | The shortest training period: 587 days |
| 2020 | Logistic Regression almost never answered up. Random Forest had its best year | BNM cut the OPR four times. The models had hardly seen such low rates. One good year for one model can also be luck |
| 2021 | Random Forest and Logistic Regression almost never answered up, but the rate rose on 54.1% of days | The overnight rate stayed between 1.71% and 1.76%, far below most of the training years |
| 2022 | Random Forest had its worst year, and so did momentum | BNM linked the strong dollar to aggressive interest rate policy in the US [8]. US rates are not among the inputs |

## 3. The BNM indicators

### All indicators together, real against random

The fakes are random series with a similar amount of movement, put through the same steps.
Random sets as good counts how many of the 100 fake sets scored at least as well.

| Model | No indicators | Real indicators | Random, middle result | Random, 95% range | Random sets as good |
|---|---|---|---|---|---|
| Logistic Regression | 50.4 | 49.1 | 50.5 | 47.3 to 54.2 | 76 of 100 |
| Random Forest | 48.6 | 51.4 | 49.4 | 46.0 to 54.1 | 15 of 100 |
| AdaBoost | 49.8 | 47.3 | 49.4 | 46.4 to 53.4 | 87 of 100 |

Selection kept 4.0 real indicator features out of 6 on average, and
4.4 fake ones when only fakes were offered. **Being chosen is not proof of being
useful.**

![Real indicators against random numbers](output/charts/real_vs_placebo.png)

### Each indicator alone

Change in balanced accuracy, in points, when one indicator is added to past USD/MYR moves and
the day of the week. To pass, it had to help in at least 5 of 6 years, and at most 5 of its 100
fake versions could do as well.

| Indicator | Model | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Average | Score with it | Fakes as good | Pass? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Interbank rate | Logistic Regression | +2.0 | -2.0 | +9.2 | -7.4 | -1.9 | -0.8 | -0.2 | 50.5 | 62 | No |
| Interbank rate | Random Forest | +4.4 | +1.2 | +4.7 | +2.0 | +3.2 | +1.8 | +2.9 | 51.2 | 15 | No |
| Interbank rate | AdaBoost | +1.5 | +0.9 | +6.9 | +1.3 | +0.8 | +1.1 | +2.1 | 51.8 | 8 | No |
| Islamic interbank rate | Logistic Regression | +2.0 | -2.0 | +9.2 | -6.9 | -2.7 | -0.2 | -0.1 | 50.5 | 43 | No |
| Islamic interbank rate | Random Forest | +3.3 | +4.4 | +3.3 | -1.6 | +3.1 | +5.0 | +2.9 | 51.2 | 7 | No |
| Islamic interbank rate | AdaBoost | -3.1 | +5.8 | +6.9 | +1.3 | +1.0 | +0.8 | +2.1 | 51.9 | 3 | **Yes** |
| FX turnover | Logistic Regression | +0.0 | +0.9 | +2.7 | -2.2 | -0.1 | +0.9 | +0.4 | 51.0 | 18 | No |
| FX turnover | Random Forest | -0.3 | +0.8 | +1.3 | +1.5 | +1.1 | +1.4 | +1.0 | 49.3 | 11 | No |
| FX turnover | AdaBoost | -1.6 | +1.5 | -1.5 | -1.9 | +0.0 | +0.0 | -0.6 | 49.2 | 71 | No |
| Swap volume | Logistic Regression | +0.4 | -0.3 | +0.0 | -3.2 | +0.0 | +0.0 | -0.5 | 50.1 | 72 | No |
| Swap volume | Random Forest | -0.2 | +0.7 | -1.2 | -0.9 | +0.8 | +2.0 | +0.2 | 48.5 | 83 | No |
| Swap volume | AdaBoost | +0.0 | +0.0 | -1.7 | -2.2 | +0.0 | +0.0 | -0.7 | 49.1 | 79 | No |
| Gold price (Kijang Emas) | Logistic Regression | +4.7 | -1.1 | +5.8 | +1.4 | +4.0 | -5.0 | +1.6 | 52.3 | 4 | No |
| Gold price (Kijang Emas) | Random Forest | -0.6 | -4.1 | +0.1 | +1.9 | +5.5 | +0.2 | +0.5 | 48.8 | 69 | No |
| Gold price (Kijang Emas) | AdaBoost | -0.4 | -0.7 | -1.1 | +0.1 | +4.2 | -0.4 | +0.3 | 50.1 | 13 | No |
| Policy rate (OPR) decisions | Logistic Regression | -8.4 | -3.0 | +11.1 | -6.4 | -4.1 | +2.3 | -1.4 | 49.2 | 83 | No |
| Policy rate (OPR) decisions | Random Forest | -4.0 | -1.0 | +3.2 | -0.5 | +1.1 | +2.5 | +0.2 | 48.6 | 70 | No |
| Policy rate (OPR) decisions | AdaBoost | -8.2 | -5.8 | +4.6 | -0.9 | +1.0 | +2.0 | -1.2 | 48.6 | 67 | No |

**One test of 18 passed:** the Islamic interbank rate with AdaBoost. We do not treat it as a real
signal, for three reasons.

- It scored exactly 50.0% in four of the six years, because it gave the same answer every day.
- Part of the gain is only that the starting model fell below 50% in some years.
- Fakes pass the same rule 3.1% of the time, so about 0.6 lucky passes are expected in 18 tests.

### Features that survived selection

Number of runs, out of 5 per year (one per seed) and 30 in total.

| Feature | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | All 30 | Passed the filter |
|---|---|---|---|---|---|---|---|---|
| `islamic_level` | 5 | 5 | 5 | 5 | 5 | 5 | 30 | 30 |
| `opr_days_since_change` | 5 | 5 | 5 | 5 | 5 | 5 | 30 | 30 |
| `usd_volatility` | 5 | 5 | 5 | 5 | 5 | 5 | 30 | 30 |
| `overnight_level` | 5 | 5 | 5 | 4 | 4 | 4 | 27 | 27 |
| `usd_return_20` | 0 | 0 | 5 | 5 | 5 | 5 | 20 | 20 |
| `gold_return_1` | 5 | 0 | 0 | 5 | 0 | 0 | 10 | 10 |
| `usd_return_5` | 0 | 0 | 0 | 0 | 5 | 5 | 10 | 10 |
| `overnight_change` | 3 | 2 | 1 | 1 | 1 | 1 | 9 | 24 |
| `overnight_minus_opr` | 2 | 4 | 0 | 0 | 0 | 0 | 6 | 20 |
| `turnover_ratio` | 0 | 0 | 4 | 0 | 0 | 0 | 4 | 5 |
| `islamic_change` | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 18 |
| `usd_return_1` | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 1 |
| `gold_return_5` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `opr_last_move` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 |
| `swaps_ratio` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `weekday_friday` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| `weekday_monday` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 17 |
| `weekday_thursday` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 21 |
| `weekday_tuesday` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 24 |
| `weekday_wednesday` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 |

## 4. What the models used (SHAP)

SHAP (SHapley Additive exPlanations) shares each prediction out between the features. It shows
what the model used, not what moves the ringgit. Shares in %.

| Model | Input | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Average |
|---|---|---|---|---|---|---|---|---|
| Logistic Regression | Past USD/MYR moves | 1 | 2 | 2 | 5 | 20 | 19 | 8 |
| Logistic Regression | Day of the week | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Logistic Regression | Interbank rate | 44 | 69 | 63 | 39 | 38 | 35 | 48 |
| Logistic Regression | Islamic interbank rate | 25 | 23 | 18 | 30 | 34 | 33 | 27 |
| Logistic Regression | FX turnover | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| Logistic Regression | Swap volume | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Logistic Regression | Gold price (Kijang Emas) | 6 | 0 | 0 | 5 | 0 | 0 | 2 |
| Logistic Regression | Policy rate (OPR) decisions | 23 | 6 | 15 | 21 | 8 | 14 | 14 |
| Random Forest | Past USD/MYR moves | 7 | 24 | 26 | 21 | 45 | 34 | 26 |
| Random Forest | Day of the week | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Random Forest | Interbank rate | 30 | 29 | 28 | 9 | 16 | 19 | 22 |
| Random Forest | Islamic interbank rate | 17 | 18 | 28 | 10 | 22 | 15 | 18 |
| Random Forest | FX turnover | 0 | 0 | 4 | 0 | 0 | 0 | 1 |
| Random Forest | Swap volume | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Random Forest | Gold price (Kijang Emas) | 8 | 0 | 0 | 6 | 0 | 0 | 2 |
| Random Forest | Policy rate (OPR) decisions | 38 | 29 | 15 | 54 | 17 | 31 | 31 |
| AdaBoost | Past USD/MYR moves | 0 | 0 | 33 | 0 | 57 | 0 | 15 |
| AdaBoost | Day of the week | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AdaBoost | Interbank rate | 0 | 0 | 17 | 0 | 1 | 43 | 10 |
| AdaBoost | Islamic interbank rate | 30 | 38 | 28 | 11 | 17 | 7 | 22 |
| AdaBoost | FX turnover | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AdaBoost | Swap volume | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AdaBoost | Gold price (Kijang Emas) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AdaBoost | Policy rate (OPR) decisions | 70 | 62 | 22 | 89 | 25 | 50 | 53 |

![SHAP importance for the Random Forest](output/charts/shap_best_model.png)

This is how many of the top 3 features are the same, on average (0 to 3).

| Model | Any two test years | One year and the next | Two seeds, same year |
|---|---|---|---|
| Logistic Regression | 2.5 | 2.6 | 2.7 |
| Random Forest | 1.8 | 1.8 | 2.6 |
| AdaBoost | 1.9 | 2.2 | 2.9 |

Logistic Regression used nearly the same features every year and still scored below 50%. A
stable explanation is not the same as a correct one.

## 5. The data

| Series | Trading days | Missing | Filled from earlier days | Longest run | Lowest | Highest |
|---|---|---|---|---|---|---|
| USD/MYR reference rate | 2,083 | 0 | 0 | 0 | 3.8595 | 4.7976 |
| Interbank rate | 2,083 | 2 | 2 | 1 | 1.71 | 3.29 |
| Islamic interbank rate | 2,083 | 5 | 5 | 1 | 1.56 | 3.25 |
| FX turnover | 2,083 | 4 | 4 | 1 | 4.39 | 57.7 |
| Swap volume | 2,083 | 5 | 5 | 1 | 438.73 | 9,499 |
| Kijang Emas, selling price | 2,083 | 20 | 20 | 2 | 5,103 | 12,901 |
| Interbank volume (not a feature) | 2,083 | 2 | 2 | 1 | 308.24 | 12,298 |

The units are USD/MYR in ringgit per dollar; rates in % a year; FX turnover in USD billion; swaps in
USD million; gold in ringgit per one-ounce coin; interbank volume in RM million. Every missing
date is listed in [data_check.csv](output/tables/data_check.csv).

**How often was the rate higher 5 trading days later?**

| Year | Days | Up days | Share |
|---|---|---|---|
| 2016 | 131 | 81 | 61.8% |
| 2017 | 239 | 88 | 36.8% |
| 2018 | 242 | 148 | 61.2% |
| 2019 | 244 | 126 | 51.6% |
| 2020 | 248 | 108 | 43.5% |
| 2021 | 246 | 133 | 54.1% |
| 2022 | 243 | 154 | 63.4% |
| 2023 | 244 | 138 | 56.6% |
| 2024 | 241 | 126 | 52.3% |
| all | 2,078 | 1,102 | 53.0% |

2016 starts on 20 June. The last 5 trading days of 2024 have no answer yet.

**Publication timing.** A prediction is made when the reference rate comes out, at 15:30.

| Series | What we found | Extra wait |
|---|---|---|
| USD/MYR reference rate | Confirmed: published at 15:30 the same day | none |
| Interbank rate | After 15:30: at 15:22 on 17 Dec 2026 the newest value was for 16 Dec | 1 trading day |
| Interbank volumes | Not confirmed. Saved and checked, but not used as a feature | 1 trading day |
| Islamic interbank rate | After 15:30: at 15:22 on 17 Dec 2026 the newest value was for 16 Dec | 1 trading day |
| FX turnover | After 15:30: scheduled for the evening, and sometimes later | 1 trading day |
| Swap volume | After 15:30: scheduled for the evening, and sometimes later | 1 trading day |
| Kijang Emas | Morning in Dec 2026, but not confirmed for 2016-2024, so we wait a day | 1 trading day |
| OPR decisions | Date confirmed, time of day not confirmed, so we wait a day | 1 trading day |
| Traded range | Only used to check the reference rate, never as a feature | 1 trading day |

**How the addresses were checked.** BNM's API (Application Programming Interface) documentation
site, apikijangportal.bnm.gov.my, returned error 520 on 17 December 2026, so its pages could not
be read. Instead, `tests/compare_official.py` compares the API answers with the official files on
data.bnm.gov.my, for 2015 to 2024.

| Series | Days compared | Days different | Largest difference |
|---|---|---|---|
| USD/MYR reference rate | 2,085 | 0 | 0 |
| Interbank rate | 3,081 | 0 | 0 |
| Islamic interbank rate | 3,225 | 0 | 0 |
| FX turnover (USD billion) | 2,447 | 1 | 0.00361 |
| Swap volume | 2,445 | 0 | 0 |
| Kijang Emas | 2,436 | 0 | 0 |
| Interbank volume | 3,081 | 0 | 0 |
| OPR decisions | 60 | 0 | 0 |
| Traded range, highest | 2,391 | 0 | 0 |
| Traded range, lowest | 2,391 | 0 | 0 |

Both places have exactly the same days for every series. The one different day is 23 November
2016, which is too small a difference to matter.

**Days used for learning and testing**

| Test year | Training days | From | To | Test days |
|---|---|---|---|---|
| 2019 | 587 | 2016-07-21 | 2018-12-21 | 244 |
| 2020 | 831 | 2016-07-21 | 2019-12-23 | 248 |
| 2021 | 1,079 | 2016-07-21 | 2020-12-23 | 246 |
| 2022 | 1,325 | 2016-07-21 | 2021-12-24 | 243 |
| 2023 | 1,568 | 2016-07-21 | 2022-12-22 | 244 |
| 2024 | 1,812 | 2016-07-21 | 2023-12-21 | 241 |

## 6. Decisions and changes

**Made because of the data, before any model was run**

1. **Start date.** The plan was January 2015. BNM publishes the reference rate from 20 June
   2016, so the study starts there. For earlier months the API answers with an empty list. After the
   20-day history is used up, the first usable day is 21 July 2016.
2. **Two days left out.** On 2 February 2024, the published rate, 4.4607, is outside BNM's own
   traded range that day, 4.7155 to 4.7320. 15 October 2017 is a Sunday. No value was replaced. All
   the other rates that could be checked (2,030 of 2,083) are inside their traded range
   ([source_check.csv](output/tables/source_check.csv)).
3. **Extra lag.** Every series except the reference rate waits one more trading day.
4. **Overnight rates only.** Longer interbank rates have many blank days. Of the 2,083 trading
   days, the 1-week rate is missing on 299 and the 1-month rate on 977.
5. **Interbank volumes** were saved and checked, but the planned list of features does not use them.

**Made after seeing the first results**

1. Two checks were added, saved in [later_checks.csv](output/tables/later_checks.csv). They show whether
   momentum beats 50%, and how many indicator tests pass by luck.
2. Two tables were added to explain the results. They show how often each method answered up, and how
   many days each model learned from.
3. **Predictions are saved with 6 decimals instead of 4.** A score of 0.50003 used to be rounded
   to 0.5000, which changed the answer from up to not up. Four balanced accuracy scores moved. They were
   Logistic Regression in 2023 (+0.29 points) and on average (+0.05), and Random Forest in 2024
   (+0.08) and on average (+0.01). Their F1, AUC and ranges moved slightly too. No conclusion changed.
4. **A later check of the whole project** (17 December 2026) added the comparison with BNM's official
   files and a test of the waiting times, and corrected some wording. It did not change any
   result.

The models, features, settings and the rule did not change after the first results. This cannot
be proved from the repository, because the rules and the results were first uploaded together.

**Is momentum real?** Its gain over 50% is +3.1 points, with a 95% range from -1.3 to
+6.3. The range includes zero, so it could be luck.

### The rules of the fuzzy ranking

The ranking method, its bands, its weights and its rule for ties are the same as in
[project 2](../02-electricity-forecast/DETAILS.md#2-fuzzy-multi-criteria-ranking). The opinions are
rule-based opinions defined by the author, not expert opinions. Every rule is in section 9 of
`src/settings.py`, which was committed before any ranking of this project was calculated. The rules are
not fully blind, because this project's accuracy and stability results were already known.

**Why accuracy is measured differently from project 2.** Project 2 measures the size of a miss, where
zero error is perfect and is the natural starting point. This project gives a yes or no prediction, and
a coin flip already gets half of them right. The meaningful zero point is therefore a coin flip, not
zero error. We use the edge over chance, which is balanced accuracy minus 50. The distance from the ideal is
(best edge - edge) / best edge, so a method at or below chance is 100% or more away from the best.

**Seed and year stability** are divided by 50, the score of a coin flip, so that every method is divided
by the same number.

**Two methods are not ranked.** Random guess and Most common class know nothing about the market.
Most common class always scores exactly 50%, which would earn it perfect marks for stability without any
skill. Both are shown as reference lines.

**No skill shown** marks any ranked method whose average is 50% or less. Its score is not changed.

### Results of the fuzzy ranking

Each cell shows the rank, the score in brackets (0 to 2, higher is better) and the range of ranks over all
settings, which is 18 for the five methods and 24 for the ML models. An equals sign (=) marks a tie.

**Five methods, three criteria**

| Method | Rank, main design | Flag | Rank, without BNM indicators | Flag |
|---|---|---|---|---|
| Momentum | 1 (1.427), 1 to 2 | - | 1 (1.427), always 1 | - |
| Logistic Regression | 2 (1.288), 1 to 2 | no skill shown | =2 (1.168), always 2 | - |
| AdaBoost | 3 (1.215), always 3 | no skill shown | =2 (1.168), always 2 | no skill shown |
| Mean reversion | =4 (1.168), 4 to 5 | no skill shown | =2 (1.168), always 2 | no skill shown |
| Random Forest | =4 (1.168), always 4 | - | =2 (1.168), always 2 | no skill shown |

**Three ML models, five criteria**

| Method | Rank, main design | Flag | Rank, without BNM indicators | Flag |
|---|---|---|---|---|
| Random Forest | 1 (1.239), 1 to 2 | - | 2 (1.047), always 2 | no skill shown |
| Logistic Regression | 2 (1.144), 1 to 2 | no skill shown | 1 (1.389), always 1 | - |
| AdaBoost | 3 (1.047), always 3 | no skill shown | 3 (1.004), always 3 | no skill shown |

**Reference lines, not ranked**

| Method | Edge over chance | Seed spread | Year range |
|---|---|---|---|
| Random guess | -0.40 | 0.66 | 3.50 |
| Most common class | +0.00 | 0.00 | 0.00 |

**What it shows**

- **Momentum, a simple rule, is first** in 17 of 18 settings, and in all 18 without the BNM indicators. This
  confirms the accuracy result.
- **Rank without skill means little.** Logistic Regression and AdaBoost rank above Random Forest among the five
  methods, although neither beats a coin flip. They are only steadier from year to year. Logistic Regression is even
  first in one setting. That is why the flag is shown beside every rank.
- **There is no reliable best ML model.** Random Forest is first in 18 of 24 settings with the BNM indicators.
  Without them, Logistic Regression is first in all 24, and Random Forest falls below a coin flip. In project 2
  the order of the ML models did not depend on the design.

**Every value, distance and opinion** (main design, main bands)

| Method | Edge over chance | Seed stability | Year stability |
|---|---|---|---|
| AdaBoost | -2.70; 186.9%; considerable | +0.66; 1.3%; negligible | +5.36; 10.7%; moderate |
| Logistic Regression | -0.89; 128.6%; considerable | +0.10; 0.2%; negligible | +4.36; 8.7%; minimal |
| Mean reversion | -3.11; 200.0%; considerable | +0.00; 0.0%; negligible | +11.50; 23.0%; substantial |
| Momentum | +3.11; 0.0%; negligible | +0.00; 0.0%; negligible | +11.50; 23.0%; substantial |
| Random Forest | +1.43; 54.1%; considerable | +0.51; 1.0%; negligible | +17.05; 34.1%; substantial |

| Method | Edge over chance | Seed stability | Year stability | Explanation stability | Usefulness of top features |
|---|---|---|---|---|---|
| Logistic Regression | -0.89; 162.3%; considerable | +0.10; 0.2%; negligible | +4.36; 8.7%; minimal | +2.48; 17.3%; moderate | -0.36; none above 0; considerable |
| Random Forest | +1.43; 0.0%; negligible | +0.51; 1.0%; negligible | +17.05; 34.1%; substantial | +1.80; 40.0%; substantial | -0.40; none above 0; considerable |
| AdaBoost | -2.70; 289.3%; considerable | +0.66; 1.3%; negligible | +5.36; 10.7%; moderate | +1.91; 36.4%; substantial | -2.23; none above 0; considerable |

### Do the top features help? A remove-and-retrain test

This is a RemOve And Retrain (ROAR) style test, after [Hooker et al. (2019)](https://arxiv.org/abs/1806.10758). We
removed the top 1, 2 and 3 of the 6 features, trained again, and compared the fall in balanced accuracy with
removing every possible choice of the same number. Below 0 means the predictions got better.

| Design | Model | Top features removed | Random features removed | Years top hurt more | Useful? |
|---|---|---|---|---|---|
| Main | Logistic Regression | -0.83 | -0.47 | 2 of 6 | No |
| Main | Random Forest | +0.99 | +1.39 | 3 of 6 | No |
| Main | AdaBoost | -4.28 | -2.05 | 2 of 6 | No |
| Without BNM indicators | Logistic Regression | +0.65 | +0.07 | 4 of 6 | No |
| Without BNM indicators | Random Forest | -1.55 | -0.46 | 2 of 6 | No |
| Without BNM indicators | AdaBoost | -0.52 | +0.04 | 3 of 6 | No |

No model passed our rule. In the main design, the features each model relied on most were no more useful than
features picked at random. The test shows whether features are useful, not whether SHAP describes the model correctly.

## 7. Robustness to data errors

This section adds the robustness stage of the validation framework of Shayea, Zabil et al. (2025) [14] to this case
study. The question is **how much do the models, their verdicts and their SHAP explanations change when the reference
rate contains errors, and do the validation checks protect against this?**

**In short, random data errors changed the explanations more than the accuracy, while the white-box stress test did the
opposite.** It reduced accuracy but barely changed the top features.

### 7.1 How it was done

Every rule is in section 11 of `src/settings.py`. It was committed as `06c6cdb`, with the message Fix robustness experiment settings
before running (18 December 2026), and the code as `ba99c85`. Both were pushed to the public `robustness` branch before
anything was run.

- **Errors are made in memory, on a copy of the reference rate,** before the features and answers are built from it. So
  an error spreads the way it would in practice. `data/raw` is never written to, and the code checks this
  ([robustness_raw_check.csv](output/tables/robustness_raw_check.csv)).
- **Marking.** Models learn from, and are tested on, the data with the errors. But every prediction is marked against
  the clean answer for that date. A date without a clean answer is not marked.
- **Step 1, real errors:** BNM's two impossible reference rates (2017-10-15 and 2024-02-02) are put back, with the
  checks off.
- **Step 2, simulated errors, checks off, 20 repeats each with fixed seeds:** (a) 1, 5 or 20 random trading days moved
  5% up or down; (b) noise on every day with a standard deviation of 0.1% or 0.5%; (c) 1, 5 or 20 fake weekend rows,
  each valued at the average of the Friday before and the Monday after.
- **Step 3, checks on:** steps 2a and 2c again, with flagged days dropped. A day is flagged if it falls on a weekend or
  lies outside BNM's traded range for that day.
- **Step 4, a white-box stress test:** an exhaustive sign-perturbation search within an FGSM-style budget. FGSM is the
  Fast Gradient Sign Method of Goodfellow, Shlens and Szegedy (2015) [15], which nudges each input by a fixed small amount.
  We borrow its budget, so each numeric feature of each test day may move by at most 0.5% or 1% of its standard deviation
  (measured on the training days). FGSM needs a gradient, which tree models do not have. So every combination of down,
  up and no change is tried for every feature, and the one that gives the true answer the lowest probability is
  kept. For Logistic Regression this gives the same move as FGSM, and a test checks it. The attacker knows the model and
  the true answers. This is a stress test, not a realistic market scenario.
- **Step 5, a separate robustness ranking** of the three ML models (section 7.7). The committed ranking of section 6
  did not change, and a test checks that its files are byte-for-byte the same.

SHAP was run on every test day, as in the main results. SHAP splits each prediction (the probability of up) into
parts. Those parts must add up to the prediction. Rounding inside the SHAP library can leave a tiny gap, so we allowed
at most 0.01 percentage points. The largest gap in the whole experiment was 0.0030 percentage points.

### 7.2 Step 1: the two real errors

**No measurable change in accuracy or any verdict; the top features shifted slightly.**

| Method | Balanced accuracy, clean | With the real errors | Change | Edge over chance | Beats momentum? | Top-3 SHAP features the same (of 3) |
|---|---|---|---|---|---|---|
| Momentum | 53.11 | 53.11 | +0.00 | +3.11 → +3.11 | - → - | - |
| Random Forest | 51.43 | 52.11 | +0.68 | +1.43 → +2.11 | No → No | 2.50 |
| Most common class | 50.00 | 50.00 | +0.00 | +0.00 → +0.00 | - → - | - |
| Random guess | 49.60 | 49.60 | +0.00 | -0.40 → -0.40 | - → - | - |
| Logistic Regression | 49.11 | 50.78 | +1.67 | -0.89 → +0.78 | No → No | 2.67 |
| AdaBoost | 47.30 | 48.32 | +1.02 | -2.70 → -1.68 | No → No | 2.47 |
| Mean reversion | 46.89 | 46.89 | +0.00 | -3.11 → -3.11 | - → - | - |

The changes are within the range of the simulated runs. For Logistic Regression it is near the top of that range.

| Model | Change from the real errors | Range over every simulated repeat | Small-error repeats with a change at least as large | Top-3 overlap, real | Small-error repeats with overlap at least as low |
|---|---|---|---|---|---|
| Random Forest | +0.68 | -5.56 to +1.30 | 28.8% | 2.50 | 30.0% |
| Logistic Regression | +1.67 | -2.12 to +2.47 | 2.5% | 2.67 | 21.2% |
| AdaBoost | +1.02 | -1.76 to +4.71 | 31.2% | 2.47 | 23.8% |

Small-error repeats are the 80 repeats with 1 or 5 shifted days or fake weekend rows. This comparison was added after
the results, as context.

**Which rows each bad day contaminated:**

| Bad day | Value | Feature rows changed | From - to | In test years | Answers whose 5 days later moved | Answers flipped | Flipped |
|---|---|---|---|---|---|---|---|
| 2017-10-15 | 4.1833 | 69 | 2017-10-16 to 2018-01-25 | 0 | 5 | 0 | - |
| 2024-02-02 | 4.4607 | 225 | 2024-02-05 to 2024-12-31 | 225 | 5 | 1 | 2024-01-24 |

| Bad day | Rows changed, per feature |
|---|---|
| 2017-10-15 | `usd_return_1=1`, `usd_return_5=5`, `usd_return_20=20`, `usd_volatility=20`, `overnight_change=3`, `islamic_change=2`, `turnover_ratio=19`, `swaps_ratio=19`, `gold_return_1=1`, `gold_return_5=5`, `opr_days_since_change=69` |
| 2024-02-02 | `usd_return_1=1`, `usd_return_5=5`, `usd_return_20=20`, `usd_volatility=20`, `overnight_level=1`, `overnight_change=5`, `islamic_level=1`, `islamic_change=5`, `overnight_minus_opr=1`, `turnover_ratio=20`, `swaps_ratio=20`, `gold_return_1=2`, `gold_return_5=6`, `opr_days_since_change=225` |

Most features change for at most 20 rows, the longest window. The long tail comes from days since the last OPR change.
An extra row adds 1 to that count until the next OPR decision, which was in January 2018 for the first day and after the
end of the data for the second.

### 7.3 Step 2: simulated errors (checks off)

This is the change in balanced accuracy, in percentage points, as the average ± standard deviation over 20 repeats.

| Error | Size | Random Forest | Logistic Regression | AdaBoost | Momentum |
|---|---|---|---|---|---|
| Shifted days | 1 | -0.21 ± 0.34 | -0.43 ± 0.38 | +0.26 ± 0.45 | -0.01 ± 0.04 |
| Shifted days | 5 | -0.39 ± 0.69 | -0.09 ± 0.83 | +1.07 ± 1.19 | +0.01 ± 0.13 |
| Shifted days | 20 | -1.40 ± 0.93 | +0.30 ± 0.82 | +1.49 ± 0.67 | +0.02 ± 0.22 |
| Fake weekend rows | 1 | -0.02 ± 0.42 | +0.11 ± 0.62 | +0.35 ± 0.50 | +0.02 ± 0.05 |
| Fake weekend rows | 5 | -0.03 ± 0.76 | +0.23 ± 0.61 | +0.86 ± 0.65 | +0.01 ± 0.10 |
| Fake weekend rows | 20 | -0.21 ± 0.54 | +0.30 ± 0.95 | +1.10 ± 0.75 | -0.00 ± 0.18 |
| Noise | 0.1% | -1.14 ± 1.01 | +0.21 ± 0.93 | +2.40 ± 1.12 | -0.06 ± 0.82 |
| Noise | 0.5% | -3.14 ± 0.96 | +0.14 ± 0.67 | +1.46 ± 0.94 | -1.96 ± 1.18 |

This is the number of top-3 SHAP features still the same as in the clean model (of 3), as the average ± standard deviation.

| Error | Size | Random Forest | Logistic Regression | AdaBoost |
|---|---|---|---|---|
| Shifted days | 1 | 2.83 ± 0.11 | 2.92 ± 0.10 | 2.88 ± 0.14 |
| Shifted days | 5 | 2.57 ± 0.11 | 2.84 ± 0.11 | 2.61 ± 0.21 |
| Shifted days | 20 | 2.40 ± 0.16 | 2.69 ± 0.14 | 2.55 ± 0.14 |
| Fake weekend rows | 1 | 2.66 ± 0.17 | 2.73 ± 0.17 | 2.71 ± 0.21 |
| Fake weekend rows | 5 | 2.48 ± 0.11 | 2.69 ± 0.15 | 2.48 ± 0.13 |
| Fake weekend rows | 20 | 2.37 ± 0.13 | 2.62 ± 0.16 | 2.37 ± 0.15 |
| Noise | 0.1% | 2.29 ± 0.21 | 2.61 ± 0.19 | 2.33 ± 0.26 |
| Noise | 0.5% | 0.95 ± 0.18 | 1.30 ± 0.23 | 1.22 ± 0.17 |

- **Random errors pull models toward 50%, a coin flip.** Models above chance tend to fall (Random Forest; momentum under
  0.5% noise) and models below chance tend to rise (AdaBoost in every setting; Logistic Regression moved by less than half
  a point either way on average). This is not a gain in skill, because errors make the answers more random, and a random answer
  scores 50%.
- **No verdict changed** in any repeat (0% of repeats). No model beat momentum, with or without errors.
- Mean reversion moves exactly opposite to momentum. Most common class and random guess do not change.

**The noise in context** (added after the results, as context; it changes no result). A typical day's move of the
reference rate, 2016 to 2024, is 0.223% on average and 0.155% in the middle (median).

| Noise (standard deviation) | As a multiple of the average daily move | As a multiple of the median daily move | Days the checks would flag |
|---|---|---|---|
| 0.1% | 0.45 | 0.65 | 25.3% (23.8 to 26.4) |
| 0.5% | 2.24 | 3.23 | 73.7% (71.9 to 74.9) |

So 0.1% noise is smaller than a typical day's move, but 0.5% noise is two to three times larger. At 0.5%, the noise
swamps the short-term returns that the models use, which may be why only about one of the top three SHAP features stayed
the same. This is a possible explanation, not a tested one.

### 7.4 Step 3: do the validation checks protect?

| Error | Size | Days corrupted | Caught (average) | Missed (average) | Missed with no traded range |
|---|---|---|---|---|---|
| Shifted days | 1 | 1 | 1.00 | 0.00 | 0.00 |
| Shifted days | 5 | 5 | 4.95 | 0.05 | 0.05 |
| Shifted days | 20 | 20 | 19.50 | 0.50 | 0.50 |
| Fake weekend rows | 1 | 1 | 1.00 | 0.00 | 0.00 |
| Fake weekend rows | 5 | 5 | 5.00 | 0.00 | 0.00 |
| Fake weekend rows | 20 | 20 | 20.00 | 0.00 | 0.00 |

Every missed day was a day for which BNM publishes no traded range, so it could not be checked.

**How much change the checks prevented.** Average size of the change, checks off → on (share prevented).

| Error | Size | Method | Change in balanced accuracy | Top-3 features lost (of 3) |
|---|---|---|---|---|
| Shifted days | 1 | AdaBoost | 0.36 → 0.44 (-24%) | 0.12 → 0.16 (-35%) |
| Shifted days | 1 | Logistic Regression | 0.50 → 0.37 (24%) | 0.08 → 0.13 (-52%) |
| Shifted days | 1 | Momentum | 0.02 → 0.03 (-47%) | nan → nan (-) |
| Shifted days | 1 | Random Forest | 0.29 → 0.42 (-46%) | 0.17 → 0.27 (-54%) |
| Shifted days | 5 | AdaBoost | 1.35 → 0.66 (51%) | 0.39 → 0.42 (-7%) |
| Shifted days | 5 | Logistic Regression | 0.72 → 0.61 (15%) | 0.16 → 0.27 (-67%) |
| Shifted days | 5 | Momentum | 0.10 → 0.05 (50%) | nan → nan (-) |
| Shifted days | 5 | Random Forest | 0.67 → 0.42 (37%) | 0.43 → 0.48 (-10%) |
| Shifted days | 20 | AdaBoost | 1.52 → 1.20 (21%) | 0.45 → 0.49 (-10%) |
| Shifted days | 20 | Logistic Regression | 0.67 → 0.60 (10%) | 0.31 → 0.36 (-15%) |
| Shifted days | 20 | Momentum | 0.15 → 0.18 (-17%) | nan → nan (-) |
| Shifted days | 20 | Random Forest | 1.41 → 0.48 (66%) | 0.60 → 0.56 (7%) |
| Fake weekend rows | 1 | AdaBoost | 0.41 → 0.00 (100%) | 0.28 → 0.00 (100%) |
| Fake weekend rows | 1 | Logistic Regression | 0.34 → 0.00 (100%) | 0.27 → 0.00 (100%) |
| Fake weekend rows | 1 | Momentum | 0.02 → 0.00 (100%) | nan → nan (-) |
| Fake weekend rows | 1 | Random Forest | 0.33 → 0.00 (100%) | 0.34 → 0.00 (100%) |
| Fake weekend rows | 5 | AdaBoost | 0.95 → 0.00 (100%) | 0.53 → 0.00 (100%) |
| Fake weekend rows | 5 | Logistic Regression | 0.45 → 0.00 (100%) | 0.31 → 0.00 (100%) |
| Fake weekend rows | 5 | Momentum | 0.07 → 0.00 (100%) | nan → nan (-) |
| Fake weekend rows | 5 | Random Forest | 0.63 → 0.00 (100%) | 0.52 → 0.00 (100%) |
| Fake weekend rows | 20 | AdaBoost | 1.10 → 0.00 (100%) | 0.63 → 0.00 (100%) |
| Fake weekend rows | 20 | Logistic Regression | 0.74 → 0.00 (100%) | 0.38 → 0.00 (100%) |
| Fake weekend rows | 20 | Momentum | 0.14 → 0.00 (100%) | nan → nan (-) |
| Fake weekend rows | 20 | Random Forest | 0.46 → 0.00 (100%) | 0.63 → 0.00 (100%) |

- **Fake weekend rows are fully prevented.** Dropping them gives back exactly the clean data.
- **For shifted days, the checks help when there are many, and can make one bad day slightly worse.** Dropping a day is
  itself a disturbance (see the limitations below).
- With the checks on, random guess moves a little (by 0.00 to 0.46 points),
  because dropped test days change which days are marked.
- **Small noise is not caught, and the checks were not designed to catch it.** They flag about 25% of days at 0.1% noise
  and 73% at 0.5%, because BNM's traded range is narrow. These flags would remove whole stretches of genuine data, so
  step 2b was not repeated with the checks on.

### 7.5 Step 4: the white-box stress test

| Model | Budget (share of a standard deviation) | Balanced accuracy, clean → attacked | Change | Answers flipped | Top-3 features the same (of 3) |
|---|---|---|---|---|---|
| Logistic Regression | 0.5% | 49.11 → 47.93 | -1.18 | 1.1% | 3.00 |
| Logistic Regression | 1% | 49.11 → 47.35 | -1.76 | 1.8% | 3.00 |
| Random Forest | 0.5% | 51.43 → 50.94 | -0.49 | 0.5% | 3.00 |
| Random Forest | 1% | 51.43 → 48.09 | -3.33 | 3.3% | 2.90 |
| AdaBoost | 0.5% | 47.30 → 47.30 | +0.00 | 0.0% | 3.00 |
| AdaBoost | 1% | 47.30 → 44.98 | -2.32 | 2.3% | 3.00 |

The stress test lowered balanced accuracy by up to 3.33 points, but the top three SHAP features stayed
almost the same. Random data errors did the opposite.

### 7.6 Why accuracy and explanations can disagree

Accuracy only counts whether each answer is right. SHAP describes how the model reached it. Random errors change the
training data, so the models learn slightly different rules and lean on different features, even when about as many
answers are right. The stress test leaves the trained model alone and nudges only the test inputs, so the model's rules,
and therefore its top features, stay the same while some answers flip. [This is an interpretation, not a tested claim.]

### 7.7 Step 5: the robustness ranking

The same method (2TLFFDOSM), opinions, bands, weight patterns, double-one check and tie rule as the committed ranking.
The opinions are rule-based opinions defined by the author, not expert opinions.

| Rank | Model | Score | Warning | First in | Rank range |
|---|---|---|---|---|---|
| 1 | Random Forest | 1.404 | - | 21 of 24 | 1 to 2 |
| 2 | Logistic Regression | 1.323 | no skill shown | 3 of 24 | 1 to 2 |
| 3 | AdaBoost | 1.284 | no skill shown | 0 of 24 | 3 to 3 |

| Criterion (main bands) | Random Forest | Logistic Regression | AdaBoost |
|---|---|---|---|
| Edge over chance (points) | +1.43 (negligible deviation) | -0.89 (considerable shift) | -2.70 (considerable shift) |
| Accuracy robustness (points) | 1.52 (negligible deviation) | 0.87 (negligible deviation) | 1.35 (negligible deviation) |
| Explanation robustness (top-3 overlap, of 3) | 2.42 (moderate discrepancy) | 2.62 (moderate discrepancy) | 2.51 (moderate discrepancy) |
| Seed stability (points) | 0.51 (negligible deviation) | 0.10 (negligible deviation) | 0.66 (negligible deviation) |
| Year stability (points) | 17.05 (substantial variation) | 4.36 (minimal difference) | 5.36 (moderate discrepancy) |

Accuracy robustness is the average size of the change in balanced accuracy over the settings of steps 2a, 2b and 4,
divided by 50. Explanation robustness is (3 minus the average top-3 overlap) divided by 3. Every model got negligible
deviation on accuracy robustness, so the ranking is decided by the edge over chance and year stability. Every table is
in `output/tables/robustness_ranking*.csv`.

### 7.8 Changes and fixes

**Before any result existed** (all committed and pushed before the full run).

1. `8ab0692` fixed a coding error in how the two excluded dates were read, caught by the new tests.
2. With `b7546ed`, SHAP values are rounded as in the published tables, so that a tie for third place is broken the same way.
   Found by the smoke run.
3. With `61e73a4`, the run is started through the module's own name, because the helper processes could not find its
   functions. The first start crashed in seconds and produced nothing.
4. With `58459dd`, SHAP's rounding gap is allowed up to 0.01 percentage points and recorded, and each finished run is saved as
   a checkpoint. The second start stopped after 75 minutes on a gap of 0.003 percentage points and produced nothing.
5. An earlier plan (17 December 2026) also rejected a whole dataset if more than 5% of its days were flagged. That rule was
   removed because the final brief of 18 December replaced it. This was decided before any robustness result existed.

**After the results:**

1. `0c57028` fixed the contamination table, which first compared features exactly, and counted differences of about 0.000000000000001
   from rounding as changes (1,755 rows for 2017-10-15 instead of 69). Only differences above 0.000000001 now count
   (`CHANGE_TOLERANCE` in `settings.py`). No other result was affected.
2. Two context tables were added, showing the noise compared with a typical day's move
   ([robustness_noise_context.csv](output/tables/robustness_noise_context.csv)), and the real errors compared with the
   simulated ones ([robustness_real_in_context.csv](output/tables/robustness_real_in_context.csv)). The chart
   `output/charts/robustness.png` was also added. None of these changes any result.

![Change in balanced accuracy and SHAP overlap against the size of the error](output/charts/robustness.png)

### 7.9 Limitations of the robustness study

1. **Random corruptions are not real-world errors or real attacks.** Real errors may cluster in time or follow a pattern.
2. **With accuracy near a coin flip, small accuracy changes may be noise.** Most changes are within one or two standard
   deviations of zero.
3. **Rule-based opinions.** The robustness ranking uses rule-based opinions defined by the author, not expert opinions.
4. **The accuracy-robustness criterion penalises skill.** A model with more skill has more to lose, so random errors move
   it more. This did not affect this ranking, because every model scored negligible, but it could elsewhere.
5. **Rows, not dates.** Rolling windows, the 5-day answers and days since the last OPR change count rows, not dates. So
   dropping or adding a row disturbs everything after it. This is why the checks made a single shifted day slightly worse.
   A better design would mark bad days as missing and use date-based windows. This is future work.
6. **The stress test only checks the corners.** For tree models, checking only down, up and no change for each
   feature is not guaranteed to find the worst case inside the budget.
7. **The stress test moves features independently.** Some combinations could never come from any real exchange rate,
   because several features are built from the same series.
8. **The checks cannot test 53 days**, for which BNM publishes no traded range.
9. **Not fully blind.** The rules were written after the clean results were known, though before any robustness result.

## 8. Limitations

1. **A shorter history than planned.** The 2019 test learned from 587 days.
2. **Only Malaysian data.** US interest rates, oil prices, world news and trading by foreign investors
   are missing, and may matter more.
3. **Only six test years.** Other years could give other answers.
4. **Overlapping answers.** Two neighbouring days share four of their five days ahead, so there
   is less independent evidence than 1,466 test days suggests. The bootstrap re-draws days in runs
   of 20 to allow for this, but it is an approximation.
5. **Late publication.** BNM marks the turnover and swap pages Update delayed at times. A
   one-day wait may not always be enough, which would flatter the models.
6. **Today's figures.** Data may have been corrected since it was first published.
7. **A suspicious value was kept.** FX turnover on 20 July 2023 is USD 57.7 billion, about three
   times normal. It is unusual but not impossible, so it was not removed.
8. **The waiting times rest on December 2026.** BNM's pages show when data is published now, not
   when it was published in 2016 to 2024.
9. **53 reference rates could not be checked** against a traded range, because BNM has none for those days.
10. **Direction only.** A tiny rise and a big rise count the same. Trading costs are ignored.
   This is not financial advice.
11. **Settings were not tuned.** Others might do better, but tuning on little data is risky.
12. **Many comparisons.** With 18 indicator tests, some can pass by luck.
13. **Best was judged afterwards.** The best baseline and best model were picked on the test
    years, so both scores are slightly flattering.
14. **The fakes are simple.** They copy the size of the real movements, but not every pattern in
    them, such as busy weeks.
15. **SHAP shares credit between similar inputs.** The conventional and Islamic rates move almost
    together, so their separate shares should not be over-read.
16. **The ranking orders small differences.** The edges over chance are 1 to 3 points, and the
    bootstrap test found no method reliably better than the others. The fuzzy ranking therefore
    orders methods whose differences are not statistically reliable, and should be read alongside
    that result. (Only momentum and Random Forest have an edge above zero. The bootstrap compared
    each ML model with each simple method.)

## 9. Files

| Step | File | What it does |
|---|---|---|
| - | `src/settings.py` | Every choice, in one place |
| 1 | `src/download.py` | Saves BNM's raw answers, unedited |
| 2 | `src/load_clean.py` | Checks the data and lines it up by trading day |
| 3 | `src/features.py` | Builds the features, the target and the gap |
| 4 | `src/models.py` | Baselines, feature selection and ML models |
| - | `tests/test_leakage.py` | Checks that no prediction sees the future |
| - | `tests/compare_official.py` | Compares our raw files with BNM's official ones (needs internet) |
| 5 | `src/walk_forward.py` | Trains and tests every method, real and fake |
| 6 | `src/explain.py` | Calculates SHAP |
| 7 | `src/report.py` | Makes the tables and charts |
| 8 | `src/removal.py` | Takes the top features away and trains again |
| 9 | `src/ranking.py` | Ranks every method on several criteria |
| 10 | `src/build_page.py` | Makes the web page, from the files in `src/page` |
| 11 | `src/robustness.py` | The robustness experiment (run on its own: about 4.5 hours) |
| - | `tests/test_robustness.py` | Checks the robustness experiment |
| - | `../framework/fuzzy_ranking.py` | The ranking method, shared by every project |

The page font is Public Sans, under the SIL Open Font License. The charts use the Plotly library. The page opens
with a rounded title panel whose topographic texture is drawn in code by
[Taste Skill](https://github.com/leonxlnx/taste-skill) (MIT License; the code and its licence are in
`../framework/page`). The look changed on 18 December 2026; no number or finding did.

## 10. References

Data, all from Bank Negara Malaysia (2026), opened on 17 December 2026.

1. *Daily USDMYR Reference Rate (1530)*. <https://data.bnm.gov.my/data-catalogue/usd_reference_rate_daily>
2. *Daily Interbank Money Market Rates*. <https://data.bnm.gov.my/data-catalogue/interbank_rates_daily>
3. *Daily Foreign Exchange Market Turnover*. <https://data.bnm.gov.my/data-catalogue/fx_turnover_daily>
4. *Daily Interbank Swap Volume*. <https://data.bnm.gov.my/data-catalogue/interbank_swap_daily>
5. *Daily Kijang Emas Prices*. <https://data.bnm.gov.my/data-catalogue/kijang_emas_daily>
6. *Overnight Policy Rate (OPR) Decisions*. <https://data.bnm.gov.my/data-catalogue/opr_decisions>
7. *Daily USDMYR Interbank Intraday Rate*. <https://data.bnm.gov.my/data-catalogue/usd_interbank_intraday_daily>

Further reading.

8. Bank Negara Malaysia (2022). *Press Release on Ringgit*, 23 September 2022.
   <https://www.bnm.gov.my/-/bnm-ringgit-en>
9. E. F. Fama (1970). *Efficient Capital Markets: A Review of Theory and Empirical Work*. The
   Journal of Finance, 25(2), 383. <https://doi.org/10.2307/2325486>
10. R. A. Meese and K. Rogoff (1983). *Empirical exchange rate models of the seventies*. Journal
    of International Economics, 14(1-2), 3-24. <https://doi.org/10.1016/0022-1996(83)90017-X>
11. B. Rossi (2013). *Exchange Rate Predictability*. Journal of Economic Literature, 51(4),
    1063-1119. Only the abstract was read. <https://doi.org/10.1257/jel.51.4.1063>
12. I. Guyon, J. Weston, S. Barnhill and V. Vapnik (2002). *Gene Selection for Cancer
    Classification using Support Vector Machines*. Machine Learning, 46, 389-422. The source of
    recursive feature elimination. <https://doi.org/10.1023/A:1012487302797>
13. S. M. Lundberg and S.-I. Lee (2017). *A Unified Approach to Interpreting Model Predictions*.
    The source of SHAP. <https://arxiv.org/abs/1705.07874>
14. G. G. Shayea, M. H. M. Zabil et al. (2025). *Validation Framework for Robust and Explainable
    Machine Learning Models in Autism Spectrum Disorder Triage*. Mesopotamian Journal of Big Data,
    2025, 448-475. The five-stage framework followed in section 7. <https://doi.org/10.58496/MJBD/2025/027>
15. I. J. Goodfellow, J. Shlens and C. Szegedy (2015). *Explaining and Harnessing Adversarial
    Examples*. The source of FGSM, whose budget step 4 borrows. <https://arxiv.org/abs/1412.6572>

References 9, 10, 12 and 13 are cited for well-known ideas. Their details were checked in the
Crossref and arXiv catalogues, but the full papers were not read for this project.
