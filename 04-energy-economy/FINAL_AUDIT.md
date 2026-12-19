# Project 4 · Pre-merge audit

19 December 2026 · Branch `codex/04-energy-economy` · [Phase 12 baseline](https://github.com/hsfhmmni/uniten-projects/commit/c929a9817cbfe0b7f03160bfc71876289e9ee66c)

**The saved results reproduce at reporting precision.** No registered rule, historical input or research estimate changed. This is a fresh computational replay with separate arithmetic checks by the same coding assistant. The same data and some of the same code are used. No external referee or Claude review took place.

## Evidence

| Check | Outcome |
|---|---|
| [Fresh research build](https://github.com/hsfhmmni/uniten-projects/actions/runs/50494251172) | Clean Python 3.13 environment, package integrity, frozen settings and upstream data comparison, all 14 table fingerprints, calendar and publication checks, national analysis, regional analysis and registered forecasting. All 984 rows in 21 association and five forecast tables matched. Nine shared framework tests passed. |
| [Four fresh model runs](https://github.com/hsfhmmni/uniten-projects/actions/runs/50494172729) | Refit all monthly horizons, including synthetic indicators, at both delays. All paired registered predictions and future-input masking checks passed. |
| [Scoring and robustness](https://github.com/hsfhmmni/uniten-projects/actions/runs/50494633047) | Matched all 12 annual summaries, 14 extension comparisons, 96 monthly score rows and 16 artificial-indicator summaries. Rebuilt the 14 audit tables with 500 rows. |
| [Independent headline and site checks](https://github.com/hsfhmmni/uniten-projects/actions/runs/50495059063) | Four standard-library tests checked the two main samples, rolling windows, annual regressions, accounting identities, regional ranks, annual forecast gains and both Holm families. Local references and full commit identifiers were checked across 17 existing documents. |
| [Browser and accessibility rerun](https://github.com/hsfhmmni/uniten-projects/actions/runs/50494916034) | Corrected pinned environment passed the headline tests, site routes, touch controls, keyboard checks, automated accessibility scans, offline operation, export and print checks. |
| [Briefing build](https://github.com/hsfhmmni/uniten-projects/actions/runs/50493592939) | Existing Phase 12 evidence for the nine slides and single-page handout. The underlying research numbers were checked again. No new presentation was required. |

The combined table check covers 1,622 rows in 44 tables. Rows overlap across reports. They are not independent observations. [Comparison code](tests/compare_published.py) checks labels, shape and numerical agreement within rounding tolerance. The extension is compared at each table’s displayed precision. The [headline tests](tests/test_headlines.py) use standard-library calculations on published inputs. All 408 regional intensity values also agreed between the two dashboards to six decimals. The regional output and per-person summary agreed to two decimals.

The archived and rerun forecast files each contain four sets of 48 rows and 176 fields. One-, three- and six-month values matched exactly. At twelve months, 135 fields differed by at most 1.82 × 10⁻¹², well below the 0.000001 model tolerance. The files are not byte-identical. The small discrepancies do not change any reported decision.

## Research decisions

1. **Monthly comparison.** The difference between the two signed correlations is 1.243 from unrounded data. The approximate registered 95% interval is 1.000–1.437. The gap drops to 0.049 outside comparisons touching 2020 or 2021. The remaining commercial coefficient is negative. Do not describe an ordinary-year positive link as established. All rolling windows still include affected comparisons.
2. **National record.** The full electricity growth slope is 0.685. The later slope changes from 0.662 to 0.175 without 2020–2022. Final energy intensity rose 4.97% since 1980 and fell 15.03% since 1997. Output per person contributed most in both accounts. The decomposition is accounting, not a causal estimate.
3. **Regional comparison.** Malaysia ranked highest in primary energy per unit of comparable output and second in electricity intensity in 2023 among six countries. Three-year end averages preserve those ranks. Domestic final energy and international primary energy have different boundaries. A rank is not an efficiency score.
4. **Annual forecasts.** Realised future gross domestic product (GDP) produced an 18.67% retrospective reduction in error. The previous autumn’s published forecast produced 0.56%. Neither passed the original adjusted threshold. Revised history prevents a real-time claim.
5. **Monthly forecasts.** The three-month forest gain of 85.67 gigawatt-hours, or 9.71%, is against the paired forest at the primary delay. Its adjusted p-value is 0.000285. The later growth rule had lower error in seven of eight settings. Its only adjusted win in the separate extension family was against combined ridge at one month. There was no formal twelve-month test.

The [original settings](https://github.com/hsfhmmni/uniten-projects/blob/fc3528a1bee2beb3ee01b1f14365e7b29787b948/04-energy-economy/settings.json) and [registration guide](PREREGISTRATION.md) agree on the primary contrast, periods, exclusions, paired block lengths and eight secondary slots. The two unavailable slots are retained in adjustment. The regional additions, six-month and artificial forecasts, fourteen exploratory comparisons, later audit and dashboard selections remain separately labelled. Earlier results were known before registration. No evidence of a changed primary outcome was found.

## Citation and source review

* The [data card](DATA_CARD.md), [preparation record](PREPARATION.md) and [manifest](validation/phase5-manifest.json) identify the four external downloads. Rebuilt files matched the pinned sources. All 20 autumn edition references from 2004–2023 were checked against International Monetary Fund records. For example, the [2010 briefing](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr101006) and [2013 briefing](https://www.imf.org/en/News/Articles/2015/09/28/04/54/tr100813) document October releases. This establishes edition timing, not a timestamp for every workbook revision.
* The national [handbook, page 55](https://www.st.gov.my/sites/default/files/2026-02/Malaysia_Energy_Statistics_Handbook_2023.pdf#page=55) gives the combined 1996 residential and commercial figure and total of 23,786. The reason for disagreement between accounts remains unresolved. The [2012 balance](https://www.st.gov.my/contents/publications/statistics_electricity/National%20Energy%20Balance%202012.pdf#page=9) documents fishery inclusion. The [2022 balance](https://www.st.gov.my/contents/files/download/111/National_Energy_Balance_2022.pdf#page=11) discusses commercial recovery. These records do not identify a lockdown effect.
* The five World Bank definitions were compared with the indicator catalogue, including the [primary energy definition](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/EG.USE.PCAP.KG.OE). The weather attribution distinguishes the Open-Meteo interface from the ERA5 reanalysis. The [literature review](LITERATURE_REVIEW.md) uses twelve linked research and institutional references. The audit checked the stated scope against publisher records, abstracts, public reports or indexed bibliographic evidence where direct retrieval failed. Some full texts and direct links were unavailable. This is not a full-text systematic review or a guarantee of permanent link availability.

## Defects, unsuccessful checks and fixes

* The first pinned browser setup could not install dependencies on the latest Linux image. Ubuntu 24.04 allowed installation but the older WebKit build failed to open the local redirect. Pinning Playwright 1.66.1 resolved both failures in the clean rerun.
* The regional chart legend had a 4.41 to 1 contrast ratio against white. Changing one colour from #537d99 to #406985 raised it to 5.87 to 1. No chart data changed. Both tested views returned zero automated axe-core violations for the selected accessibility rules.
* The original extension reproduction example reused a directory that must be fresh. [Corrected commands](DETAILS.md#reproducing-the-outputs) isolate each horizon. The fishery source now links to the verified copy.
* Earlier input download, encryption and numerical portability failures remain documented in [preparation](PREPARATION.md), [the research record](DETAILS.md) and [robustness](ROBUSTNESS.md). The one-month manufacturing models failed to improve primary accuracy. Several economic gains were unstable between years. Artificial controls sometimes matched real indicators. These outcomes remain visible.

## Publication boundary and outstanding work

[Pull request 2](https://github.com/hsfhmmni/uniten-projects/pull/2) had already merged the earlier dashboard snapshot into [main](https://github.com/hsfhmmni/uniten-projects/commit/434ec6a621b23f718e7ef73c6378edde1c4959ac) before this audit. The live redirect, both HTML dashboards, texture script, stylesheet and font returned HTTP 200 and matched that snapshot. The regional legend fix is on this branch only. No deployment or merge was made by this audit.

The [browser checks](tests/premerge_browser.py) used a local copy of the Pages subpath, Firefox desktop and Chromium Pixel 7 and WebKit iPhone 13 emulation. The offline test covered widths of 320, 375, 430, 768 and 1,440 pixels in Chromium and WebKit. Automated checks cannot certify accessibility. Physical phones, a manual screen-reader session and a separate human or Claude review are unverified. No external device service was connected. Recheck the live site after any authorised publication.

The audit workflows reference fixed run identifiers for archived comparison files. Those downloads expire. For later reproduction use the source commands in [DETAILS.md](DETAILS.md), regenerate the forecast files and compare with the committed tables. Never silently substitute a revised input.

I built this project with help from AI coding tools. Every number here comes from the project code or its cited data sources. The automated checks are documented in the linked runs.
