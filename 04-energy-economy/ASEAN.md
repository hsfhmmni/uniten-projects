# Energy and growth in six Southeast Asian economies

**Malaysia had the highest primary energy use per unit of output in this group in 2023.** Energy use per person was second to Singapore’s. The two rankings measure different things. Singapore produced much more output per person at comparable purchasing power.

[Comparison dashboard](output/asean.html) · [Input preparation](PREPARATION.md) · [Source code](src/asean.py) · [Data checks](https://github.com/hsfhmmni/uniten-projects/actions/runs/50467790284) · [Offline Chrome checks](https://github.com/hsfhmmni/uniten-projects/actions/runs/50468050570) · [Six CSV tables](https://github.com/hsfhmmni/uniten-projects/actions/runs/50467790284/artifacts/17301473230)

## Scope and status

The original Phase 08 comparison covers six members of the Association of Southeast Asian Nations (ASEAN), from 1990 through 2023. The World Bank archive and the Phase 05 regional table matched their pinned hashes. The balanced panel contains 204 country-years and 1,020 positive measurements. All 408 use-to-output ratios and the six country electricity slopes reproduce Phase 06 exactly.

[Registered Q8](settings.json) specifies the intensity series, endpoint changes, Malaysia versus the five-peer median and within-country electricity slopes. The additional rankings, per-person and aggregate growth comparisons, primary energy slopes, annual decoupling classifications and panel diagnostics are exploratory. They were added after the earlier findings were known. No registered outcome or source was replaced.

## Output and consumption

Real gross domestic product (GDP) uses billions of constant 2015 US dollars. Growth is cumulative across 33 intervals. Annualised rates compound across the same period. Primary energy per person is in kilograms of oil equivalent. Electricity per person is in kilowatt-hours.

| Country | GDP 2023 | GDP growth % | Annualised % | Energy/person 2023 | Growth % | Electricity/person 2023 | Growth % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Singapore | 390.43 | 450.56 | 5.30 | 5196.42 | 37.37 | 9750.50 | 95.67 |
| Philippines | 430.23 | 301.68 | 4.30 | 582.81 | 36.45 | 924.67 | 160.08 |
| Indonesia | 1178.93 | 336.78 | 4.57 | 991.76 | 114.91 | 1480.79 | 821.64 |
| Viet Nam | 378.56 | 740.17 | 6.66 | 1093.84 | 301.00 | 2550.11 | 2479.43 |
| Thailand | 460.62 | 219.77 | 3.59 | 1851.38 | 139.04 | 2966.47 | 304.62 |
| Malaysia | 402.20 | 438.94 | 5.24 | 3078.43 | 158.88 | 5315.70 | 354.29 |

Malaysia’s real GDP grew from $74.63 billion to $402.20 billion, the third-fastest cumulative growth behind Viet Nam and Singapore. Primary energy per person rose from 1,189 to 3,078 kilograms of oil equivalent. Electricity per person rose from 1,170 to 5,316 kilowatt-hours. Malaysia was second highest for both per-person measures in 2023. Percentage changes depend on initial levels. Viet Nam started at about 99 kilowatt-hours per person.

## Intensity rankings

Rank 1 is the lowest ratio. E measures kilograms of oil equivalent and X measures kilowatt-hours per 1,000 constant 2021 international dollars of output. Each numerator and denominator is per person. These ranks do not measure welfare or technical efficiency.

| Country | E rank | E 1990 | E 2023 | E change % | X rank | X 1990 | X 2023 | X change % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Singapore | 1 | 82.30 | 39.88 | -51.54 | 1 | 108.42 | 74.83 | -30.98 |
| Philippines | 2 | 94.82 | 58.88 | -37.91 | 2 | 78.93 | 93.41 | 18.35 |
| Indonesia | 3 | 94.70 | 71.40 | -24.60 | 3 | 32.97 | 106.61 | 223.34 |
| Viet Nam | 4 | 110.53 | 80.82 | -26.88 | 6 | 40.06 | 188.41 | 370.34 |
| Thailand | 5 | 88.99 | 87.14 | -2.08 | 4 | 84.24 | 139.63 | 65.75 |
| Malaysia | 6 | 98.98 | 93.65 | -5.38 | 5 | 97.40 | 161.71 | 66.03 |

Malaysia’s primary energy intensity declined 5.38% against a five-peer median decline of 26.88%, a gap of +21.50 percentage points. Thailand alone had a smaller decline. Malaysia’s electricity intensity increased 66.03% versus a 65.75% peer median, a gap of +0.28 points. Only Viet Nam had higher electricity intensity in 2023. The median of five individual changes gives each peer equal weight.

## GDP and use growth

For each country, regress the annual log change in total use on a constant and the annual log change in real GDP. Multiply both changes by 100. Reconstruct totals by multiplying per-person use by population. A slope describes the difference in use growth associated with one percentage point more GDP growth. R² is the proportion of variation accounted for by the line. There are 33 changes per country.

| Country | Energy slope | Energy R² | Electricity slope | Electricity R² |
| --- | --- | --- | --- | --- |
| Malaysia | 0.988 | 0.392 | 0.493 | 0.134 |
| Indonesia | 0.327 | 0.140 | 0.480 | 0.276 |
| Thailand | 0.946 | 0.662 | 0.962 | 0.636 |
| Philippines | 0.497 | 0.218 | 0.658 | 0.320 |
| Viet Nam | 0.792 | 0.067 | 1.618 | 0.274 |
| Singapore | 0.185 | 0.003 | 0.533 | 0.521 |

Malaysia’s fitted primary energy slope was close to one. Its electricity slope was 0.493, with the lowest electricity R² of the six. Thailand had the highest electricity R² and Viet Nam the steepest electricity slope. Slopes and fit measure different features of the data. There are no formal tests of country differences.

## Years of decoupling

Count each annual transition once. With GDP rising, absolute means total use fell, relative means use grew more slowly than GDP, and none means use grew at least as fast as GDP. GDP contractions are separate. Neither GDP nor use was flat in the relevant classifications.

| Country | Use | Absolute | Relative | None | GDP fell |
| --- | --- | --- | --- | --- | --- |
| Malaysia | energy | 3 | 12 | 15 | 3 |
| Malaysia | electricity | 1 | 13 | 16 | 3 |
| Indonesia | energy | 3 | 19 | 9 | 2 |
| Indonesia | electricity | 0 | 6 | 25 | 2 |
| Thailand | energy | 5 | 12 | 12 | 4 |
| Thailand | electricity | 2 | 7 | 20 | 4 |
| Philippines | energy | 5 | 17 | 8 | 3 |
| Philippines | electricity | 2 | 16 | 12 | 3 |
| Viet Nam | energy | 2 | 17 | 14 | 0 |
| Viet Nam | electricity | 0 | 6 | 27 | 0 |
| Singapore | energy | 11 | 5 | 14 | 3 |
| Singapore | electricity | 1 | 25 | 4 | 3 |

In Malaysia’s 30 years of GDP expansion, total primary energy fell in 1994, 2015 and 2017. Total electricity fell only in 2005. These counts concern growth in national totals. The primary energy definition and study period differ from Project 4’s Malaysian final-energy analysis.

## Panel regression feasibility

The 198 annual changes form a complete six-country by 33-year panel. A candidate design with an intercept, five country indicators, 32 year indicators and GDP growth has rank 39 of 39 and 159 residual degrees of freedom. GDP growth retains a standard deviation of 2.09 percentage points after removing country and year means, compared with 3.55 originally. A common slope is numerically estimable. No pooled regression was fitted.

Only six country clusters, common shocks, within-country dependence and different national slopes make conventional pooled inference fragile. Output and energy use may affect each other. The design cannot identify causality. Retain the separate country estimates for this study.

## International data limitations

- This is a selected six-country comparison. Extrapolation to all ASEAN members would require additional data.
- [Primary energy](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/EG.USE.PCAP.KG.OE) includes conversion losses. Domestic final energy uses a different boundary. Electricity is part of the energy system and should not be added to primary energy.
- Purchasing power parity adjusts for price-level differences. The intensity denominator uses [GDP per person](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD), while the growth regressions use [constant-dollar GDP](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD). Ratios and regressions answer different questions.
- Industry mix, climate, trade, electrification and conversion losses can influence country differences. The comparisons do not isolate equipment efficiency or policy effects. Reconstructed totals depend on [population](https://data.worldbank.org/indicator/SP.POP.TOTL) and the coverage of the [electricity](https://data.worldbank.org/indicator/EG.USE.ELEC.KH.PC) and [energy](https://data.worldbank.org/indicator/EG.USE.PCAP.KG.OE) indicators.
- The common window ends in 2023. These are historical estimates from the pinned World Development Indicators release. Later revisions can affect ranks. Source attribution and provider terms remain applicable.

From the repository root run `python 04-energy-economy/src/asean.py NEW_BUILD_DIRECTORY` with the [workflow environment](../.github/workflows/phase8-asean.yml). The script checks the archive and regional table before writing six result files. The GitHub archive expires on 19 March 2027. Open the dashboard from a checkout with its shared assets or use the standalone copy. No changes to forecasting or to the published site.
