# Can machine learning forecast Malaysia's electricity use?

**Not better than a one-line formula. The same month last year, adjusted for the latest yearly growth, beat every machine learning model at forecasting next month.**

By Hasif Hammani Mohd Alizam

**[Open the live page](https://hsfhmmni.github.io/uniten-projects/02-electricity-forecast/)** on a phone or a computer,
or download [forecast.html](output/forecast.html), which works without internet.

Machine learning (ML) programs learn patterns from past examples. Here they forecast Malaysia's
monthly electricity use for 2022 to 2024, using past use, the economy, temperature and the calendar.

## The answer

1. **ML did not win.** The best model, Random Forest, missed total use by 5.4% on average. The
   simple formula missed by 2.4%. For total and commercial use, that gap is very unlikely to be luck.
2. **Judging on several criteria gives the same winner.** A fuzzy ranking on accuracy and
   stability puts the formula first in every sector, under all 18 settings we tried. Among the ML
   models, Random Forest is first.
3. **No ML model was significantly better than a simple method** 1, 3 or 12 months ahead. At 12
   months, the formula loses its lead and simpler rules do best.
4. **Temperature gives weak evidence of helping.** Economic data was not clearly better than random numbers.
5. **The models lean on the wrong things.** For total and commercial use, taking away the features
   they relied on most made the forecasts better, which suggests overfitting. Domestic use is the
   exception.

![Average miss of each method, 2022 to 2024](output/charts/average_miss.png)

## Results

MAPE (mean absolute percentage error) is the average miss in %. The rank uses three criteria, which are
accuracy, stability across random starts and stability across years. An equals sign (=) marks a tie.

| Method | Total: MAPE, rank | Commercial: MAPE, rank | Domestic: MAPE, rank |
|---|---|---|---|
| **Last year + latest growth** | 2.38, 1 | 3.05, 1 | 3.14, 1 |
| Same month last year | 5.54, =2 | 5.96, 2 | 5.48, =4 |
| Straight-line trend | 6.20, =2 | 8.74, =3 | 3.97, =2 |
| *Random Forest* | 5.36, 4 | 5.34, =3 | 4.59, =4 |
| *Linear Regression* | 6.18, 6 | 6.82, 6 | 4.40, =2 |
| *AdaBoost* | 6.62, 5 | 6.42, 5 | 5.90, =4 |

ML models are in italics. The opinions behind the ranking are rule-based and were defined by the
author. They are not expert opinions.

## How it was tested

- Each year is forecast from earlier years only, and the months are never shuffled.
- A test replaces all later data with nonsense and checks that earlier forecasts do not move.
- The ranking method is from [Shayea et al. (2024)](https://doi.org/10.1007/s44196-024-00543-3). Our code
  reproduces that paper's published scores.

## Main limitations

1. There are only 84 months of data and three test years, and COVID-19 affects many of them.
2. A real forecaster would not have last month's figures yet, because they are published later.
3. The ranking rules were set by one person who had already seen earlier accuracy results.

## How to run it

With Python from python.org, run these in this folder (about 20 minutes on a 16-core computer). Keep
the whole repository together, because it uses the `framework` folder and project 1's data.

```
python -m pip install -r requirements.txt
python src/run_all.py
```

## Data

Department of Statistics Malaysia (DOSM), and Open-Meteo's copy of the ERA5 weather record. The electricity
figures are read from [project 1](../01-energy-dashboard/DATA_CARD.md). Every other file, link and licence is in
[sources.csv](data/raw/sources.csv).

**Read more:** [EXPLAINED.md](EXPLAINED.md) walks through every step for beginners.
[DETAILS.md](DETAILS.md) has every table, decision, limitation and reference.

I built this project with help from AI coding tools. Every number here is produced by the code in this folder, and I checked the results and the leakage test myself.
