# When does recent growth help predict Malaysian electricity use?

## Decision

The evidence supports a historical problem and a testable question. It does not show that manufacturing can solve it. No new model has been fitted. No post-2024 outcomes have been scored. Leave the existing registered Project 4 results intact.

**Question for review.** When predicting Malaysia's monthly local electricity consumption three months ahead, does the latest published magnitude of manufacturing growth help identify when to trust recent electricity growth, after allowing for electricity history and past forecast errors?

## What we verified

[Scope recorded before the additional checks](https://github.com/hsfhmmni/uniten-projects/commit/fc5647121877f599fed219282fc2b14ccf83c7cb) after the initial findings were known. [Final historical audit](https://github.com/hsfhmmni/uniten-projects/actions/runs/50719204606). [Audit script](check.py). The split comparisons, circular resampling, trimming and partial correlations are additional exploratory checks. A first pass used 20 instead of 0.20 for a fractional change. The corrected check asserts that four observations are excluded.

A seasonal forecast uses the corresponding month a year earlier. The growth rule multiplies it by the latest observable annual electricity ratio. Compare their absolute errors for the same target month. Positive savings favour growth. All figures below are in gigawatt-hours (GWh) unless marked otherwise.

| Assumed delay | Mean saving 2020–22 | Mean saving 2023–24 | Correlation of savings with absolute manufacturing growth | After accounting for absolute electricity growth |
|---|---:|---:|---:|---:|
| 2 months | −365.3 | +281.6 | −0.704 | −0.535 |
| 3 months | −277.9 | +202.7 | −0.584 | −0.355 |
| 4 months | −197.7 | +91.2 | −0.460 | −0.216 |

- At two months' delay, the latest growth rate is five months older than the target. The error reversal survives removing each year in turn, the largest absolute error difference, or the three largest differences per period (−173.5 and +266.5). Omitting January 2023 and its annual comparison in January 2024 leaves +326.2 in the later period. This cannot rule out a lasting reporting change.
- Split after 2020, 2021, 2022 or 2023 and the respective early/late savings are −440/−23, −427/+107, −365/+282 and −175/+166. There is no uniquely established break date.
- Removing each year in turn leaves correlations from −0.749 to −0.660 at two months. Excluding the four manufacturing changes of at least 20% in magnitude leaves −0.596. With manufacturing delayed two months and electricity four months the full-period association falls to −0.285.
- The full-period partial correlation hides period differences. With a two-month delay, the earlier estimate is −0.060 and the later one −0.598. An association with an error difference does not establish that the signal can improve forecasts. The two forecasts also share their seasonal base.
- Uncertainty is material. With 10,000 resamples of consecutive six-month blocks, the middle 95% of savings are roughly [−670, +4] and [+83, +776]. Allow blocks to wrap around each period and they become [−685, −43] and [−168, +717]. Twelve-month circular blocks give [−539, −194] and [−126, +689]. Ordinary blocks underweight the endpoints. Circular blocks create artificial joins. These short samples give sensitive descriptive ranges, not a test of a structural break.

## Source and holdout audit

[Official monthly electricity](https://open.dosm.gov.my/data-catalogue/electricity_consumption) covers January 2018 through June 2026 (102 months). [Industrial Production Index by section](https://open.dosm.gov.my/data-catalogue/ipi_1d) covers January 2015 through October 2026 (142 months). Use section C, unadjusted index and absolute series. Local consumption excludes exports and losses. Its two components include mining and public lighting respectively. This is neither grid peak load nor factory-only consumption.

The downloaded files matched both repository raw files byte for byte. No missing months, duplicate target dates, nonpositive values, component imbalances above 0.000001 GWh or revisions above that numerical tolerance in the 84 archived months were found. See the run for file fingerprints. A file timestamp cannot reconstruct all release dates.

| Dates | Use |
|---|---|
| 2018–24 | Already explored. Only 60 eligible targets for this three-month comparison. |
| 2025 | 12 candidate retrospective targets outside the electricity provider's six-month provisional window. |
| January–June 2026 | Six provisional electricity targets. Preserve separately and recheck later. |
| Future forecast origins after registration | Only genuine prospective test. Archive first releases and revised scores separately. |

The raw snapshots already include the 18 later months. Prior processing was bounded at 2024. No guarantee of complete blindness is possible. Manufacturing can be revised over the most recent year. At the two-month delay a June 2026 target uses January 2026 manufacturing. Later inputs are therefore revision-sensitive. The first 2025 forecasts also originate in 2024. Freeze every choice before testing, enforce as-of cutoffs and distinguish first available data from revised simulations.

## Earlier records

[Table 4 of the Malaysian grey-model paper](https://www.frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2026.1869492/full) gives 48 actual monthly entries in 2018–21. Matching by calendar month against the project's local series gives 48 higher entries and a mean absolute numerical gap of 1,670.06. No simple rounding explanation works. Do not splice these records or infer the series identity from the title.

[Department of Statistics Malaysia, Table 5.5](https://www.dosm.gov.my/uploads/publications/20221018172104.pdf#page=73) distinguishes local electricity from exports and losses. January–August 2020 local totals match our series to one decimal place. However, the printed 2019 annual figure is 151,607.6 versus 149,754.4 from summing today's monthly data. Earlier annual totals cannot replace missing months. Request month-level 2015–17 figures, release dates, revisions and a concordance covering at least 2018–20 before any backfill. A 2015 start is the earliest currently supported by the verified manufacturing series.

## What previous studies already cover

[Crossref search](search.py) and [search run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50719295740) on 21 December 2026. Four ranked searches of 100 records each yielded 348 unique digital object identifiers. Title rules flagged 8 Malaysian and 32 related candidates. [Candidate identifiers](candidates.tsv) are a screening record, not a list of included studies. The search was supplemented by targeted journal, university and agency searches. Metadata can miss studies that only mention Malaysia or the predictor in the body. No exhaustive Scopus or Web of Science screening or independent second reviewer.

| Prior work | Already established | Distinction for the proposed question |
|---|---|---|
| [Conditional predictive ability](https://economia.uc3m.es/jgonzalo/teaching/PhdTimeSeries/GiacominiWhite.pdf) and [feature-based averaging](https://www.monash.edu/business/ebs/research/publications/ebs/wp19-2018.pdf) | Selecting and weighting methods using available information | The contribution would be an empirical Malaysian test, not a new general principle. |
| [Online electricity demand combination](https://doi.org/10.1016/j.epsr.2017.03.016) and [dynamic monthly combination](https://www.mdpi.com/2071-1050/11/5/1272) | Forecast combination in abnormal conditions and adaptive monthly demand forecasts | Neither establishes incremental value for a delayed Malaysian manufacturing signal. |
| [Malaysian concept drift study](https://www.sciencedirect.com/science/article/pii/S2352484724006176) | Adaptive electricity forecasting in Malaysia | Broad claims of first use in Malaysia are untenable. |
| [Malaysian Box–Jenkins study](https://journals.utm.my/jurnalteknologi/article/view/21867) and [grey models](https://www.frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2026.1869492/full) | Weekly peak demand and monthly consumption respectively | Different outcome or comparator. |
| [Manufacturing and electricity in Malaysia](https://www.frontiersin.org/journals/energy-research/articles/10.3389/fenrg.2015.00018/full) | Sectoral economic relationships | Whether published manufacturing data warn of future relative forecast errors remains open. |

**Gap supported within the reviewed sources.** We found no direct match combining Malaysian monthly local consumption, three-month-ahead relative error of seasonal versus growth adjustment, published manufacturing growth, separate reporting delays, and an electricity-only adaptive control. This is a narrow application question. Verify the scope against institutional indexes before any claim of priority.

## Workplan for a decision, pending approval

1. Ask the supervisor to assess the question and acceptable error reduction. Request historical releases and metadata from the Department of Statistics Malaysia if wider coverage is necessary. No request has been sent.
2. Before opening new outcomes, lock one horizon, target definition, candidate signal, benchmark set, release calendar and evaluation rule. Use no training label whose release is later than its forecast origin. If the actual release history cannot be recovered, label this a delay simulation. Freeze the files by hash.
3. After authorisation, score the historical extension once. Separate provisional outcomes and report performance against seasonal, growth, equal averaging and electricity-only adaptation. Report absolute and large misses, year sensitivity and uncertainty. Do not tune on those scores.
4. Register prospective predictions before outcomes arrive. Archive timestamps, data versions and errors. Determine the necessary sample from a meaningful improvement and dependent errors before claiming superiority. Stop or narrow the claim if the economic indicator adds nothing. No proposed solution has been tested.

I built this project with help from AI coding tools. Every number here comes from the project code or its cited data sources.
