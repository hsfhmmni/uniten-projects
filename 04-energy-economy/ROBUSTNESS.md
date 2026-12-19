# How reliable are Malaysia’s energy and economy results?

**Manufacturing growth tracked commercial electricity growth much more closely than domestic growth over 2019–2024. Outside comparisons touching 2020 or 2021, the difference almost disappeared.** The longer annual record also shows positive co-movement. The evidence for a lasting change in that relationship is weak.

[Full tables](audit/TABLES.md) · [Audit code](audit/check.py) · [Verified run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50470947032) · [Download tables and package versions](https://github.com/hsfhmmni/uniten-projects/actions/runs/50470947032/artifacts/17302638703)

## What was decided when

This is the Phase 10 post-hoc robustness audit. The [original registration](settings.json) at fc3528a1bee2beb3ee01b1f14365e7b29787b948 followed earlier exploration. [Phase 06](RESULTS.md), [Phase 07](FORECASTS.md), [Phase 08](ASEAN.md) and the [exploratory Phase 09](extension/RESULTS.md) were known when the [audit plan](https://github.com/hsfhmmni/uniten-projects/blob/f023cb1e52b177d355904779623b4304ecd0e5f1/04-energy-economy/audit/PLAN.md) was committed. Reusing these dates cannot supply an independent sample. All new checks are exploratory. The original results and test families remain intact.

## Monthly activity · Q3, Q4, Q9 and Q10

For each month compare growth with the same month one year earlier. The gap is the signed correlation of manufacturing with commercial electricity minus its correlation with domestic electricity. A gap can exceed one because it is a difference between two numbers in the range −1 to +1. Commercial includes industrial and mining use. Domestic includes public lighting.

| sample | n | commercial | domestic | gap |
|---|---|---|---|---|
| primary | 72 | 0.7662 | -0.4764 | 1.2426 |
| pandemic_free | 36 | -0.1454 | -0.1945 | 0.0491 |
| omit_2023 | 60 | 0.8296 | -0.4902 | 1.3198 |
| spearman | 72 | 0.4403 | -0.4854 | 0.9257 |
| adjusted | 72 | 0.8153 | -0.4152 | 1.2305 |
| drop_2019 | 60 | 0.7681 | -0.4875 | 1.2557 |
| drop_2020 | 60 | 0.6825 | -0.4414 | 1.1239 |
| drop_2021 | 60 | 0.7704 | -0.4921 | 1.2625 |
| drop_2022 | 60 | 0.7731 | -0.4584 | 1.2316 |
| drop_2023 | 60 | 0.8296 | -0.4902 | 1.3198 |
| drop_2024 | 60 | 0.7802 | -0.5042 | 1.2844 |
| log_levels | 84 | 0.7839 | 0.4938 | 0.2901 |
| detrended_logs | 84 | 0.6855 | -0.4894 | 1.1749 |
| detrended_growth | 72 | 0.7916 | -0.4833 | 1.2749 |
| joint_exclusions | 24 | 0.1727 | -0.354 | 0.5267 |
| log_growth | 72 | 0.7901 | -0.489 | 1.2792 |

* The main 72-month gap was 1.243. A paired moving-block bootstrap, resampling consecutive runs of months together, reproduced all 30,000 valid draws across the three choices of block length. The 95% interval using 12 months was 1.000–1.437. Six and eighteen months gave 0.874–1.445 and 0.999–1.456. With only six years, these intervals are approximate.
* Spearman ranks reduce the influence of extremes. Adjusting each growth series for changes in temperature, working days and the share of Ramadan gives a similar gap to the original. Removing a linear time trend and month effects also leaves a positive gap. Raw log levels give two positive correlations, illustrating why the transformation matters.
* Dropping one month at a time gives 1.129 (omit May 2020) through 1.316 (omit April 2021). Dropping one year gives 1.124–1.320. All 37 overlapping three-year windows are positive, but every one contains pandemic comparisons.
* Removing growth rates with either endpoint in 2020 or 2021 leaves 2019, 2023 and 2024. Both correlations then turn out negative and the gap falls by 96% to 0.049. Excluding 2023 alone checks the possible recording change and gives 1.320. Combining exclusions leaves only 2019 and 2024 and gives 0.527. These small subsets cannot establish a stable ordinary-year effect or identify its cause.
* Circular shifts preserve the sequence of manufacturing observations except at the wrap. None of 71 nonzero shifts matched the absolute observed gap. A shift of one month still gave 1.091. All five whole-year shifts gave negative gaps. This is a timing check, with no randomisation probability attached. Shared shocks can affect genuinely aligned series.

## Time dependence and predictor overlap

The augmented Dickey–Fuller diagnostic asks whether the data can rule out a persistent random trend called a unit root. We included a linear trend for log levels and a constant for growth. The Akaike information criterion selected the lag up to 12 months or three years. Holm adjustment covers these ten diagnostics together. The sample size below accounts for differencing and lags. M denotes manufacturing. Gross domestic product (GDP) measures output.

| series | form | n | lag | statistic | p | holm |
|---|---|---|---|---|---|---|
| M | log_level | 83 | 0 | -5.60487649 | 0.00001425 | 0.00009974 |
| M | growth | 70 | 1 | -5.5024188 | 0.00000206 | 0.00001851 |
| local_commercial | log_level | 72 | 11 | -1.36994243 | 0.86952188 | 1 |
| local_commercial | growth | 59 | 12 | -1.13824925 | 0.69958011 | 1 |
| local_domestic | log_level | 79 | 4 | -4.90718407 | 0.00030262 | 0.00181571 |
| local_domestic | growth | 71 | 0 | -5.57148376 | 0.00000146 | 0.00001464 |
| GDP | log_level | 44 | 0 | -1.05240116 | 0.93663676 | 1 |
| GDP | growth | 43 | 0 | -5.40678871 | 0.00000328 | 0.00002622 |
| electricity | log_level | 41 | 3 | -1.87315509 | 0.66846322 | 1 |
| electricity | growth | 41 | 2 | -1.44696612 | 0.55956457 | 1 |

At 5%, manufacturing, domestic electricity and GDP growth reject a unit root. Monthly commercial growth and annual electricity growth remain uncertain. A short series, seasonal structure and sudden disruptions limit this diagnostic. Removing trends cannot establish causation.

The table below uses standardised monthly growth and annual log growth in percentage points. The controlled regressions use the original standardised outcomes. The adjusted correlations above standardise again after removing controls, so their values can differ. SE means standard error. HAC means heteroskedasticity and autocorrelation consistent. The calculation uses Bartlett weights and a small-sample correction. The last columns give residual correlations one period apart and at the chosen lag, then an unadjusted Ljung–Box diagnostic probability. Small values suggest that the errors still depend on earlier errors. These diagnostics support caution and do not replace the registered block intervals.

| model | n | slope | ordinary_SE | HAC_SE | lag | r1 | r_lag | Ljung_Box_p |
|---|---|---|---|---|---|---|---|---|
| commercial | 72 | 0.76625 | 0.0768 | 0.11722 | 12 | 0.668 | 0.04098 | 3.1681e-27 |
| commercial_controls | 72 | 0.8221 | 0.07134 | 0.0846 | 12 | 0.43412 | -0.06195 | 2.6252e-15 |
| domestic | 72 | -0.47638 | 0.10509 | 0.10838 | 12 | 0.18947 | -0.47236 | 8.9809e-4 |
| domestic_controls | 72 | -0.37787 | 0.10115 | 0.09287 | 12 | 0.14278 | -0.40958 | 2.9731e-3 |
| gap | 72 | 1.24262 | 0.13728 | 0.20849 | 12 | 0.29284 | -0.24051 | 9.2972e-8 |
| gap_controls | 72 | 1.19997 | 0.14401 | 0.16965 | 12 | 0.33994 | -0.23661 | 2.0406e-9 |
| national | 44 | 0.6852 | 0.12761 | 0.19056 | 3 | 0.39937 | 0.58889 | 1.2704e-6 |
| early | 22 | 0.53215 | 0.14108 | 0.10957 | 3 | 0.19637 | 0.45701 | 9.8390e-2 |
| late | 22 | 0.66241 | 0.15383 | 0.1686 | 3 | -0.18846 | 0.20757 | 4.4079e-1 |

The monthly gap’s standard error increases from 0.137 to 0.209. The national slope’s rises from 0.128 to 0.191. Treating observations as independent would understate uncertainty in both cases.

A variance inflation factor (VIF) measures overlap between predictors. The maximum was 1.10 for the monthly controls and 1.04 for the annual lag and GDP design. The first and last forecast training samples were checked for each delay and horizon. The maximum was 16.25 for the older manufacturing lag in the first twelve-month fit with three months of delay. The latest manufacturing value also reached 13.70. Avoid interpreting their separate weights as independent economic effects. The maximum across final fits was 5.72. In the VIF table h denotes horizon, b delay, 60 January 2023 and 83 December 2024.

## National evidence · Q1, Q2 and Q5

For 1981–2024, a one percentage point difference in real GDP growth was associated with 0.685 percentage points of electricity growth. The early period ends in 2002 and the late period starts in 2003. R² describes the share of variation accounted for by the fitted line.

| sample | period | n | intercept | slope | R2 |
|---|---|---|---|---|---|
| all | full | 44 | 3.3973 | 0.6852 | 0.407 |
| all | early | 22 | 6.2062 | 0.5322 | 0.4157 |
| all | late | 22 | 1.6127 | 0.6624 | 0.4811 |
| no_pandemic | full | 41 | 4.1661 | 0.5838 | 0.2971 |
| no_pandemic | early | 22 | 6.2062 | 0.5322 | 0.4157 |
| no_pandemic | late | 19 | 4.1591 | 0.175 | 0.0276 |
| no_disputes | full | 32 | 3.8713 | 0.4528 | 0.3885 |
| no_disputes | early | 14 | 6.0223 | 0.3004 | 0.5458 |
| no_disputes | late | 18 | 1.715 | 0.685 | 0.5936 |

The later slope exceeds the earlier slope by 0.130 in the full sample. After dropping 2020–2022 the later slope falls to 0.175 and the difference becomes −0.357. Dropping transitions touching disputed years instead leaves a positive full-period slope of 0.453. These results support a positive historical association. Claims of a lasting strengthening depend on the chosen period.

Final energy intensity is final energy per unit of real output. E uses commodity accounts and S uses sector accounts. Both end in 2024. Changes and contributions below use thousand tonnes of oil equivalent, except the percentage column. The last three columns separate population, output per person and intensity using the additive logarithmic mean Divisia method.

| source | start | intensity_pct | change | population | output_pc | intensity |
|---|---|---|---|---|---|---|
| E | 1980 | 4.968 | 61475 | 24908.587 | 44332.956 | -7766.544 |
| E | 1997 | -15.034 | 41693 | 19035.8 | 33132.349 | -10475.149 |
| S | 1980 | 4.968 | 61475 | 24673.097 | 43764.955 | -6963.052 |
| S | 1997 | -15.034 | 41693 | 19032.793 | 33120.851 | -10460.645 |

Intensity rose 4.97% from 1980 but fell 15.03% from 1997. Starting dates matter. All annual contributions reconcile with observed changes in both sources. The cumulative intensity contribution can be negative even when endpoint intensity rises because yearly changes have different energy weights. Output per person contributed most in both accounts. These are accounting contributions, with technology and economic composition mixed together in intensity.

A separate recount of the published annual levels confirms one transition with rising output and falling use in each account. Rising use slower than output occurred 19 times by commodity and 20 by sector. Excluding disputed transitions without connecting years across gaps leaves 32 transitions in each, including one absolute and 14 relative cases.

## Regional comparison · Q8

Compare annual intensity in 1990 and 2023 with averages for 1990–1992 and 2021–2023. Energy means primary energy in kilograms of oil equivalent. Electricity uses kilowatt-hours. Both are per 1,000 constant 2021 international dollars at purchasing power parity. Slopes use total growth and real GDP over 33 changes. Absolute and relative count years of rising GDP with falling use or slower positive use growth respectively. Country codes identify Indonesia, Malaysia, the Philippines, Singapore, Thailand and Viet Nam in table order.

| country | use | first | last | change_pct | mean_end | mean_change_pct | slope | absolute | relative |
|---|---|---|---|---|---|---|---|---|---|
| IDN | energy | 94.7 | 71.401 | -24.603 | 71.676 | -23.016 | 0.327 | 3 | 19 |
| IDN | electricity | 32.971 | 106.609 | 223.341 | 101.142 | 194.121 | 0.48 | 0 | 6 |
| MYS | energy | 98.982 | 93.652 | -5.385 | 93.83 | -13.319 | 0.988 | 3 | 12 |
| MYS | electricity | 97.399 | 161.715 | 66.033 | 162.637 | 61.105 | 0.493 | 1 | 13 |
| PHL | energy | 94.821 | 58.879 | -37.906 | 59.234 | -40.218 | 0.497 | 5 | 17 |
| PHL | electricity | 78.929 | 93.414 | 18.352 | 94.322 | 20.073 | 0.658 | 2 | 16 |
| SGP | energy | 82.303 | 39.881 | -51.543 | 42.439 | -51.552 | 0.185 | 11 | 5 |
| SGP | electricity | 108.419 | 74.833 | -30.978 | 75.448 | -29.643 | 0.533 | 1 | 25 |
| THA | energy | 88.993 | 87.143 | -2.078 | 89.461 | 1.142 | 0.946 | 5 | 12 |
| THA | electricity | 84.241 | 139.63 | 65.75 | 136.777 | 55.252 | 0.962 | 2 | 7 |
| VNM | energy | 110.528 | 80.817 | -26.882 | 80.411 | -24.099 | 0.792 | 2 | 17 |
| VNM | electricity | 40.059 | 188.411 | 370.338 | 193.233 | 387.597 | 1.618 | 0 | 6 |

Malaysia ranked highest for primary energy intensity and second for electricity intensity both in 2023 and on the three-year end average. Its primary energy intensity was highest in 25 of 34 years. Its decline changes from 5.38% to 13.32% with averaging. Electricity intensity growth changes from 66.03% to 61.10%. Thailand’s primary energy change switches from −2.08% to +1.14%. All twelve slopes, endpoint intensities and decoupling counts agree with the published comparison at reported precision. Regional primary energy and national final energy measure different stages of energy use.

## Forecasts · Q6A, Q6B and Q7

The 20 annual predictions use training outcomes through two years before each target. Q6A deliberately uses actual future GDP. It reduced average absolute error by 18.67% in that hypothetical scenario. Q6B uses the previous autumn’s International Monetary Fund forecast and saved only 0.56%. Neither result passed the original adjusted threshold.

Monthly forecasts refit before each of 24 target months in 2023–2024. Electricity and manufacturing have assumed reporting delays of two or three months and temperature one month. Replacing future inputs with extreme values left features and training targets unchanged across 192 cases. Replaying the annual fits also left forecasts unchanged when unavailable data were corrupted, with actual GDP supplied separately only for Q6A. Forecast-time revisions may still affect historical records.

Positive gain means adding manufacturing to the calendar, temperature and electricity model reduced mean absolute error in gigawatt-hours. The final two columns compare a simple seasonal rule adjusted for annual growth with the combined model D. The artificial indicator count compares 20 random walks against actual manufacturing added to electricity history alone, a separate comparison.

| months | delay | model | gain | year23 | year24 | fake_as_good | growth_error | D_error |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 | ridge | -38.89 | -64.73 | -13.05 | 15 | 411.9 | 766.27 |
| 1 | 2 | forest | -8.34 | -21.91 | 5.23 | 9 | 411.9 | 746.7 |
| 1 | 3 | ridge | -82.41 | -100.4 | -64.41 | 15 | 482.91 | 910.15 |
| 1 | 3 | forest | 19.56 | 49.93 | -10.81 | 10 | 482.91 | 837.58 |
| 3 | 2 | ridge | -33.85 | 0.43 | -68.13 | 10 | 545.75 | 862.86 |
| 3 | 2 | forest | 85.67 | 64.13 | 107.22 | 5 | 545.75 | 796.96 |
| 3 | 3 | ridge | -83.79 | -3.23 | -164.34 | 13 | 624.6 | 1058.42 |
| 3 | 3 | forest | 37.41 | 62.16 | 12.66 | 7 | 624.6 | 862.66 |
| 6 | 2 | ridge | -82.78 | 254.62 | -420.19 | 19 | 759.75 | 1148.79 |
| 6 | 2 | forest | 164.91 | 283.59 | 46.24 | 3 | 759.75 | 1080.12 |
| 6 | 3 | ridge | -172.76 | 346.51 | -692.04 | 20 | 710.62 | 1689.02 |
| 6 | 3 | forest | 246.86 | 321.37 | 172.36 | 4 | 710.62 | 1178.6 |
| 12 | 2 | ridge | 310.8 | 510.52 | 111.08 | 11 | 889.23 | 945.35 |
| 12 | 2 | forest | 164.06 | 157.9 | 170.23 | 4 | 889.23 | 1414.35 |
| 12 | 3 | ridge | 254.34 | 219.66 | 289.01 | 13 | 1000.83 | 974.41 |
| 12 | 3 | forest | 294.49 | 340.55 | 248.44 | 2 | 1000.83 | 1395.43 |

The three-month random forest saved 85.67 gigawatt-hours at the primary delay and 37.41 at the longer delay. The primary gain appeared in both years. At six months the gain was 283.59 in 2023 and 46.24 in 2024. The simple growth rule led the real methods in seven of eight horizon and delay settings in Phase 09. Improvements within a model do not guarantee better forecasts than the simple rule.

The shared Diebold–Mariano tests compare paired absolute errors. Independent Holm calculations agreed for the original eight and exploratory fourteen slots separately. The only original rejection was the three-month forest improvement (adjusted p = 0.000285). The only extension rejection favoured the growth rule over combined ridge at one month (adjusted p = 0.00429). Two original twelve-month tests remain unavailable and reserve slots at one. Alternative delays and synthetic indicators are descriptive. Short overlapping test periods limit generalisation.

## Reproduction and audit trail

The first workflow stopped before estimation because the stored Phase 05 inputs were encrypted. The [successful workflow](../.github/workflows/phase10-audit.yml) rebuilt them from pinned sources and matched all 14 table hashes. It used the Phase 09 archive from run 50470015165. For later reproduction rebuild the [Phase 05 inputs](PREPARATION.md) in prepared and put the [Phase 09 output files](extension/RESULTS.md) in extension-data at the repository root. Use the workflow environment and run `python 04-energy-economy/audit/check.py` with a fresh audit-results directory. Hosted artifacts have limited retention. The committed tables retain the results.

The replay checked the five published Phase 07 file hashes, all 20 annual cases, all 768 real-input ridge predictions, 768 five-seed forest means and 64 fresh forest refits covering the first and last targets of each design. Intermediate forest estimates were checked against saved seed results. The audit reused the shared significance functions and feature builder, checked the combined design separately and independently verified the Holm arithmetic. A second calculation using published monthly levels matched all 72 aligned and shifted gaps within 0.000001. This is computational replication on existing data. No independent future test period has been evaluated.

I built this project with help from AI coding tools. Every number here comes from the project code or its cited data sources. The automated checks are documented in the linked run.
