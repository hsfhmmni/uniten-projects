# Can machine learning forecast Malaysia's electricity use?

By Hasif Hammani Mohd Alizam

**[Open the live page](https://hsfhmmni.github.io/uniten-projects/02-electricity-forecast/)** on a phone or a computer.

Or download [forecast.html](output/forecast.html) and double-click it. It works
without internet.

This project forecasts Malaysia's monthly electricity consumption for 2022, 2023
and 2024. It compares machine learning (ML, programs that learn patterns from
past examples) with very simple methods, and checks whether economic data helps.

New to the topic? Read [EXPLAINED.md](EXPLAINED.md) first. It walks through every
step in plain language.

## The answer

1. **As designed, no ML model meaningfully beat "same month last year".** Random
   Forest came closest, with a 5.3% average miss on total consumption against
   5.5%. That gap is small enough to be luck.
2. **A one-line formula beat every ML model.** "Same month last year, times the
   latest yearly growth" missed by only 2.4% on total consumption.
3. **No economic indicator showed a genuine benefit**, in any sector. Random,
   made-up series often "helped" just as much.
4. **The results were unstable from year to year**, and so were the reasons the
   models gave for their forecasts.

![Average miss of each method, 2022 to 2024](output/charts/average_miss.png)

*Same month last year* is the seasonal naive baseline, *Straight-line trend* is
Trend + month, and *Last year + latest growth* is Naive + latest growth.

## Main results

MAPE (mean absolute percentage error) is the average miss as a percentage of the
true value. Lower is better. "Year range" is the worst year minus the best year.
"Seed spread" is the standard deviation across five random seeds (fixed starting
points for the random parts of a model).

| Target | Method | MAE (MKWh) | MAPE | 2022 | 2023 | 2024 | Year range | Seed spread | Meaningfully beats seasonal naive? |
|---|---|---|---|---|---|---|---|---|---|
| Total | Seasonal naive | 775 | 5.5% | 5.1 | 6.5 | 5.0 | 1.4 | 0 | (reference) |
| | Trend + month | 871 | 6.2% | 5.2 | 7.2 | 6.1 | 2.0 | 0 | No |
| | *Naive + latest growth* | **326** | **2.4%** | 3.1 | 2.3 | 1.7 | 1.4 | 0 | **Yes** |
| | Linear Regression | 852 | 6.1% | 3.7 | 11.9 | 2.7 | 9.3 | 1.08 | No |
| | Random Forest | 744 | 5.3% | 5.7 | 6.6 | 3.7 | 3.0 | 0.13 | No |
| | AdaBoost | 902 | 6.5% | 9.2 | 6.9 | 3.5 | 5.7 | 0.31 | No |
| Commercial and industrial | Seasonal naive | 623 | 6.0% | 6.7 | 6.7 | 4.5 | 2.3 | 0 | (reference) |
| | Trend + month | 916 | 8.7% | 9.0 | 9.9 | 7.3 | 2.7 | 0 | No |
| | *Naive + latest growth* | **313** | **3.0%** | 4.4 | 3.0 | 1.8 | 2.7 | 0 | **Yes** |
| | Linear Regression | 828 | 7.9% | 6.1 | 14.9 | 2.6 | 12.3 | 0.66 | No |
| | Random Forest | 543 | 5.2% | 6.1 | 6.5 | 2.9 | 3.6 | 0.16 | No |
| | AdaBoost | 614 | 5.9% | 6.9 | 7.8 | 3.0 | 4.8 | 0.24 | No |
| Domestic (homes) | Seasonal naive | 193 | 5.5% | 2.8 | 6.4 | 7.2 | 4.5 | 0 | (reference) |
| | Trend + month | 132 | 4.0% | 6.4 | 2.3 | 3.2 | 4.2 | 0 | No |
| | *Naive + latest growth* | **108** | **3.1%** | 3.2 | 2.6 | 3.6 | 1.0 | 0 | No |
| | Linear Regression | 137 | 4.0% | 3.8 | 3.4 | 4.8 | 1.4 | 0.15 | No |
| | Random Forest | 166 | 4.7% | 3.0 | 5.3 | 5.9 | 3.0 | 0.14 | No |
| | AdaBoost | 213 | 6.0% | 3.2 | 6.6 | 8.3 | 5.1 | 0.17 | No |

MAE (mean absolute error) is the average miss in MKWh (millions of kilowatt-hours).
"Naive + latest growth" is in italics because it was not in the original brief. It
was added so that the comparison is fair: the ML models see last month's
consumption, and the two baselines in the brief do not. The full table, including
the explainability columns, is [summary.csv](output/tables/summary.csv).

**The rule for "meaningfully beats"**, fixed before seeing any result: the average
miss must be lower in all three test years, and the 95% range for the saving
must stay above zero.

![Actual and forecast consumption in 2024](output/charts/forecast_2024.png)

## Conclusion

### Does any model meaningfully beat the seasonal baseline?

**Not in the main experiment.** None of the nine model and sector combinations
passed the rule. The likely reasons:

- **Growth mattered more than season.** Total consumption grew 5.4%, 7.0% and 5.3%
  in the three test years. "Same month last year" misses by roughly that growth,
  and correcting for it removes 58% of the error for total, 50% for commercial
  and 44% for domestic.
- **Tree models cannot forecast a record.** Random Forest and AdaBoost answer
  using months they have already seen. In 2024, six months were higher than any
  earlier month, so the Random Forest line above is almost flat.
- **There is very little data.** There are 84 months, and the 12-month lag uses up
  the first 12. The first models learn from only 36 months, 2019-2021, which
  include the COVID-19 lockdowns.

**Changing the design helped, but not enough.** When the models forecast the
*change* since last year instead of the level, Random Forest's miss on total
consumption fell from 5.3% to 3.2%. Across all seven designs, 3 of 63 combinations
passed the rule against seasonal naive, all in the commercial sector. With 63
attempts, a few passes can be luck. **None of the 63 had a lower average error than
"naive + latest growth".**

**With realistic publication delays, ML had no advantage.** When the models got
only older data (consumption from 12 months ago, indicators from 3 months ago), no
model passed the rule.

### Which economic indicators helped, and for which sectors?

**None that we can trust, for any sector.**

- **Survived selection:** CPI (Consumer Price Index) survived in all 15 runs for
  every target. So did manufacturing output for total and commercial, exports for
  total, and unemployment for commercial and domestic.
- **Surviving is not the same as helping.** In the main design, removing all the
  economic data changed the error of Random Forest and AdaBoost by under 2%. It
  made Linear Regression *better*.
- **One at a time:** each indicator was added alone to three models, three
  targets and two designs, which makes 90 tests. None both helped in every year
  and beat at least 95% of random series.
- **All together:** in the "yearly change" design, the five indicators cut the error
  by 27% (Random Forest, total) and 40% (AdaBoost, commercial). That looks
  impressive, but groups of five **random** series did at least as well 40% and
  30% of the time. The gain cannot be credited to the economy.

CPI is the clearest warning. It is often a top feature, yet adding it made the
2022 error for the commercial sector 69-106% worse, depending on the model. CPI and consumption
both rise over time, so CPI mostly tells a model "it is later now".

![Miss with no economic data, real data and random numbers](output/charts/real_vs_random.png)

### How stable were the results?

**Not very, and that is a finding in itself.**

- **Across years: unstable.** Linear Regression missed total consumption by 2.7%
  in 2024 and by 11.9% in 2023. Testing on 2024 alone would have made every model
  look good for total and commercial.
- **Across seeds: fairly stable.** The spread was 0.1 to 0.3 percentage points for
  the tree models. Linear Regression reached 1.1, only because the selection step
  before it is random.
- **Explanations across years: depends on the sector.** For Random Forest, the top
  three features in two different years shared on average 0.9 of 3 for total and
  1.2 of 3 for commercial, but all 3 for domestic. These figures were corrected on 17
  December 2026. See [DETAILS.md](DETAILS.md#corrections).
- **Explanations across sectors: different.** Commercial and domestic shared about
  1 to 1.5 of their top three features.

![SHAP importance for the Random Forest](output/charts/shap_best_model.png)

Each bar adds up all versions of an input, and the bars add up to 100%. SHAP
(SHapley Additive exPlanations) shows what the *model* used, not what causes electricity use.

### Features that survived selection

Number of runs, out of 15 (3 test years x 5 seeds). Only features that survived
in at least 10 runs are listed. The full list is
[surviving_features.csv](output/tables/surviving_features.csv).

| Target | Survived in all 15 runs | Survived in 10 to 14 runs |
|---|---|---|
| Total | Consumption 1 month ago; CPI 1 and 3 months ago; exports and manufacturing output 1 month ago | Consumption 3 months ago; unemployment 1 month ago |
| Commercial | Consumption 1 month ago; CPI 3 months ago; manufacturing output and unemployment 1 month ago | Consumption 2 months ago; CPI and exports 1 month ago |
| Domestic | Consumption 1, 2 and 12 months ago; CPI 3 months ago; unemployment 1 month ago | Consumption 3 months ago; the month of May |

### How this compares with earlier Malaysian work

| Study | Data | Main finding |
|---|---|---|
| Noor et al. (2026) [1] | Yearly, 1980-2022, total energy | The abstract names GDP (Gross Domestic Product), manufacturing output and urban population as the most significant predictors |
| Husaini and Lean (2015) [2] | Manufacturing sector | In the long run, manufacturing output drives electricity use |
| Chandran et al. (2010) [3] | Yearly, 1971-2003 | Electricity use, GDP and price move together in the long run |

Manufacturing output also survived our selection for total and commercial use,
and over 2018-2024 it moves closely with total consumption (correlation 0.81).
But it did not improve the forecasts. Both can be true. The earlier studies mostly
ask what moves together over decades. We ask whether an indicator improves next
month's forecast when recent consumption is already known. Recent consumption
probably already contains most of what the economy is doing.

Noor et al. also used recursive feature elimination. Their conclusion says GDP
has limited explanatory power once overlap between the variables is considered,
which is the same difficulty we met with CPI.

**This is a comparison, not proof of cause.** Nothing here shows that any indicator
causes, or does not cause, electricity demand.

## How to run it

You need Python from python.org (tested with version 3.15 on Windows). Open a
terminal in the `02-electricity-forecast` folder and run these one at a time:

```
python -m pip install -r requirements.txt
python src/run_all.py
```

The first installs the libraries. The second runs everything and takes roughly
10 minutes. The data files are included, so no download is needed, but keep the whole
repository together, because the electricity data is in project 1's folder. The seeds are
fixed: running it again on the same computer gave identical results. Another
computer may differ in the last decimals.

| Step | File | What it does |
|---|---|---|
| - | `src/settings.py` | Every choice, in one place |
| 1 | `src/load_clean.py` | Reads, checks and lines up the data by month |
| 2 | `src/features.py` | Builds the inputs (lags and calendar months) |
| 3 | `src/models.py` | Baselines, feature selection and ML models |
| - | `tests/test_shared_data.py` | Checks that the electricity data is the same as project 1's |
| - | `tests/test_leakage.py` | Checks that no forecast sees the future |
| 4 | `src/walk_forward.py` | Trains and tests every method |
| 5 | `src/explain.py` | Calculates SHAP |
| 6 | `src/report.py` | Makes the tables and charts |
| 7 | `src/build_page.py` | Makes the web page, using the three files in `src/page` |

Other tables in `output/tables`: `variants.csv` (all seven designs),
`economics_value.csv` (with and without economic data), `indicator_verdicts.csv`
(one indicator at a time), `real_vs_random.csv`, `shap_shares.csv`,
`shap_stability.csv`, and `forecasts.csv` (every single
forecast).

## Data

All data comes from DOSM (Department of Statistics Malaysia) under the
[CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/).

**Electricity consumption**, the three targets in MKWh, is read from
[project 1's cleaned file](../01-energy-dashboard/data/clean/electricity_consumption.csv), so both
projects use one copy. Its source, checks and known problems are in project 1's
[data card](../01-energy-dashboard/DATA_CARD.md).

**The economic indicators** are in this folder. They were downloaded on 17 December 2026, and each
dataset ID and link was read from its catalogue page.

| File in `data/raw` | Dataset ID and page | Used for |
|---|---|---|
| `ipi_1d.parquet` | [ipi_1d](https://open.dosm.gov.my/data-catalogue/ipi_1d) | IPI (Industrial Production Index), manufacturing |
| `cpi_2d.parquet` | [cpi_headline](https://open.dosm.gov.my/data-catalogue/cpi_headline) | CPI, overall |
| `trade_headline.parquet` | [trade_headline](https://open.dosm.gov.my/data-catalogue/trade_headline) | Exports and imports, in ringgit |
| `lfs_month.parquet` | [lfs_month](https://open.dosm.gov.my/data-catalogue/lfs_month) | Unemployment rate |

**Check result:** January 2018 to December 2024, 84 months, no missing values in
any series. To download fresh copies of the indicators, delete the files in `data/raw`
and run again. Newer files may contain revised numbers, so results can change.

Choices made:

- **Total consumption** is DOSM's `local` row (electricity used inside Malaysia).
  DOSM's own `total` row adds exports and losses.
- **Manufacturing IPI, not the headline IPI.** The headline includes electricity
  generation, which is nearly the thing being forecast.
- **GDP is left out.** It is quarterly. Filling in the months between would invent
  values, and could leak future information.

## The web page

`output/forecast.html` shows the same results with interactive charts. It follows
the same design as project 1. Every result on it is read from the saved tables. The
font is Fira Sans, stored in `assets/fonts` under the SIL Open Font License, and the
charts use the Plotly library. Both are stored inside the page, so it works offline.

## Limitations

1. **Little data.** 84 months, 36 to 60 of them for training, and only three test
   years. The ranges are rough, and other years could give other answers.
2. **COVID-19** affects much of the training data, above all for the 2022 test.
3. **Only two sectors.** DOSM's commercial label includes industry and mining, so
   factories cannot be studied alone. Domestic includes public lighting.
4. **The 1-month lags are optimistic.** On 17 December 2026, DOSM's electricity file
   ended in June 2026, and the indicators ended in October. A real forecaster using
   only DOSM data would not have last month's numbers. This also applies to
   "naive + latest growth". The "publication delay" design tests older inputs, but
   still trains on data up to December of the previous year.
5. **Revised data.** We use today's corrected figures, not the first figures
   published at the time.
6. **One month ahead only.** Longer forecasts would be harder.
7. **A possible recording change in January 2023.** Project 1 found that recorded
   losses fell as private generation jumped. Some 2023 growth may come from this.
8. **No weather, holidays or prices.** Temperature, Ramadan and the festive dates,
   the number of working days and electricity tariffs are missing. Trade is in
   ringgit, so it also moves with prices and the exchange rate.
9. **Settings were not tuned.** Model sizes and the number of features kept (15,
   then 8) are sensible fixed choices. Tuning might help, but would be risky with
   so little data.
10. **Many comparisons.** With this many tests, some look good by luck. That is why
    the random series are included.
11. **Two checks were added after the first results:** testing indicators in the
    "yearly change" design, and the groups of random series. The main experiment
    and its rule did not change.
12. **"Best model" was chosen on the test years**, only to decide which model to
    draw. Its score is therefore slightly flattering.
13. **SHAP shares credit between similar features.** CPI 1 and 3 months ago are
    almost the same, so their separate sizes should not be over-read.

## References

1. N. A. Mohd Noor, M. F. Sulaima, M. K. Rahmat, N. Mohamad and H. Mokhlis (2026).
   *Assessing the Impact of Economic Variables on the Energy Demand in Malaysia: A
   Regression Approach*. Engineering, Technology & Applied Science Research, 16(1),
   31939-31946. <https://doi.org/10.48084/etasr.15272>
2. D. H. Husaini and H. H. Lean (2015). *Does electricity drive the development of
   manufacturing sector in Malaysia?* Frontiers in Energy Research, 3:18.
   <https://doi.org/10.3389/fenrg.2015.00018>
3. V. G. R. Chandran, S. Sharma and K. Madhavan (2010). *Electricity
   consumption-growth nexus: The case of Malaysia*. Energy Policy, 38(1), 606-612.
   Abstract only was read.
   <https://econpapers.repec.org/RePEc:eee:enepol:v:38:y:2010:i:1:p:606-612>
4. Department of Statistics Malaysia. *OpenDOSM data catalogue*. Pages linked in the
   data table above.
