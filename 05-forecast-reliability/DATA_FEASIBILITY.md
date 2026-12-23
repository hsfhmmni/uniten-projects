# Phase 03 • Can we test the question?

[Later checks of daily demand and operator forecasts](review/COVERAGE.md) support a possible regional extension. The national monthly target remains unchanged. See the [Stage B verification](stage_b/REPORT.md).

**Later evidence.** [The February 2026 bulletin resolves the numerical discrepancy](SUPPLEMENT.md). Its revised figures match the archived download. The original comparison below remains relevant to earlier releases. The reason for the revision is still unconfirmed.

**Original verdict.** The archived series is usable for a version-specific historical study. A definitive account of underlying economic changes or real-time forecasting performance requires more evidence. The two official sources disagree materially.

## Scope and checks

[Audit run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50720591603) • [Source checks](feasibility.py) • [Prior audit](https://github.com/hsfhmmni/uniten-projects/actions/runs/50719204606)

| Source | Calendar / units | Finding |
|---|---|---|
| [Department of Statistics Malaysia (DOSM) electricity](https://open.dosm.gov.my/data-catalogue/electricity_consumption) | January 2018–June 2026, 102 months. A million kilowatt-hours equals one gigawatt-hour (GWh). | Use local consumption. Commercial includes industrial and mining use. Domestic includes public lighting. Exports and losses are excluded. |
| [Industrial Production Index by section](https://open.dosm.gov.my/data-catalogue/ipi_1d) | January 2015–October 2026, 142 months. Section C, unadjusted index, base 2015 = 100. | Manufacturing only. The broader index includes electricity production, which would complicate interpretation. |
| [Project 1](../01-energy-dashboard/data/clean/electricity_consumption.csv) and [Project 2](../02-electricity-forecast/data/clean/monthly.csv) | January 2018–December 2024 | All 84 months agree within 0.000001. No missing calendar months, duplicate month keys, nonpositive or nonfinite target or indicator values. The two consumption components sum to local use. |
| [DOSM January 2026 bulletin, Table 5.5, PDF pages 106–107](https://www.dosm.gov.my/uploads/release-content/file_20260329212420.pdf#page=106) | Compare 24 dates in 2023–24 only, rounded to 0.1 GWh. [Released 30 March 2026](https://www.dosm.gov.my/portal-main/release-content/monthly-statistical-bulletin-malaysia-jan2026). | Different version of reported consumption. The two raw data downloads above matched the repository exactly at the audit date. This does not establish agreement with the bulletin. |

## The source discrepancy

OpenDOSM exceeds the bulletin by 319.38–335.86 GWh in every month compared. Summing monthly differences gives 3,895.89 GWh in 2023 and 4,003.03 GWh in 2024. Domestic consumption and public generation agree within published rounding. The local gap tracks the private generation gap to within 0.19 GWh. The commercial component accounts for nearly all of it. The bulletin's public and private figures fail to add to its own local generation figure by more than 0.2 GWh in 12 of 24 months. These observations cannot identify the correct version or the reason.

**Example.** January 2023 local use is 13,054.93 GWh in the archive and 12,725.8 GWh in the bulletin. Private generation is 519.94 and 190.8 GWh respectively. One possible explanation is different coverage of private generation. A revision or table error is also possible. Do not subtract a guessed adjustment or change Project 1.

### Exploratory sensitivity check added after the discrepancy appeared

Use only the previous two rules. For target month t, seasonal uses consumption at t−12. Growth multiplies this by the electricity ratio at t−3−b versus t−15−b, where b is the assumed reporting delay in months. Positive savings mean smaller mean absolute error with growth. Recalculate every affected date, including lagged inputs. Temporarily substitute the 24 bulletin observations in memory. This artificial join at January 2023 tests sensitivity. It is not a validated alternative history.

| Delay | Archived saving 2020–22 | Archived saving 2023–24 | Bulletin substitution 2023–24 | Correlation of savings with absolute manufacturing growth, archived / substitution, 60 targets |
|---:|---:|---:|---:|---:|
| 2 | −365.30 | +281.56 | +161.05 | −0.704 / −0.716 |
| 3 | −277.93 | +202.70 | +54.56 | −0.584 / −0.612 |
| 4 | −197.67 | +91.19 | −86.90 | −0.460 / −0.491 |

At two months, the 2023–24 seasonal and growth errors change from 827.30 and 545.75 to 674.19 and 513.13 GWh. The direction survives here, but the saving falls by about 43%. At four months even the direction depends on the source. As a boundary check, requiring every electricity input and target to lie within 2023–24 leaves only June–December 2024 at the two-month delay. Growth loses by about 231 GWh on the archived series and 243 GWh on the substitute. Seven months cannot establish a new regime.

The same-month manufacturing versus commercial growth correlation changes from +0.766 to +0.800 over all 72 comparisons. Excluding comparisons touching 2020–21 removes 2022 as well. For the 36 remaining months the estimates are −0.145 and +0.149. Both are weak. Do not infer a reliably negative relationship. These checks do not revise the original registered Project 4 findings.

## Time, exposure and validation

- A forecast origin is the date the forecast is issued. [June 2024 industrial production](https://www.dosm.gov.my/portal-main/release-content/index-of-industrial-production-june-2024) appeared on 9 August 2024. The January 2026 bulletin appeared in March. The OpenDOSM electricity snapshot covering June 2026 was updated in October. These examples do not reconstruct all first releases. Inputs and past forecast errors need separate availability dates. Label fixed delays as simulations.
- 84 historical months give 72 annual changes and 60 eligible three-month targets from 2020–24 for these delay scenarios. Only 24 targets are in 2023–24. Repeating the comparison across delays adds no independent target months.
- The raw files already contained all 18 additional months. Some later figures appeared incidentally in a public bulletin while checking dates. No later errors, model comparisons, fitting or signal selection were performed. Treat January–December 2025 as 12 retrospective targets and January–June 2026 as six provisional ones. No guarantee of blindness. DOSM flags six months of electricity and a year of index data for possible revisions.
- For January 2025 the three-month origin is October 2024. A two-month delay means August 2024 inputs. Training through December 2024 would leak future observations into that forecast. The first target whose origin is after December 2024 is April 2025. Only nine 2025 targets meet that condition. A rule chosen now is still retrospective for all these dates. A truly prospective test requires dated decisions and predictions recorded before future outcomes.
- No power guarantee follows from 18 months. Serial dependence, revisions, multiple horizons and the observed split limit inference. No practical error threshold has been supplied by a user of the forecasts.

## Older data and access

The [2011–21 grey-model study](https://doi.org/10.3389/fams.2026.1869492) supplies an incompatible candidate. The [overlap audit](https://github.com/hsfhmmni/uniten-projects/blob/4bfee3a5417940504e095fc45c3b2d09b3682018/readiness/REPORT.md) found all 48 overlapping observations higher, with mean absolute numerical gap 1,670.06. The [older DOSM table](https://www.dosm.gov.my/uploads/publications/20221018172104.pdf#page=73) agrees in eight checked 2020 months, but its 2019 annual value differs from the current monthly sum. Do not interpolate annual totals or splice versions.

The earliest useful joint start with the verified index is January 2015. An additional 36 matched months would bring coverage to 138. No verified continuous 2015–17 backfill was found. [DOSM's official request route](https://www.dosm.gov.my/portal-main/article/data-request) is eStatistik. A request is drafted in [SOURCE_REQUEST.md](SOURCE_REQUEST.md). None has been sent. No raw file was modified.

## Additional historical coverage

[Seven older bulletins](LIMITS.md) cover January 2020 through July 2022 with repeated months. The [R1 supplement](supplement/R1.md) used each edition separately in the [historical comparison](results_c/REPORT.md). These copies do not establish first publication dates or extend the continuous development series.
