# Details: every table, decision and limitation

By Hasif Hammani Mohd Alizam. For the short version, read the [README](README.md). For a
beginner's walk-through, read [EXPLAINED.md](EXPLAINED.md).

**Words used here.** ML is machine learning. MAPE is the mean absolute percentage error, the
average miss in %. MAE is the mean absolute error, the average miss in MKWh (millions of
kilowatt-hours). DOSM is the Department of Statistics Malaysia. SHAP is SHapley Additive
exPlanations. A seed is a fixed starting point for the random parts of a model.

**Contents.** [1 Main results](#1-main-results) ·
[2 Fuzzy ranking](#2-fuzzy-multi-criteria-ranking) ·
[3 Significance](#3-is-it-more-than-luck-the-diebold-mariano-test) ·
[4 Horizons](#4-forecasting-1-3-and-12-months-ahead) ·
[5 New drivers](#5-the-new-drivers) ·
[6 Economic indicators](#6-the-economic-indicators) ·
[7 Explanations](#7-what-the-models-relied-on) ·
[8 Robustness](#8-two-robustness-checks) · [9 Data](#9-data-and-how-it-was-prepared) ·
[10 Decisions and later changes](#10-decisions-and-later-changes) ·
[11 Limitations](#11-limitations) · [12 References](#12-references) ·
[Appendix](#appendix-the-designs-from-before-the-upgrade)

## 1. Main results

The main design, one month ahead. It offers the ML models past consumption, the calendar month,
five economic indicators and three new drivers (temperature, working days and Ramadan).

| Sector | Method | MAE (MKWh) | MAPE | 2022 | 2023 | 2024 | Year range | Seed spread | Saving against seasonal naive (95% range, MKWh) | Meaningfully better? |
|---|---|---|---|---|---|---|---|---|---|---|
| Total | Seasonal naive | 775 | 5.54 | 5.1 | 6.5 | 5.0 | 1.44 | 0.00 | (reference) | - |
| Total | Trend + month | 871 | 6.20 | 5.2 | 7.2 | 6.1 | 2.01 | 0.00 | -12.4% (-228 to 46) | No |
| Total | Naive + latest growth | 326 | 2.38 | 3.1 | 2.3 | 1.7 | 1.39 | 0.00 | +57.9% (185 to 746) | Yes |
| Total | Linear Regression | 862 | 6.18 | 5.3 | 10.6 | 2.7 | 7.96 | 0.87 | -11.2% (-428 to 240) | No |
| Total | Random Forest | 748 | 5.36 | 5.8 | 6.7 | 3.7 | 3.00 | 0.16 | +3.5% (-139 to 232) | No |
| Total | AdaBoost | 913 | 6.62 | 9.3 | 7.0 | 3.5 | 5.81 | 0.48 | -17.9% (-392 to 144) | No |
| Commercial | Seasonal naive | 623 | 5.96 | 6.7 | 6.7 | 4.5 | 2.26 | 0.00 | (reference) | - |
| Commercial | Trend + month | 916 | 8.74 | 9.0 | 9.9 | 7.3 | 2.69 | 0.00 | -46.9% (-415 to -163) | No |
| Commercial | Naive + latest growth | 313 | 3.05 | 4.4 | 3.0 | 1.8 | 2.67 | 0.00 | +49.8% (120 to 514) | Yes |
| Commercial | Linear Regression | 715 | 6.82 | 6.9 | 10.6 | 3.0 | 7.60 | 1.28 | -14.7% (-349 to 153) | No |
| Commercial | Random Forest | 558 | 5.34 | 6.3 | 6.8 | 2.9 | 3.81 | 0.15 | +10.5% (-78 to 221) | No |
| Commercial | AdaBoost | 669 | 6.42 | 8.2 | 7.9 | 3.2 | 4.99 | 0.30 | -7.4% (-192 to 102) | No |
| Domestic | Seasonal naive | 193 | 5.48 | 2.8 | 6.4 | 7.2 | 4.46 | 0.00 | (reference) | - |
| Domestic | Trend + month | 132 | 3.97 | 6.4 | 2.3 | 3.2 | 4.16 | 0.00 | +31.5% (-61 to 180) | No |
| Domestic | Naive + latest growth | 108 | 3.14 | 3.2 | 2.6 | 3.6 | 1.04 | 0.00 | +44.1% (4 to 178) | No |
| Domestic | Linear Regression | 151 | 4.40 | 3.6 | 5.0 | 4.6 | 1.46 | 0.15 | +21.6% (-31 to 113) | No |
| Domestic | Random Forest | 161 | 4.59 | 2.9 | 5.0 | 5.9 | 2.98 | 0.08 | +16.6% (-22 to 99) | No |
| Domestic | AdaBoost | 208 | 5.90 | 3.1 | 6.1 | 8.5 | 5.40 | 0.13 | -7.9% (-83 to 58) | No |

- **Year range** is the worst test year minus the best. **Seed spread** is the standard deviation
  of MAPE across five seeds. Simple methods have no randomness, so theirs is 0.
- **Meaningfully better** means a lower MAE in all three test years, and a 95% block-bootstrap
  range for the saving that stays above zero. The rule was fixed before any result was seen.
- **No ML model passed.** Naive + latest growth passed for total and commercial.

## 2. Fuzzy multi-criteria ranking

The method is 2TLFFDOSM, the 2-Tuple Linguistic Fermatean Fuzzy Decision by Opinion Score
Method, from Shayea et al. (2024) [1]. It is the full method from that paper, not a simpler
substitute. The code is in [framework/fuzzy_ranking.py](../framework/fuzzy_ranking.py), and its
tests reproduce all 24 expert scores and all 8 group scores printed in the paper.

**The opinions are rule-based opinions defined by the author. They are not expert opinions.**
The code can read real expert opinions later, from one CSV (comma-separated values) file per
expert.

### What the ranking adds, and what it does not

**The ranking confirms the accuracy result. It does not overturn it.** The most accurate method
is also ranked first. Its added value is elsewhere, because it compares the three ML models with each
other, and it brings stability and explanations into one picture.

### All six methods, three criteria

Each cell shows the rank, the score in brackets, and the range of ranks over all 18 settings (6
weight settings x 3 band widths). An equals sign (=) marks a tie. Scores run from 0 to 2, and higher is better.

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Seasonal naive | =2 (1.168), always 2 | 2 (1.168), 2 to 3 | =4 (1.137), 2 to 5 |
| Trend + month | =2 (1.168), always 2 | =3 (1.137), 2 to 4 | =2 (1.168), 2 to 3 |
| Naive + latest growth | 1 (1.427), always 1 | 1 (1.416), always 1 | 1 (1.449), always 1 |
| Linear Regression | 6 (0.699), always 6 | 6 (0.553), always 6 | =2 (1.168), 2 to 6 |
| Random Forest | 4 (1.137), always 4 | =3 (1.137), 2 to 4 | =4 (1.137), 2 to 4 |
| AdaBoost | 5 (0.882), always 5 | 5 (0.882), always 5 | =4 (1.137), 2 to 6 |

Naive + latest growth is first in every sector and in all 18 settings.

### The three ML models, five criteria

Over 24 settings (8 weight settings x 3 band widths).

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Linear Regression | 2 (0.787), 2 to 3 | 3 (0.575), always 3 | 2 (1.226), 1 to 3 |
| Random Forest | 1 (1.210), always 1 | 1 (1.210), always 1 | 1 (1.488), 1 to 2 |
| AdaBoost | 3 (0.785), 2 to 3 | 2 (0.785), always 2 | 3 (1.047), 2 to 3 |

Random Forest is first in 71 of the 72 settings.

### The rules

| Opinion | Main bands | Half as wide | Twice as wide | Good, out of 6 | Bad, out of 6 |
|---|---|---|---|---|---|
| Negligible deviation | up to 5% | up to 2.5% | up to 10% | 5 | 1 |
| Minimal difference | up to 10% | up to 5% | up to 20% | 4 | 2 |
| Moderate discrepancy | up to 20% | up to 10% | up to 40% | 3 | 3 |
| Substantial variation | up to 40% | up to 20% | up to 80% | 2 | 4 |
| Considerable shift | over 40% | over 20% | over 80% | 1 | 5 |

| Criterion | Distance from the ideal |
|---|---|
| Accuracy | (MAPE - lowest MAPE) / lowest MAPE |
| Seed stability | seed spread / the seasonal naive's MAPE for the same sector |
| Year stability | year range / the seasonal naive's MAPE for the same sector |
| Explanation stability | (3 - top-3 SHAP features shared by two test years) / 3 |
| Usefulness of the top features | (highest - value) / highest. If none is above 0, all get considerable shift |

| Weight setting | Six methods | Three ML models |
|---|---|---|
| Equal (main) | 33.3% each | 20% each |
| Accuracy-heavy | accuracy 50%, others 25% | accuracy 50%, others 12.5% |
| Stability-heavy | seeds 30%, years 30%, accuracy 40% | seeds 30%, years 30%, others 13.3% |
| Double one | each criterion in turn counts twice | each criterion in turn counts twice |

The last setting follows Shayea et al. (2025) [2].

### Every value, distance and opinion

Each cell shows the value, its distance from the ideal, and the opinion (main bands).

| Sector | Method | Accuracy (MAPE) | Seed stability | Year stability |
|---|---|---|---|---|
| Total | Seasonal naive | 5.54; 132.9%; considerable | 0.00; 0.0%; negligible | 1.44; 26.0%; substantial |
| Total | Trend + month | 6.20; 160.6%; considerable | 0.00; 0.0%; negligible | 2.01; 36.3%; substantial |
| Total | Naive + latest growth | 2.38; 0.0%; negligible | 0.00; 0.0%; negligible | 1.39; 25.1%; substantial |
| Total | Linear Regression | 6.18; 159.6%; considerable | 0.87; 15.7%; moderate | 7.96; 143.6%; considerable |
| Total | Random Forest | 5.36; 125.4%; considerable | 0.16; 2.9%; negligible | 3.00; 54.2%; considerable |
| Total | AdaBoost | 6.62; 178.1%; considerable | 0.48; 8.6%; minimal | 5.81; 104.9%; considerable |
| Commercial | Seasonal naive | 5.96; 95.8%; considerable | 0.00; 0.0%; negligible | 2.26; 38.0%; substantial |
| Commercial | Trend + month | 8.74; 186.9%; considerable | 0.00; 0.0%; negligible | 2.69; 45.1%; considerable |
| Commercial | Naive + latest growth | 3.05; 0.0%; negligible | 0.00; 0.0%; negligible | 2.67; 44.7%; considerable |
| Commercial | Linear Regression | 6.82; 123.8%; considerable | 1.28; 21.5%; substantial | 7.60; 127.4%; considerable |
| Commercial | Random Forest | 5.34; 75.2%; considerable | 0.15; 2.5%; negligible | 3.81; 63.9%; considerable |
| Commercial | AdaBoost | 6.42; 110.7%; considerable | 0.30; 5.0%; minimal | 4.99; 83.6%; considerable |
| Domestic | Seasonal naive | 5.48; 74.8%; considerable | 0.00; 0.0%; negligible | 4.46; 81.4%; considerable |
| Domestic | Trend + month | 3.97; 26.6%; substantial | 0.00; 0.0%; negligible | 4.16; 75.9%; considerable |
| Domestic | Naive + latest growth | 3.14; 0.0%; negligible | 0.00; 0.0%; negligible | 1.04; 19.0%; moderate |
| Domestic | Linear Regression | 4.40; 40.2%; considerable | 0.15; 2.8%; negligible | 1.46; 26.6%; substantial |
| Domestic | Random Forest | 4.59; 46.2%; considerable | 0.08; 1.5%; negligible | 2.98; 54.3%; considerable |
| Domestic | AdaBoost | 5.90; 88.1%; considerable | 0.13; 2.4%; negligible | 5.40; 98.4%; considerable |

| Sector | Method | Accuracy (MAPE) | Seed stability | Year stability | Explanation stability (top 3 shared) | Usefulness of top features |
|---|---|---|---|---|---|---|
| Total | Linear Regression | 6.18; 15.2%; moderate | 0.87; 15.7%; moderate | 7.96; 143.6%; considerable | 1.87; 37.8%; substantial | -0.32; none above 0; considerable |
| Total | Random Forest | 5.36; 0.0%; negligible | 0.16; 2.9%; negligible | 3.00; 54.2%; considerable | 0.87; 71.1%; considerable | -0.21; none above 0; considerable |
| Total | AdaBoost | 6.62; 23.4%; substantial | 0.48; 8.6%; minimal | 5.81; 104.9%; considerable | 1.20; 60.0%; considerable | -0.82; none above 0; considerable |
| Commercial | Linear Regression | 6.82; 27.7%; substantial | 1.28; 21.5%; substantial | 7.60; 127.4%; considerable | 1.73; 42.2%; considerable | -1.04; none above 0; considerable |
| Commercial | Random Forest | 5.34; 0.0%; negligible | 0.15; 2.5%; negligible | 3.81; 63.9%; considerable | 1.33; 55.6%; considerable | -0.20; none above 0; considerable |
| Commercial | AdaBoost | 6.42; 20.3%; substantial | 0.30; 5.0%; minimal | 4.99; 83.6%; considerable | 1.20; 60.0%; considerable | -0.79; none above 0; considerable |
| Domestic | Linear Regression | 4.40; 0.0%; negligible | 0.15; 2.8%; negligible | 1.46; 26.6%; substantial | 1.53; 48.9%; considerable | 0.01; 99.6%; considerable |
| Domestic | Random Forest | 4.59; 4.3%; negligible | 0.08; 1.5%; negligible | 2.98; 54.3%; considerable | 2.87; 4.4%; negligible | 1.50; 0.0%; negligible |
| Domestic | AdaBoost | 5.90; 34.2%; substantial | 0.13; 2.4%; negligible | 5.40; 98.4%; considerable | 2.60; 13.3%; moderate | 0.28; 81.4%; considerable |

### Check: the same ranking without the new drivers

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Seasonal naive | =2 (1.168), always 2 | 2 (1.168), 2 to 3 | =4 (1.137), 2 to 5 |
| Trend + month | =2 (1.168), always 2 | =3 (1.137), 2 to 4 | 3 (1.168), 2 to 3 |
| Naive + latest growth | 1 (1.427), always 1 | 1 (1.416), always 1 | 1 (1.449), always 1 |
| Linear Regression | 6 (0.699), always 6 | 6 (0.699), always 6 | 2 (1.195), 2 to 4 |
| Random Forest | 4 (1.137), 2 to 4 | =3 (1.137), 2 to 4 | =4 (1.137), always 4 |
| AdaBoost | 5 (0.882), always 5 | =3 (1.137), 3 to 5 | =4 (1.137), 4 to 6 |

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Linear Regression | 2 (0.787), 2 to 3 | 3 (0.604), always 3 | 2 (1.226), 1 to 2 |
| Random Forest | 1 (1.210), always 1 | 1 (1.210), always 1 | 1 (1.397), 1 to 2 |
| AdaBoost | 3 (0.785), 2 to 3 | 2 (1.021), always 2 | 3 (1.021), always 3 |

The winner is the same in every sector, in all 18 settings, and the order of the ML models is the
same. Random Forest is first in 69 of the 72 settings. Only the middle of the six-method table
moves, for commercial and domestic.

### Limits of the ranking

- **Accuracy hardly separates most methods.** Naive + latest growth is so far ahead that, for
  total and commercial, the other five all get considerable shift. For domestic, four of the
  five do. Their order is then decided by stability.
- **The middle of the domestic table is not reliable.** AdaBoost ranges from 2nd to 6th,
  depending on the settings.
- **The rules are the author's.** Another person could choose other bands.

## 3. Is it more than luck? The Diebold-Mariano test

This test [3] asks whether the misses of two methods differ by more than chance, month by month.
We use the small-sample correction of Harvey, Leybourne and Newbold [4], absolute errors, 36 test
months, and the average of five seeds. The code is in
[framework/significance.py](../framework/significance.py).

Each cell shows the difference in MAE (MKWh; below 0 is better than the comparison), the p-value,
and the stricter Holm p-value, which allows for running 30 tests at each horizon. Bold marks a
Holm value below 5%.

**One month ahead, against naive + latest growth**

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Seasonal naive | +449; <0.0001; 0.0003 **worse** | +311; 0.0001; 0.0026 **worse** | +85; 0.0021; 0.0337 **worse** |
| Trend + month | +545; <0.0001; <0.0001 **worse** | +603; <0.0001; <0.0001 **worse** | +24; 0.24; 1.00 |
| Linear Regression | +536; 0.0001; 0.0015 **worse** | +402; 0.0001; 0.0010 **worse** | +43; 0.0379; 0.49 |
| Random Forest | +422; <0.0001; 0.0001 **worse** | +245; 0.0007; 0.0114 **worse** | +53; 0.0094; 0.13 |
| AdaBoost | +587; <0.0001; <0.0001 **worse** | +357; <0.0001; 0.0001 **worse** | +101; 0.0002; 0.0037 **worse** |

**One month ahead, against seasonal naive**

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Trend + month | +96; 0.13; 1.00 | +292; <0.0001; 0.0009 **worse** | -61; 0.0630; 0.69 |
| Naive + latest growth | -449; <0.0001; 0.0003 **better** | -311; 0.0001; 0.0026 **better** | -85; 0.0021; 0.0337 **better** |
| Linear Regression | +87; 0.44; 1.00 | +92; 0.34; 1.00 | -42; 0.0413; 0.50 |
| Random Forest | -27; 0.73; 1.00 | -66; 0.38; 1.00 | -32; 0.12; 1.00 |
| AdaBoost | +138; 0.15; 1.00 | +46; 0.54; 1.00 | +15; 0.50; 1.00 |

**In plain words.** The simple formula is better than every ML model for total and commercial,
and that is very unlikely to be luck. For domestic, only AdaBoost is clearly worse. No ML model
is clearly better, or clearly worse, than repeating last year.

<details><summary>Three and twelve months ahead</summary>

Three months ahead, against naive + latest growth

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Seasonal naive | +175; 0.44; 1.00 | +56; 0.77; 1.00 | +51; 0.24; 1.00 |
| Trend + month | +338; 0.11; 1.00 | +428; 0.0406; 0.85 | -1; 0.98; 1.00 |
| Linear Regression | +621; 0.0012; 0.0353 **worse** | +585; 0.0170; 0.39 | +43; 0.48; 1.00 |
| Random Forest | +286; 0.0113; 0.29 | +159; 0.18; 1.00 | +74; 0.0114; 0.29 |
| AdaBoost | +379; 0.0020; 0.0553 | +116; 0.49; 1.00 | +99; 0.0042; 0.11 |

Three months ahead, against seasonal naive

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Trend + month | +162; 0.11; 1.00 | +371; 0.0003; 0.0106 **worse** | -52; 0.44; 1.00 |
| Naive + latest growth | -175; 0.44; 1.00 | -56; 0.77; 1.00 | -51; 0.24; 1.00 |
| Linear Regression | +446; 0.0288; 0.63 | +528; 0.0148; 0.35 | -8; 0.92; 1.00 |
| Random Forest | +111; 0.51; 1.00 | +103; 0.42; 1.00 | +23; 0.61; 1.00 |
| AdaBoost | +204; 0.34; 1.00 | +60; 0.61; 1.00 | +48; 0.31; 1.00 |

Twelve months ahead, against naive + latest growth

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Seasonal naive | -190; 0.52; 1.00 | -315; 0.32; 1.00 | -74; 0.25; 1.00 |
| Trend + month | +353; 0.47; 1.00 | +482; 0.37; 1.00 | -88; 0.0066; 0.18 |
| Linear Regression | +488; 0.20; 1.00 | +625; 0.0781; 1.00 | +102; 0.0594; 1.00 |
| Random Forest | +452; 0.43; 1.00 | +39; 0.95; 1.00 | -15; 0.89; 1.00 |
| AdaBoost | +464; 0.43; 1.00 | +66; 0.92; 1.00 | +161; 0.0829; 1.00 |

Twelve months ahead, against seasonal naive

| Method | Total | Commercial | Domestic |
|---|---|---|---|
| Trend + month | +543; 0.0073; 0.20 | +797; 0.0001; 0.0021 **worse** | -15; 0.91; 1.00 |
| Naive + latest growth | +190; 0.52; 1.00 | +315; 0.32; 1.00 | +74; 0.25; 1.00 |
| Linear Regression | +679; 0.32; 1.00 | +940; 0.17; 1.00 | +176; 0.0018; 0.0528 |
| Random Forest | +642; 0.0226; 0.59 | +354; 0.32; 1.00 | +59; 0.35; 1.00 |
| AdaBoost | +654; 0.0274; 0.69 | +381; 0.36; 1.00 | +235; 0.14; 1.00 |

With forecasts 12 months ahead, neighbouring misses overlap strongly and there are only 36
months, so this test can rarely find a difference. Finding no clear difference does not mean the methods are equal.

</details>

## 4. Forecasting 1, 3 and 12 months ahead

MAPE in %. Bold marks the best in each column for each sector.

| Sector | Method | 1 month | 3 months | 12 months |
|---|---|---|---|---|
| Total | Seasonal naive | 5.54 | 5.54 | **5.54** |
| Total | Trend + month | 6.20 | 6.69 | 9.37 |
| Total | Naive + latest growth | **2.38** | **4.41** | 7.05 |
| Total | Linear Regression | 6.18 | 8.86 | 10.69 |
| Total | Random Forest | 5.36 | 6.42 | 10.04 |
| Total | AdaBoost | 6.62 | 7.13 | 10.12 |
| Commercial | Seasonal naive | 5.96 | 5.96 | **5.96** |
| Commercial | Trend + month | 8.74 | 9.51 | 13.50 |
| Commercial | Naive + latest growth | **3.05** | **5.57** | 9.17 |
| Commercial | Linear Regression | 6.82 | 11.10 | 15.37 |
| Commercial | Random Forest | 5.34 | 7.01 | 9.15 |
| Commercial | AdaBoost | 6.42 | 6.55 | 9.39 |
| Domestic | Seasonal naive | 5.48 | 5.48 | 5.48 |
| Domestic | Trend + month | 3.97 | 4.24 | **5.36** |
| Domestic | Naive + latest growth | **3.14** | **4.04** | 7.83 |
| Domestic | Linear Regression | 4.40 | 5.59 | 10.73 |
| Domestic | Random Forest | 4.59 | 6.25 | 7.09 |
| Domestic | AdaBoost | 5.90 | 6.90 | 12.64 |

- **A simple method is best at every horizon, but not always the same one.** At 12 months, naive
  + latest growth loses its lead, because the latest growth is then a year old.
- **No ML model is significantly better than either baseline at any horizon.**
- **Rules.** A forecast for June made 3 months ahead may only use facts from March or earlier. The
  model may only be trained on months known when the first forecast of the year was made. The
  leakage test checks every horizon.

## 5. The new drivers

| Driver | What it is | Known when forecasting? |
|---|---|---|
| Temperature | Mean temperature of the previous month, weighted by population | Yes, it is last month's |
| Working days | Monday to Friday, minus public holidays known in advance | Yes, the calendar is |
| Ramadan | Share of the month's days that fall in Ramadan | Yes, within a day or so |

### With and without the three drivers together

Shuffled as good counts how many of 20 sets of shuffled driver values did at least as well. A
low number means the help is less likely to be luck. Passes uses the same rule as in section 1.

| Sector | Model | Main: MAPE without to with | 95% range of the saving (MKWh) | Shuffled as good | Passes? | Yearly change: MAPE without to with | 95% range of the saving (MKWh) | Shuffled as good | Passes? |
|---|---|---|---|---|---|---|---|---|---|
| Total | Linear Regression | 6.08 to 6.18 | -154 to 118 | 9 of 20 | No | 4.76 to 4.45 | -50 to 142 | 0 of 20 | No |
| Total | Random Forest | 5.34 to 5.36 | -20 to 10 | 18 of 20 | No | 3.17 to 3.21 | -82 to 66 | 1 of 20 | No |
| Total | AdaBoost | 6.55 to 6.62 | -127 to 83 | 19 of 20 | No | 3.98 to 2.92 | 19 to 280 | 0 of 20 | No |
| Commercial | Linear Regression | 7.89 to 6.82 | -53 to 298 | 3 of 20 | No | 5.70 to 5.46 | -148 to 198 | 5 of 20 | No |
| Commercial | Random Forest | 5.19 to 5.34 | -36 to 4 | 18 of 20 | No | 4.26 to 3.99 | -3 to 66 | 0 of 20 | No |
| Commercial | AdaBoost | 5.88 to 6.42 | -135 to 1 | 19 of 20 | No | 3.68 to 3.57 | -31 to 56 | 1 of 20 | No |
| Domestic | Linear Regression | 4.01 to 4.40 | -49 to 11 | 20 of 20 | No | 4.01 to 4.40 | -49 to 11 | 20 of 20 | No |
| Domestic | Random Forest | 4.73 to 4.59 | 2 to 8 | 0 of 20 | Yes | 5.70 to 6.17 | -35 to 0 | 20 of 20 | No |
| Domestic | AdaBoost | 6.04 to 5.90 | -3 to 13 | 1 of 20 | No | 6.13 to 6.05 | -9 to 11 | 4 of 20 | No |

Only Random Forest for domestic, in the main design, passed, which is 1 of 9 tests there, and none of 9 in
the yearly-change design.

**Why the two Linear Regression rows for domestic are identical.** They are not a copy error. The
12-month lag was chosen in all 15 domestic runs, and when a linear model already contains last
year's value, forecasting the level and forecasting the change from last year are the same
equation written in two ways. For total and commercial that lag is often not chosen, so the two
designs differ.

### One driver at a time

| Driver | Tests | Helped in all three years | Passed |
|---|---|---|---|
| Temperature | 18 | 3 | 3 |
| Working days | 18 | 1 | 0 |
| Ramadan | 18 | 0 | 0 |

These are the three tests that temperature passed.

| Design | Sector | Model | 2022 | 2023 | 2024 | Average change in error | Shuffled as good |
|---|---|---|---|---|---|---|---|
| Main | Domestic | Random Forest | -1.5% | -2.0% | -2.8% | -2.1% | 1 of 20 |
| Yearly change | Commercial | Random Forest | -2.4% | -1.1% | -3.0% | -2.2% | 0 of 20 |
| Yearly change | Domestic | Random Forest | -8.5% | -7.1% | -8.1% | -7.9% | 0 of 20 |

**The temperature result is consistent with physical expectation (household cooling demand) but is
weak evidence.** Temperature passed 3 of 18 single-driver tests, all with Random Forest. Two were
for domestic and one was for commercial. The one combined test that passed (1 of 9, Random Forest
for domestic) cannot be credited to temperature, because feature selection never chose temperature for
domestic. It chose Ramadan in 14 of 15 runs and working days in 7.

### Upper bound: perfect weather (NOT a realistic forecast)

Here the models are given the **actual** temperature of the month being forecast, which nobody
could know in advance. It only shows the most that better weather information could add to this
design. MAPE in %.

| Sector | Model | Previous month's temperature (main) | Actual temperature of the forecast month | Naive + latest growth |
|---|---|---|---|---|
| Total | Linear Regression | 6.18 | 6.30 | 2.38 |
| Total | Random Forest | 5.36 | 5.34 | 2.38 |
| Total | AdaBoost | 6.62 | 6.44 | 2.38 |
| Commercial | Linear Regression | 6.82 | 6.32 | 3.05 |
| Commercial | Random Forest | 5.34 | 5.24 | 3.05 |
| Commercial | AdaBoost | 6.42 | 5.97 | 3.05 |
| Domestic | Linear Regression | 4.40 | 3.87 | 3.14 |
| Domestic | Random Forest | 4.59 | 4.25 | 3.14 |
| Domestic | AdaBoost | 5.90 | 5.16 | 3.14 |

Even with perfect weather, no ML model reaches the simple formula.

## 6. The economic indicators

These tests use the design from before the new drivers, and did not change.

### One indicator at a time

Each was added alone, for three models, three sectors and two designs. To pass, it had to help in
all three years and beat at least 95% of 20 random series.

| Indicator | Tests | Helped in all three years | Passed |
|---|---|---|---|
| Manufacturing output (IPI) | 18 | 0 | 0 |
| Consumer prices (CPI) | 18 | 0 | 0 |
| Exports | 18 | 2 | 0 |
| Imports | 18 | 1 | 0 |
| Unemployment rate | 18 | 3 | 0 |

### All five together, against random numbers

MAE in MKWh, in the yearly-change design, the only one where economic data seemed to help.

| Sector | Model | No economic data | Real economic data | Random numbers (middle of 20) | Random at least as good |
|---|---|---|---|---|---|
| Total | Linear Regression | 593 | 663 | 614 | 13 of 20 |
| Total | Random Forest | 599 | 435 | 451 | 8 of 20 |
| Total | AdaBoost | 814 | 539 | 512 | 11 of 20 |
| Commercial | Linear Regression | 480 | 594 | 645 | 5 of 20 |
| Commercial | Random Forest | 604 | 439 | 411 | 13 of 20 |
| Commercial | AdaBoost | 635 | 380 | 392 | 6 of 20 |
| Domestic | Linear Regression | 118 | 137 | 166 | 2 of 20 |
| Domestic | Random Forest | 197 | 197 | 196 | 11 of 20 |
| Domestic | AdaBoost | 194 | 211 | 192 | 18 of 20 |

## 7. What the models relied on

### Share of SHAP importance, Random Forest

Average of 15 runs, with 2022, 2023 and 2024 in brackets. Columns add up to 100%, apart from
rounding.

| Input | Total | Commercial | Domestic |
|---|---|---|---|
| Past electricity use | 21% (23, 13, 23) | 25% (23, 30, 25) | 74% (68, 79, 76) |
| Consumer prices | 49% (32, 32, 64) | 42% (42, 4, 60) | 16% (23, 7, 15) |
| Exports | 11% (2, 31, 6) | 5% (2, 8, 4) | not chosen |
| Unemployment rate | 4% (8, 3, 2) | 12% (9, 27, 6) | 3% (2, 4, 2) |
| Manufacturing output | 8% (18, 11, 2) | 8% (9, 15, 4) | 1% (4, 0, 0) |
| Temperature | 3% (8, 4, 0) | 4% (9, 7, 0) | not chosen |
| Ramadan | not chosen | not chosen | 3% (2, 5, 1) |
| Working days | 2% (7, 0, 0) | 3% (7, 4, 1) | 1% (1, 1, 0) |
| Time of year | not chosen | 1% (0, 2, 0) | 3% (0, 3, 4) |
| Imports | 3% (2, 6, 2) | 0% (0, 2, 0) | 0% (0, 0, 1) |

### Do the top three features stay the same?

Average number shared, out of 3.

| Sector | Model | Across years | Across seeds | Commercial against domestic |
|---|---|---|---|---|
| Total | Linear Regression | 1.87 | 2.37 | 1.40 |
| Total | Random Forest | 0.87 | 2.30 | 1.53 |
| Total | AdaBoost | 1.20 | 2.10 | 1.07 |
| Commercial | Linear Regression | 1.73 | 2.07 | 1.40 |
| Commercial | Random Forest | 1.33 | 2.57 | 1.53 |
| Commercial | AdaBoost | 1.20 | 2.37 | 1.07 |
| Domestic | Linear Regression | 1.53 | 2.63 | 1.40 |
| Domestic | Random Forest | 2.87 | 2.87 | 1.53 |
| Domestic | AdaBoost | 2.60 | 2.67 | 1.07 |

### Do the top features help? A remove-and-retrain test

This is a RemOve And Retrain (ROAR) style test, after Hooker et al. (2019) [5]. We removed the top
1, 2 and 3 SHAP features, trained the model again, and compared the rise in MAPE with removing
every possible choice of 1, 2 or 3 features. Below 0 means the forecasts got **better**.

| Sector | Model | Top features removed | Random features removed | Choices that hurt as much | Useful? | Without the new drivers: top, random, useful? |
|---|---|---|---|---|---|---|
| Total | Linear Regression | -0.93 | -0.62 | 46% | No | -1.09, -0.62, no |
| Total | Random Forest | -0.26 | -0.05 | 55% | No | -0.15, -0.04, no |
| Total | AdaBoost | -1.26 | -0.44 | 57% | No | -0.46, +0.02, no |
| Commercial | Linear Regression | -1.81 | -0.77 | 56% | No | -3.50, -1.45, no |
| Commercial | Random Forest | -0.24 | -0.04 | 39% | No | -0.33, -0.03, no |
| Commercial | AdaBoost | -0.95 | -0.16 | 61% | No | -0.63, -0.06, no |
| Domestic | Linear Regression | +0.32 | +0.31 | 59% | No | +0.65, +0.64, no |
| Domestic | Random Forest | +1.80 | +0.30 | 27% | Yes | +1.63, +0.23, yes |
| Domestic | AdaBoost | +0.24 | -0.03 | 50% | No | +0.09, -0.11, no |

**For total and commercial, the features the models rely on most do not help them forecast unseen
years; removing them improved accuracy, which suggests overfitting.**

**Domestic is the exception.** Removing the top features made all three models worse on average.
For Random Forest the top features were clearly useful, because removing them hurt more than random
removal for 1, 2 and 3 features, and in all three years.

**What this test cannot show.** It shows whether features are useful, not whether SHAP describes
the model correctly. The retrained model is a new one, and can lean on other features that carry
the same information.

### Features that survived selection in at least 10 of 15 runs

| Sector | Feature | 2022 | 2023 | 2024 | Runs out of 15 |
|---|---|---|---|---|---|
| Total | `consumption_lag1` | 5 | 5 | 5 | 15 |
| Total | `cpi_lag3` | 5 | 5 | 5 | 15 |
| Total | `ipi_manufacturing_lag1` | 5 | 5 | 5 | 15 |
| Total | `cpi_lag1` | 3 | 5 | 5 | 13 |
| Total | `exports_lag1` | 1 | 5 | 5 | 11 |
| Total | `temperature_lag1` | 5 | 5 | 0 | 10 |
| Total | `unemployment_lag1` | 5 | 3 | 2 | 10 |
| Commercial | `consumption_lag1` | 5 | 5 | 5 | 15 |
| Commercial | `cpi_lag3` | 5 | 5 | 5 | 15 |
| Commercial | `ipi_manufacturing_lag1` | 5 | 5 | 5 | 15 |
| Commercial | `unemployment_lag1` | 5 | 5 | 5 | 15 |
| Commercial | `consumption_lag2` | 4 | 3 | 5 | 12 |
| Commercial | `working_days` | 5 | 5 | 1 | 11 |
| Commercial | `temperature_lag1` | 5 | 5 | 0 | 10 |
| Domestic | `consumption_lag1` | 5 | 5 | 5 | 15 |
| Domestic | `consumption_lag12` | 5 | 5 | 5 | 15 |
| Domestic | `cpi_lag3` | 5 | 5 | 5 | 15 |
| Domestic | `unemployment_lag1` | 5 | 5 | 5 | 15 |
| Domestic | `ramadan_share` | 5 | 5 | 4 | 14 |
| Domestic | `consumption_lag2` | 3 | 3 | 5 | 11 |
| Domestic | `month_05` | 0 | 5 | 5 | 10 |

## 8. Two robustness checks

MAPE in %. A star marks a model that is meaningfully better than seasonal naive.

| Sector | Model | Main | Publication delay | Predict the change |
|---|---|---|---|---|
| Total | Linear Regression | 6.18 | 7.57 | 4.45 |
| Total | Random Forest | 5.36 | 5.92 | 3.21 |
| Total | AdaBoost | 6.62 | 5.91 | 2.92* |
| Commercial | Linear Regression | 6.82 | 9.37 | 5.46 |
| Commercial | Random Forest | 5.34 | 7.04 | 3.99 |
| Commercial | AdaBoost | 6.42 | 7.74 | 3.57* |
| Domestic | Linear Regression | 4.40 | 6.12 | 4.40 |
| Domestic | Random Forest | 4.59 | 5.82 | 6.17 |
| Domestic | AdaBoost | 5.90 | 6.26 | 6.05 |

- **Publication delay:** consumption from 12 months ago and indicators from 3 months ago, because
  DOSM publishes later than one month. Temperature stays at one month, because ERA5 is published
  about five days later. No model passed.
- **Predict the change:** forecast the change since the same month last year, then add it back.
  AdaBoost passed for total and commercial. It still had a higher error than naive + latest
  growth.
- **No ML model had a lower average error than naive + latest growth** in any of the 11 designs
  we ran, including the perfect-weather one.

## 9. Data, and how it was prepared

Every file, link, licence and check date is in [data/raw/sources.csv](data/raw/sources.csv). The
indicator links are in `src/settings.py`.

**Temperature.** Daily mean temperature (`temperature_2m_mean`) from Open-Meteo's historical
archive [6], using the ERA5 model only [7]. The default option mixes several weather models, so it
was not used. Days are averaged into months. Five cities are combined using 2018 state
populations from DOSM. Each state uses the city closest to its own capital, in a straight line.
The year is fixed at 2018 so that no later information leaks in.

| City | States it stands for | Weight |
|---|---|---|
| Kuala Lumpur | Selangor, Kuala Lumpur, Putrajaya, Negeri Sembilan, Melaka, Pahang, Terengganu | 41.1% |
| Johor Bahru | Johor | 11.6% |
| George Town | Penang, Kedah, Perlis, Perak, Kelantan | 26.4% |
| Kota Kinabalu | Sabah, Labuan | 12.3% |
| Kuching | Sarawak | 8.6% |

**Working days.** Monday to Friday, minus nationwide public holidays and their replacement days,
plus Deepavali, which is a holiday everywhere except Sarawak. Six days that were announced only
shortly before, such as election days, are not counted as holidays, because a forecaster could
not have known them. They are marked in `data/raw/holidays.csv`.

**Ramadan.** The first day comes from two sources that agree for all seven years. The last day is
the day before Aidilfitri.

**Consumption.** The electricity figures are read from
[project 1's cleaned file](../01-energy-dashboard/data/clean/electricity_consumption.csv), so both projects use one copy. Its
source, checks and known problems are in project 1's [data card](../01-energy-dashboard/DATA_CARD.md). Total is DOSM's `local` row, which is electricity used inside Malaysia. DOSM's own
`total` row adds exports and losses. Commercial includes industry and mining, and domestic
includes public lighting.

**Manufacturing output** is used instead of the headline Industrial Production Index, because the
headline includes electricity generation. **GDP** (Gross Domestic Product) is left out, because it is
quarterly, and filling in the months between would invent values.

## 10. Decisions and later changes

**Page design (18 December 2026).** The page has the same look as project 1, with a rounded title panel whose
topographic texture is drawn in code by [Taste Skill](https://github.com/leonxlnx/taste-skill) (MIT License; the
code and its licence are in `../framework/page`), the answer in a lighter panel below it, and the charts on white
plates. The font is Public Sans, under the SIL Open Font License, and the charts use the Plotly library. This
changed how the page looks, not any number or finding.

### How the ranking rules were set

- **Not fully blind.** The cut-offs and weights were set on 17 December 2026, after project 2's
  earlier accuracy results had been seen. They were fixed before any ranking was calculated.
- **Which design is ranked.** `settings.py` defined the main design, with the new drivers, before
  any new result existed, and the ranking code already read that design. The line
  `RANKING_DESIGN = "main"`, which says so openly, was added afterwards.

### Changes to the rules before any ranking was calculated

1. The stability distance first divided by the largest value in the table. It was changed on 17
   December 2026, because that rule forced the least stable method into considerable shift even
   when every method was stable.
2. The stability denominator was changed from each method's own MAPE to the seasonal naive's MAPE
   on 17 December 2026, after checking the rule against project 2's known error figures and before
   any ranking was calculated, because the earlier rule gave the most stable method the worst
   opinion.

### Post-hoc changes, made after the first ranking was seen

1. **A bug was fixed.** The SHAP step gave the tree models their features in a different order from
   the forecasting step. Tree models break ties by that order, so the explained models were
   slightly different from the ones that made the forecasts. This was also true of the version
   published before the upgrade. No forecast, p-value or rank changed. The SHAP numbers, the
   removal test and two ranking scores did. `explain.py` now stops if the explained model does not
   give exactly the saved forecasts.
2. **A criterion was renamed, with no change to its rule.** Explanation faithfulness became
   usefulness of the top features, because removing and retraining does not test whether SHAP
   describes the model correctly.
3. **The ranking without the new drivers** was added as a robustness check.

### Correction published on 17 December 2026: the SHAP step explained slightly different models

**What was wrong.** SHAP (SHapley Additive exPlanations) shows how much each input mattered to a
model. The forecasting step gave each model its 8 chosen features in one order. The SHAP step
listed the same 8 features in another order. Random Forest and AdaBoost can give slightly
different results when the order changes, because the order affects how ties between equally good
splits are broken. In this project both models consider all 8 features at every split, so ties are
the only reason. So SHAP was explaining models that were close to, but not exactly, the ones that
made the forecasts.

**What changed.** Only the SHAP results for Random Forest and AdaBoost. This is the average number
of top-three features that two test years share, out of 3.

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

The figures in this note are for the version published before the upgrade. The tables elsewhere in this file are for the
upgraded version, which has the same fix.

### Changes in the first version of this project

Testing the indicators in the yearly-change design, and the groups of random series, were added
after the first results. Naive + latest growth was not in the original brief.

### Notes on the published paper

- The paper does not state its criteria weights. Equal weights reproduce its published scores.
- The printed score formula (Eq. 15) multiplies by K/2, which is 3. The published scores do not
  include this factor. The order of the methods is the same either way.
- In Table 7, the second fuzzy grade of the neural network for the first expert (S3, 0.3469)
  appears inconsistent with the other published scores.

## 11. Limitations

1. **Little data.** There are 84 months, 36 to 60 of them for training one month ahead, and fewer
   for longer horizons. There are only three test years.
2. **COVID-19** affects much of the training data, above all for the 2022 test.
3. **Only two sectors.** Factories cannot be separated from shops and offices.
4. **The 1-month lags are optimistic.** DOSM publishes later than that. This also helps naive +
   latest growth.
5. **Revised data.** We use today's corrected figures, not the first ones published.
6. **A possible recording change in January 2023.** Recorded losses fell as private generation
   jumped. See project 1.
7. **The opinions are rule-based** and were set by one author who had seen earlier accuracy
   results.
8. **Accuracy saturates in the ranking.** See section 2.
9. **Working days are approximate.** State holidays are not included, and some states had a Friday
   and Saturday weekend.
10. **Temperature is approximate.** Five cities stand for 16 states. ERA5 averages areas of about
    25 km.
11. **Ramadan and some holidays** depend on moon sighting, so the exact day can move by one.
12. **Electricity prices are not included.** Trade is in ringgit, so it also moves with prices and
    the exchange rate.
13. **Settings were not tuned.** Model sizes and the number of features kept are fixed choices.
14. **Many comparisons.** With this many tests, some look good by luck. That is why we use random
    series, shuffled drivers and Holm's correction.
15. **The best ML model was chosen on the test years,** so its score is slightly flattering.
16. **SHAP shares credit between similar features,** so small differences mean little.

## 12. References

1. G. G. Shayea, M. H. M. Zabil et al. (2024). *Fuzzy Evaluation and Benchmarking Framework for
   Robust Machine Learning Model in Real-Time Autism Triage Applications*. International Journal of
   Computational Intelligence Systems, 17:151. <https://doi.org/10.1007/s44196-024-00543-3>
2. G. G. Shayea, M. H. M. Zabil et al. (2025). *Validation Framework for Robust and Explainable
   Machine Learning Models in Autism Spectrum Disorder Triage*. Mesopotamian Journal of Big Data,
   2025, 448-475. <https://doi.org/10.58496/MJBD/2025/027>
3. F. X. Diebold and R. S. Mariano (1995). *Comparing Predictive Accuracy*. Journal of Business &
   Economic Statistics, 13(3), 253-263. <https://doi.org/10.1080/07350015.1995.10524599>
4. D. Harvey, S. Leybourne and P. Newbold (1997). *Testing the equality of prediction mean squared
   errors*. International Journal of Forecasting, 13(2), 281-291.
   <https://doi.org/10.1016/S0169-2070(96)00719-4>
5. S. Hooker, D. Erhan, P.-J. Kindermans and B. Kim (2019). *A Benchmark for Interpretability
   Methods in Deep Neural Networks*. Advances in Neural Information Processing Systems, 32.
   <https://arxiv.org/abs/1806.10758>
6. P. Zippenfenig (2023). *Open-Meteo.com Weather API*. Zenodo.
   <https://doi.org/10.5281/ZENODO.7970649>
7. H. Hersbach et al. (2023). *ERA5 hourly data on single levels from 1940 to present*. Copernicus
   Climate Change Service (C3S) Climate Data Store. <https://doi.org/10.24381/cds.adbb2d47>
8. N. A. Mohd Noor et al. (2026). *Assessing the Impact of Economic Variables on the Energy Demand
   in Malaysia: A Regression Approach*. Engineering, Technology & Applied Science Research, 16(1),
   31939-31946. <https://doi.org/10.48084/etasr.15272>
9. D. H. Husaini and H. H. Lean (2015). *Does electricity drive the development of manufacturing
   sector in Malaysia?* Frontiers in Energy Research, 3:18.
   <https://doi.org/10.3389/fenrg.2015.00018>
10. V. G. R. Chandran, S. Sharma and K. Madhavan (2010). *Electricity consumption-growth nexus: The
    case of Malaysia*. Energy Policy, 38(1), 606-612. Only the abstract was read.
    <https://econpapers.repec.org/RePEc:eee:enepol:v:38:y:2010:i:1:p:606-612>

**How this compares with earlier Malaysian studies.** References 8 to 10 link GDP, manufacturing
output and energy use over decades. Manufacturing output also survived our selection for total and
commercial, but it did not improve the forecasts. Both can be true, because those studies ask what moves
together over many years, and this one asks what improves next month's forecast when recent
consumption is already known. This is a comparison, not proof of cause.

## Appendix: the designs from before the upgrade

None of these use temperature, working days or Ramadan. They reproduce the results published
before the upgrade exactly. MAPE in %. A star marks a model that is meaningfully better than
seasonal naive.

| Sector | Model | Original | No economics | Publication delay | Predict the change | Predict the change, no economics | Mutual information | No selection |
|---|---|---|---|---|---|---|---|---|
| Total | Linear Regression | 6.08 | 4.29 | 7.90 | 4.76 | 4.29 | 6.54 | 7.95 |
| Total | Random Forest | 5.34 | 5.32 | 5.90 | 3.17 | 4.33 | 4.94 | 5.42 |
| Total | AdaBoost | 6.55 | 6.59 | 6.81 | 3.98 | 5.96 | 6.03 | 6.70 |
| Commercial | Linear Regression | 7.89 | 3.70* | 9.59 | 5.70 | 4.61* | 7.49 | 11.22 |
| Commercial | Random Forest | 5.19 | 5.23 | 6.33 | 4.26 | 5.76 | 5.55 | 5.86 |
| Commercial | AdaBoost | 5.88 | 5.73 | 7.07 | 3.68* | 6.05 | 7.63 | 7.09 |
| Domestic | Linear Regression | 4.01 | 3.41 | 4.83 | 4.01 | 3.41 | 4.54 | 6.64 |
| Domestic | Random Forest | 4.73 | 4.66 | 5.90 | 5.70 | 5.73 | 4.87 | 4.86 |
| Domestic | AdaBoost | 6.04 | 6.12 | 6.26 | 6.13 | 5.66 | 5.16 | 5.77 |
