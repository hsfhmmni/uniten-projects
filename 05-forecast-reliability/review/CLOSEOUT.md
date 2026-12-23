# Stage A closeout · 22 December 2026

**Decision:** Close the public research review under [method v1.1](../METHOD_V1_1.md). Phase 05 was paused at this checkpoint. No new forecasts, scoring, tuning or changes to the research rules.

**Research question.** For a Malaysian analyst forecasting three months ahead, does the latest published change in manufacturing output help decide how much recent electricity growth to carry forward, beyond the information in electricity movements and observable past forecast errors?

The screened reports establish precedents for economic inputs, adaptive weighting, regional electricity forecasting and monthly Malaysian comparisons. None of the 16 reports in this synthesis established the complete comparison above with publication delays and data revisions. This is a provisional empirical gap. Inaccessible reports, title filtering, unpublished operator work or unindexed local research could change it.

## What matters for the study

1. **A change in weights can help even if manufacturing adds nothing.** [Malaysian and Thai weighted forecasts](https://doi.org/10.11591/ijece.v15i6.pp5854-5862) and [Sichuan inverse-error weights](https://doi.org/10.3390/su11051272) rule out claiming a first adaptive combination. Compare M with E and examine the neutral control that reduces electricity's influence without introducing manufacturing. If the neutral control performs similarly, the economic interpretation weakens.
2. **Economic activity can enter the prediction in different ways.** [China](https://doi.org/10.3390/su10093282), [South Korea](https://doi.org/10.3390/en17235860) and [Brazil](https://doi.org/10.3390/app14135846) motivate external predictors. Project 5 asks whether the size of manufacturing growth should affect trust in a growth adjustment. A poor result for this rule would leave other uses of industrial data open.
3. **Fixed weights deserve a fair test.** [Hourly evidence](https://doi.org/10.3390/en19246048) links performance to the estimation window and the relative accuracy of component models. The [UK comparison](https://doi.org/10.5547/01956574.39.si1.mbar) also uses multiple weighting schemes. Report the simple average even if an adaptive rule wins. Do not transfer effect sizes across horizons.
4. **Do not count similar datasets as independent validation.** [Malaysian monthly research](https://doi.org/10.30880/ekst.2026.06.01.061) overlaps the project series. Weekly peak power, regional load and national monthly consumption answer different questions. [Single Buyer timestamps](COVERAGE.md) still cannot establish original issuance.
5. **The literature does not resolve local forecast uncertainty.** Calendar effects, persistent growth, revisions and a small number of comparable months remain credible competing explanations. Keep the [descriptive inference decision](INFERENCE.md). A forecast win cannot establish causality or monetary savings.

## Screening flow

Adapted from the [PRISMA 2020 flow diagram](https://www.prisma-statement.org/prisma-2020-flow-diagram), the reporting framework for systematic reviews. This is a structured public evidence review. It counts reports, with no assumption that each report uses independent data. The diagram starts at the previous shortlist. Earlier raw searches are documented in [the earlier review](PRIOR_ART.md) and [second screen](SECOND_SCREEN.md).

```mermaid
flowchart TB
 A["77 prior records + 368 keyword hits<br/>213 references + 267 citing hits<br/>2 alternative publication records"] --> B["927 record occurrences"]
 B --> C["896 distinct identifier records screened"]
 B --> X["31 repeated occurrences removed"]
 C --> D["65 reports sought"]
 C --> Y["831 screened out<br/>41 prior + 785 outside filter + 5 wrong target"]
 D --> E["25 full reports assessed"]
 D --> Z["40 without a verified matching full text"]
 E --> F["16 reports in narrative synthesis"]
 E --> G["9 excluded after reading<br/>4 restricted populations, 2 peaks,<br/>3 other scope mismatches"]
```

**Text equivalent.** 927 occurrences → 896 identifiers → 65 sought → 25 assessed → 16 retained. [All decisions and source tags](public_ledger.tsv). The 40 unresolved reports remain candidates. This includes the Malaysian Holt–Winters comparison (72), the Ukraine study (75) and a possible preprint with a different title (647). No abstract-only report contributes to the 16.

## Search and selection

[Search code](public_search.py) · [Frozen search log with titles and identifiers](https://github.com/hsfhmmni/uniten-projects/actions/runs/50990398618/job/157419350441) · [Previous 77 decisions](second_screen.tsv)

- OpenAlex supplied four ranked searches in English and Malay (Q0–Q3, first 100 per query, 100/100/100/68 returned). We followed one generation of outgoing references (B) and incoming citations (F). The six starting papers cover economic inputs, adaptive weights, Malaysian comparators, weekly peaks and a neural ensemble. The largest returned set was below the 500-per-direction cap. The service returned fewer records than some displayed counts. Only returned identifiers enter the ledger.
- Of 34 identifier lookup responses labelled old, 32 matched prior identifiers. Two returned different publication identifiers (78 and 79), possibly linked to earlier versions (64 and 66). We screened them as separate records and made no claim of distinct studies. Normalise digital object identifiers to lowercase and use OpenAlex work identifiers for missing identifiers or matches to earlier OpenAlex-only records. No fuzzy title merging.
- Keep all 36 prior high-priority records and both alternative versions. For other new records, use a case-insensitive title filter on the logged titles (up to 220 characters). Require one match in each row below. Remove cooling load, reverse prediction and price targets (380, 561, 661, 686, 776). This yields 27 further retrieval candidates. English title terms can miss Malay papers. Search and screening rules for this update were documented during review, without preregistration.
- Follow direct open links, publisher and repository copies, and title searches where needed. Web discovery included public results targeting Semantic Scholar, CORE, the Directory of Open Access Journals, Malaysian journal portals and IEEE Xplore. These were supplementary discovery or retrieval checks, without independent database counts. No authenticated Scopus or Web of Science search was available. The counts are limited to the defined public candidate pool.
- Screen methods, target, period and evaluation sections in accessible articles. Retain national or regional Malaysian monthly comparisons, Malaysian macroeconomic or combination precedents, and transferable economic-input or weighting studies. Unverified matches, redirects, abstract pages and restricted copies remain unresolved. This is AI-assisted screening. Only the earlier shortlist had a second AI title pass. Human duplicate screening, independent quality appraisal and supervisor approval remain outstanding. No pooled effects or formal risk-of-bias scores were calculated.

| Title concept | Substring alternatives |
|---|---|
| Task | forecast, predict |
| Target | electric, load, power demand, energy demand |
| Context | malay, peninsul, economic, industr, manufactur, model selection, combination, monthly, vintage, GDP, relative accuracy, combin followed by forecast, regime |

### Citation checks by starting paper

| Tag | Starting report | References returned | Citing records returned |
|---|---|---:|---:|
| 0 | [Monthly Load Forecasting Based on Economic Da…](https://doi.org/10.3390/su10093282) | 40 | 19 |
| 1 | [Decomposition-Based Dynamic Adaptive Combinat…](https://doi.org/10.3390/su11051272) | 30 | 15 |
| 2 | [A Comparative Study of Forecasting Electricit…](https://doi.org/10.3390/math10081329) | 56 | 79 |
| 3 | [Improving electrical load forecasting by inte…](https://doi.org/10.11591/ijece.v15i6.pp5854-5862) | 25 | 1 |
| 4 | [Forecasting of Electricity Demand in Malaysia…](https://doi.org/10.11113/matematika.v39.n3.1512) | 11 | 7 |
| 5 | [Stacking integration algorithm based on CNN-B…](https://doi.org/10.1016/j.egyr.2024.08.078) | 51 | 146 |

For example, tracing citations from report 8 located the South Korean industrial proxy study (86). Following the bibliography of report 17 located a daily Malaysian study (288), excluded after checking its target. A starting paper can supply citation links even when its full text is unavailable.

## Full-text decisions

Numbers match the ledger. Links identify the report. Publisher access may vary.

| Report | Evidence and transfer limits |
|---|---|
| [5](https://econjournals.com/index.php/ijeep/article/download/2711/1963/8384) | Malaysia, 1980–2014. Economic activity and electricity enter an error-correction framework. Forecast diagnostics differ from a forward comparison of growth weights. |
| [8](https://doi.org/10.3390/su10093282) | Chinese monthly load. Section 3 uses earlier economic and weather inputs at six months. Lagging predictors has precedent. Actual historical releases still matter. |
| [9](https://doi.org/10.3390/su11051272) | Sichuan industry series. Inverse forecast errors affect weights. Industry-specific performance varied. Our distinguishing question is the added manufacturing signal. |
| [14](https://doi.org/10.3389/fenrg.2021.792358) | Chinese monthly consumption. Component forecasts after seasonal and trend decomposition illustrate another route to combining predictions. |
| [15](https://doi.org/10.1016/j.energy.2021.123060) | Algerian customers. Section 3.2 combines neural forecasts for next-month consumption. Different unit and decision horizon. |
| [17](https://doi.org/10.3390/math10081329) | Seven economies including Malaysia. Section 3 and Table 7 compare forecasting methods using 2007–16 monthly series. Monthly benchmarking is established. |
| [31](https://doi.org/10.11591/ijece.v15i6.pp5854-5862) | Malaysia and Thailand. Bee-colony optimisation of forecasting weights and a 2021 test period. Reported 2011–21 dates imply 132 months, inconsistent with 144 stated. Do not reuse the count. |
| [34](https://doi.org/10.3389/fams.2026.1869492) | Malaysia, 2011–21. Seasonal grey-model variants compete on monthly consumption. Allow for seasonality before attributing gains to economic information. |
| [36](https://doi.org/10.17654/0972361726051) | Peninsular Malaysia, 2011–22, and Thailand. Hybrid decomposition models compare monthly energy. The regional boundary matters. |
| [37](https://doi.org/10.30880/ekst.2026.06.01.061) | Official Malaysian monthly series, January 2018 to May 2025. Optimisation and seasonal forecasting overlap our data. The paper cannot supply an independent test sample. |
| [78](https://doi.org/10.3390/en17215304) | Short-term electricity forecasting. Error-based weighting combines neural models. Past-error weighting is already established. |
| [86](https://doi.org/10.3390/en17235860) | South Korean monthly regression. Factory registrations, weather and working days help represent activity. Factory counts differ from monthly output and enter the forecast directly. |
| [555](https://doi.org/10.11113/ijbes.v12.n1.1254) | Malaysian annual consumption. Stacked regression on limited data provides local ensemble precedent. Annual observations cannot validate monthly timing. |
| [639](https://doi.org/10.5547/01956574.39.si1.mbar) | United Kingdom. Six weighting schemes cover multiple energy sources, including a simple average. Keep a fixed-weight comparator. |
| [653](https://doi.org/10.3390/en19246048) | Hourly load, including southern Poland. Combining regression depends on estimation history and differences in component accuracy. A simple mean is a serious benchmark. |
| [706](https://doi.org/10.3390/app14135846) | Brazilian monthly energy demand. Economic, industrial and weather inputs are compared across training windows and models. External predictors and weighting decisions are separate tests. |

### Excluded after full-text screening

| Report | Primary reason |
|---|---|
| [10](https://doi.org/10.14419/ijet.v7i4.30.22124) | Campus consumption at Universiti Tun Hussein Onn Malaysia. Institutional target. |
| [16](https://doi.org/10.12688/f1000research.74877.1) | Residential sector only. Long-term household smoothing. |
| [22](https://doi.org/10.11113/matematika.v39.n3.1512) | Weekly maximum load in megawatts. Peak target. |
| [27](https://doi.org/10.2478/amns-2024-3142) | Manufacturing customers are the consumption target. No grid-level manufacturing signal contrast. |
| [59](https://doi.org/10.11113/jurnalteknologi.v87.21867) | Weekly Malaysian peak power. Different target and time scale. |
| [76](https://doi.org/10.38032/jea.2023.03.002) | Rajshahi city planning with weather variables. No comparable monthly weighting decision. |
| [237](https://doi.org/10.17694/bajece.1763936) | Czech consumption modelling. No matched regional or economic weighting contrast identified. |
| [288](https://doi.org/10.1016/j.asoc.2014.11.043) | Daily Malaysian fuzzy load forecasting. No monthly economic or weighting contrast identified. |
| [442](https://doi.org/10.1371/journal.pone.0329630) | Industrial load architecture. Sector load is the outcome rather than an economy-wide weighting signal. |

Restricted populations comprise 10, 16, 27 and 442. Weekly peaks comprise 22 and 59. Other mismatches comprise 76, 237 and 288.

## Handover

The registered scope remains a national descriptive comparison. Supervisor feedback, a meaningful improvement threshold, institutional database coverage and operator access are unresolved. These limitations should accompany any manuscript. If the scope changes, record the change before evaluating outcomes. Subsequently, [Stage B](../stage_b/REPORT.md) versioned and isolated the data. The reserved evaluation stays locked.
