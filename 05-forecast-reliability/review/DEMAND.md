# Can daily demand or original operator forecasts strengthen Project 5?

[Follow-up with verified dashboard exports and source evidence](COVERAGE.md) · [Supervisor proposal](../PROPOSAL.md)

Stage A feasibility review · 21 December 2026. Keep [v1.1](../METHOD_V1_1.md) intact. No competing forecasts were produced or scored. No dataset was added to the repository.

## Download verified

Coombes, Hunt and Bloomfield, [SASEA Electricity Demand Data v1](https://zenodo.org/records/17175212), Creative Commons Attribution 4.0 per repository metadata. The multi-country archive covers different periods by country. [Author documentation](https://github.com/C4ntasaur/sasea-demand) traces Malaysia to the [International Energy Agency tracker](https://www.iea.org/data-and-statistics/data-tools/real-time-electricity-tracker).

[Reproduction script](demand_metadata.py) · [Validation log](https://github.com/hsfhmmni/uniten-projects/actions/runs/50809444205/job/156803487751). The 15,176,981-byte archive matched the publisher's checksum. The two Malaysian files have identical date sets, 2,942 unique dates from 24 July 2017 through 17 August 2025. Only dates and schema were assessed beyond 2024.

| Period | Available days | Expected days | Missing dates |
|---|---:|---:|---|
| Partial 2017 | 160 | 161 | 8 August |
| 2018–2023 | 2,191 | 2,191 | None |
| 2024 | 362 | 366 | 23 February, 24 April, 28 July, 25 August |
| 2025 through 17 August | 229 | 229 | None within slice |

All 2,553 available 2018–24 values were finite and positive. The daily megawatt-hours (MWh) equalled the raw gigawatt figure times 24,000 within relative tolerance 0.000001. This is the conversion for a 24-hour average. The two files therefore share a measurement. Confirm upstream averaging, local day boundary, gap filling, grid coverage, losses and treatment of embedded generation before interpreting it as energy consumed. A country code alone cannot verify national coverage.

Of the 84 calendar months in 2018–24, 80 have complete daily coverage. For a future diagnostic, sum daily MWh and divide by 1,000 to obtain gigawatt-hours (GWh). Mark incomplete months unavailable. Never silently treat a missing day as zero. The gap-free run January 2018 through December 2023 is useful for weekday and holiday patterns. The partial 2017 adds just four complete earlier months. No historical first-release timestamps appear in the paired files.

## What the operators publish

| Source | Evidence | Remaining access question |
|---|---|---|
| [Single Buyer demand portal](https://www.singlebuyer.com.my/market/market-data/demand) | Peninsular current demand, half-hour current-day and day-ahead forecasts, hourly week-ahead forecasts and annual records | The page has date controls. Its static links provided no direct spreadsheet or archive of forecasts as issued. Historical depth and overwrite policy remain unverified. |
| [Single Buyer operations manual §4.1.2](https://www.singlebuyer.com.my/docs/default-source/source-file/operations-manual/sboperationsmanual2022.pdf#page=11) and [2024 guidelines](https://www.st.gov.my/eng/general/add_counter/957/download/read_count#page=63) | Document a three-month planning process. This is the closest horizon to our question. | Request target-month forecasts as issued, including cutoffs and matching actuals. The official deadline differs from the project's month-end origin. See the [worked example](INDUSTRY.md). |
| [Grid System Operator](https://www.gso.org.my/) and [Ember review](https://ember-energy.org/latest-insights/asia-data-transparency-report-2023/research-findings/) | Peninsular profiles and generation information | Automated access to the operator and the International Energy Agency tracker returned HTTP 403. Historical interval demand exports were not verified. Generation and peak power cannot substitute for energy consumed. |

## How this could help

1. A daily extension could distinguish weekday, holiday and weather variation from broad economic movements. Use manufacturing data only after actual release and account for repeated observations within release months and dependence between months. Thousands of days still contain at most 84 distinct monthly reference periods over 2018–24.
2. The most relevant benchmark would pair the original third-month forecast with its own Peninsular actuals. Recreate both study rules for that geography at the same information cutoff, using a new protocol. Compare errors on identical target periods. Measure revision sensitivity separately. If only half-hour mean power is available, integrate each interval as megawatts times 0.5 hours and require 48 matched intervals per full local day. Never sum instantaneous snapshots as energy without a documented integration rule.
3. Shorter horizons could support a separate operational study. A useful day-ahead model cannot by itself validate a three-month national consumption model. No source here establishes a guaranteed feedback delay for the [conditional interval](BOUND.md), resolves the dependence problem or changes the reserved evaluation.

## Proposed institutional request · draft only

[Single Buyer enquiry form](https://www.singlebuyer.com.my/contact-help/contact-us). Ask the supervisor about an introduction to the operational forecasting team and the Grid System Operator. No enquiry has been sent.

> We are studying whether publicly available manufacturing indicators help analysts decide when to adjust an electricity forecast for growth. Could your team confirm whether historical three-month-ahead load forecasts for Peninsular Malaysia are retained as issued? A small sample covering three issue dates and the corresponding actuals would help us assess feasibility before requesting a longer extract.
>
> Our preferred series is the original forecast for each month in the three-month schedule, with the forecast issue timestamp, data cutoff, target period, unit, revision identifier and matching first-published and final actual demand. If available, we would welcome records from 2018 onward and earlier history for warm-up. Aggregate system data is sufficient. We do not need customer or plant identifiers.
>
> Please clarify the treatment of system losses, embedded generation, imports and exports, time zone, interval boundaries, missing intervals and any changes to definitions. Is there a guaranteed publication deadline for the first actuals? Could you advise on academic access, whether derived results can be published and whether a data agreement is needed?

If monthly schedules are unavailable, ask for paired day-ahead and actual half-hour intervals for a **separate** operational study. An archived schedule of generation is only useful if the operator identifies a comparable demand field.
