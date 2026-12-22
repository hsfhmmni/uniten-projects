# Which grid does the daily series describe?

Follow-up on 21 December 2026 · [Initial archive checks](DEMAND.md) · [Proposal with references](../Proposal.pdf)

**Use the series only as a candidate Peninsular demand indicator.** The evidence points to that grid. There is no verified national coverage or assurance that the series matches electricity sold to final customers.

## Evidence chain

1. [Coombes and colleagues, preprint, Table 1](https://essd.copernicus.org/preprints/essd-2026-76/essd-2026-76.pdf#page=5) attribute Malaysia to the Grid System Operator via the International Energy Agency (IEA). They specify a daily series and UTC+08:00. This is the authors' account of their source.
2. The [Grid System Operator](https://www.gso.org.my/) describes its public profiles as Peninsular. [Single Buyer](https://www.singlebuyer.com.my/market/market-data/demand) independently identifies that operator as the current-demand source for the same system. Inclusion of Sabah and Sarawak is unsupported.
3. The [IEA country list](https://api.iea.org/rte/list/countries?type=demand) and [archive metadata](https://zenodo.org/records/17175212) label the data Malaysia. Neither identifies all grid components. The Malaysian raw metadata even gives a Nepal filename inside the record. The actual Malaysian CSV has the correct MYS filename. A national code or bounding box does not settle the physical boundary.
4. The authors' [section 4.5](https://essd.copernicus.org/preprints/essd-2026-76/essd-2026-76.pdf#page=17) reports correlation 0.97 and mean absolute percentage error 29.6% against Ember for Malaysia. These are their statistics, not Project 5 scores. Similar movements can coexist with large differences in level. This comparison alone cannot identify the cause or justify applying a correction factor.

## Measurement

The [processing code](https://github.com/C4ntasaur/sasea-demand/blob/main/code/IEA/IEA_parser.py) treats the daily raw field as gigawatts and multiplies it by 1,000 megawatts per gigawatt and 24 hours. The resulting megawatt-hours reproduce all 2,553 available development days. The paper lists megawatts for the source, whereas the archived field is named gw. Follow the file-specific transformation. Never apply it twice.

This calculation assumes a whole-day average power reading. It does not establish how the upstream system averages incomplete days or handles metering boundaries, network losses, embedded generation and cross-border flows. No matching interval sum was independently reproduced. Request a definition and matched example from the provider before any regional evaluation. Keep the Department of Statistics Malaysia series as the original national target.

## What the public dashboard returns

On 21 December 2026, [hosted Chrome](https://github.com/hsfhmmni/uniten-projects/actions/runs/50811794930/job/156811539642) opened the [Single Buyer demand dashboard](https://www.singlebuyer.com.my/market/market-data/demand). This test used public chart controls without a login. No forecast files were committed.

- Daily Load Forecast → Download → Save as CSV gave 96 half-hour rows, split between current day and next day. Fields were series, timestamp and megawatts. No visible daily history selector was found. The chart returned a single upload time. Current-day figures should not be treated as verified actuals without documentation.
- Week Ahead Load Forecast → date badge → 14–27 December → Apply → Download → Save as CSV produced 336 hourly rows. Only target timestamp and megawatts were present. The chart supplied one upload time, 17 December at 09:26 Malaysian time, after 14 December. This cannot date each forecast decision. A range export may combine different issues.
- The annual historical panel is a separate product. The site did not establish a comparable archive of original three-month operational forecasts.

[Historical check](https://github.com/hsfhmmni/uniten-projects/actions/runs/50812011990/job/156812270921). The browser repeated the same public date-range request for Monday–Sunday periods. Populated weeks had 168 unique timestamps, positive numeric readings and matching first and last hours. No accuracy assessment was performed.

| Target week starting | Hourly rows | Reported upload date, Malaysia |
|---|---:|---|
| 14 Dec 2026 | 168 | 17 Dec 2026 |
| 2 Nov 2026 | 168 | 27 Nov 2026 |
| 1 Jun 2026 | 168 | 29 Jun 2026 |
| 5 Jan 2026 | 168 | 26 Feb 2026 |
| 6 Jan 2025 | 168 | 28 Jan 2026 |
| 1 Jan 2024 | 0 | Absent |
| 6 Jan 2020 | 0 | Absent |
| 1 Jan 2018 | 0 | Absent |

[Boundary check](https://github.com/hsfhmmni/uniten-projects/actions/runs/50812240270/job/156813047664). The week starting 30 December 2024 returned only 120 hours, beginning 1 January 2025 at midnight local time and ending 5 January at 23:00. Weeks beginning 23 December and 1 July 2024 were empty. The earliest verified timestamp is 1 January 2025. Sampling cannot exclude isolated earlier records or gaps later on.

**Decision** — The historical weekly series is retrievable but the upload dates cannot establish forecasts as issued. An archive import or later update might explain these dates. They do not prove that forecasts changed. Ask for original issue logs, revisions, first published actuals, grid definitions and reuse terms using the [draft enquiry](DEMAND.md). The possible overlap with the daily archive runs only from 1 January to 17 August 2025 and touches reserved months. Do not join or score these data under the present study. Weekly and three-month forecasts answer different questions.
