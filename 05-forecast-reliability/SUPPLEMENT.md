# Stage A addendum • What changed between the two official releases?

**Decision.** Use the registered archive as the reference version. The January bulletin documents a superseded publication. Retain it in the registered sensitivity check so we can measure the consequence of using earlier figures. This addendum changes no hypotheses, settings, weights or validation boundaries.

## 1. Reconciliation

The Department of Statistics Malaysia (DOSM) published its [January 2026 bulletin on 30 March](https://www.dosm.gov.my/portal-main/release-content/monthly-statistical-bulletin-malaysia-jan2026) and its [February bulletin on 30 April](https://www.dosm.gov.my/portal-main/release-content/monthly-statistical-bulletin-malaysia-feb2026). Both contain Table 5.5. The [January issue](https://www.dosm.gov.my/uploads/release-content/file_20260329212420.pdf#page=106) differs from the downloaded series. The [February issue](https://www.dosm.gov.my/uploads/release-content/file_20260429172420.pdf#page=106) marks 2023 and 2024 as revised. The table notes that the latest available data were used.

For January 2023, local use changes from 12,725.8 to 13,054.9 gigawatt-hours (GWh). Private generation changes from 190.8 to 519.9 GWh. The updated entries agree with the archived downloads at one decimal place.

[Automated check](check_revision.py) • [Evidence log](https://github.com/hsfhmmni/uniten-projects/actions/runs/50724550173/job/156524241541)

| Fields compared against the archived Project 1 series | Matches, January 2023 through December 2024 |
|---|---:|
| Local consumption, commercial, domestic, exports, losses | 120/120 |
| Total supply, local, public and private generation, imports, distribution | 144/144 |

Each comparison allows 0.050001 GWh for the bulletin's rounding. These 264 values are different fields for 24 months, not 264 independent observations. The February publication resolves which version agrees with OpenDOSM. It does not identify what changed in private generation coverage, whether estimates were corrected, the exact update time of the downloadable file, or whether 2022 and 2023 share an accounting basis. Do not treat a revised figure as information every historical forecaster could have used.

## 2. Additional literature screening

[Public OpenAlex search](supplement_search.py) • [Search log](https://github.com/hsfhmmni/uniten-projects/actions/runs/50724550173/job/156524241541) • [49 distinct candidate links](openalex.txt)

Two ranked searches returned 50 records each. A title screen retained 51 hits with 49 distinct links. Two identifiers also appear in the earlier 40-candidate Crossref register. Search rankings can change. The counts describe retrieval, not full-text inclusion. Three useful leads checked against publication pages were:

- [Malaysian consumption and economic activity](https://www.econjournals.com/index.php/ijeep/article/view/2711) uses 1980–2014 data to study income and consumption. It is relevant economic background, with a different predictive question.
- [Japanese monthly demand](https://pmc.ncbi.nlm.nih.gov/articles/PMC5927419/) includes production, temperature and prices while modelling changes in conservation. This supports time-varying economic relationships without resolving which electricity forecast will be more reliable in Malaysia.
- [Adaptive stacking with external inputs](https://www.mdpi.com/2079-9292/15/21/5176) explicitly addresses the information available when forecasting and calibration from training data. The short-term regional task differs from our manufacturing comparison.

These sources narrow the contribution to a specific comparison. They do not establish novelty by absence. No authenticated Scopus or Web of Science screening has been completed. The [UNITEN Scopus guide](https://lib.uniten.edu.my/ulib/images/lib4/pdf/scopus.pdf#page=2) describes campus access. Current individual entitlements and any remote option remain unverified.

## 3. Historical release timing

[Release-date register](release_dates.tsv) • [Date checks](check_dates.py) • [Historical link spot checks](https://github.com/hsfhmmni/uniten-projects/actions/runs/50724687175/job/156524692009)

| DOSM publication | Reference months, inclusive | Dates | Days after month-end |
|---|---|---:|---:|
| Industrial Production Index (IPI) | January 2018–October 2026 | 106 | 36–44 |
| Monthly Statistical Bulletin (MSB) | November 2022–June 2026 | 44 | 55–62 |

Each row records a publication date and the source link. Dates were taken from individual release notices and DOSM's archives for [industrial production](https://www.dosm.gov.my/portal-main/release-archive/index-of-industrial-production-may2026) and [the bulletin](https://www.dosm.gov.my/portal-main/release-archive/monthly-statistical-bulletin-malaysia-june-2026). The slug of an archive page names one issue, while the index on that page lists other issues. Earlier IPI dates use individual notices such as [January 2018](https://www.dosm.gov.my/portal-main/release-content/index-of-industrial-production-malaysia-january-2018). All 23 overlapping dates obtained separately by [following previous issue links](publication_dates.py) agree. That crawl stopped early, including a timeout. It is optional and is not the source of the whole register. To reproduce the rest, read the dated listing or the release notice linked in each row. The offline check verifies continuity, timing arithmetic and uniqueness, not the continued availability of URLs.

Use the posted release over an advance calendar. For example, the [2022 schedule](https://www.dosm.gov.my/uploads/publications/20221005160837.pdf#page=6) anticipated 10 January and 8 February 2023 for the final two months of 2022. The actual notices show [11 January](https://www.dosm.gov.my/portal-main/release-content/index-of-industrial-production-malaysia-nov-2022) and [7 February](https://www.dosm.gov.my/portal-main/release-content/index-of-industrial-production-malaysia-dec-2022).

All 150 publications fall in the second following calendar month. This supports a month-end two-month delay scenario for those publications. It does not prove availability of each section, each electricity row or a particular downloadable data version by that date. The [OpenDOSM electricity catalogue](https://open.dosm.gov.my/data-catalogue/electricity_consumption) showed June 2026 data updated in October, while DOSM dates its June bulletin to August 2026. Keep the separate delayed scenarios and label replays as simulations.

## 4. What is still unavailable

- No matched 2015–17 monthly local consumption series or full history of first-release electricity values was established. The earlier annual observations cannot stand in for missing months. Only the data provider can resolve the remaining definition and historical version questions definitively. [Updated unsent enquiry](SOURCE_REQUEST.md).
- Public tables and search snippets can display later values. The 264 checks use 2023–24 only. No later error calculations or model comparisons were made. Retain the retrospective designation.
- No changes to [the registration](PREREGISTRATION.md) or the registered January stress test. A change in the analysis following this addendum would require an amendment.

## Later registration

The [R1 historical revision supplement](supplement/R1.md) concerns seven earlier editions. Keep the January and February 2026 audit above and the original source grid unchanged.
