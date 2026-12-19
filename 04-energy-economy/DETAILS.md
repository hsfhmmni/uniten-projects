# How Malaysia’s energy use moves with its economy

## Phase 04 research record

[Registered settings at fc3528a1bee2beb3ee01b1f14365e7b29787b948](https://github.com/hsfhmmni/uniten-projects/blob/fc3528a1bee2beb3ee01b1f14365e7b29787b948/04-energy-economy/settings.json) are the controlling rules. The [starting revision](https://github.com/hsfhmmni/uniten-projects/tree/1c4d7ab9c6814951d5184dde1de63e1b14b1a63a) fixes the repository inputs. The settings were pushed before new Project 4 analysis. This is a repository record after exploratory work, not an independent registry or a blind test. [Phase 06 findings and all 21 tables](RESULTS.md) are available in the companion report.

## The main monthly question

When Malaysian factories produce more than they did one year earlier, does commercial electricity use move more closely with production than domestic electricity use does?

Q3 compares the manufacturing component of the Industrial Production Index with two electricity groups. Commercial includes industry and mining. Domestic includes public lighting. Neither label identifies a single kind of customer. The headline production index includes electricity production, so it could give a misleadingly strong link.

We compare each month with the same month a year earlier. This turns 84 monthly readings into 72 changes from January 2019 through December 2024. For each electricity group we measure how closely those changes follow manufacturing growth using Pearson correlation. A correlation can run from −1 to +1. We subtract the domestic correlation from the commercial one. A positive difference favours the commercial group, even if both correlations are negative. Report both numbers so the reader can tell.

The two correlations share the same manufacturing data. Resample all three series together in consecutive 12-month blocks, 10,000 times. This keeps adjacent months together within blocks. A 95% interval spanning zero leaves the direction uncertain. Only six blocks fit in the sample, so even an interval above zero needs caution. Repeat with six and eighteen months per block. A shared disruption can make two series move together without either causing the other.

## Four pillars and what will be reported

| Pillar | Questions | Planned evidence |
|---|---|---|
| Economic development | Q1, Q2, Q5 | Annual energy intensity, the relationship between electricity and output growth, and an accounting breakdown for 1980–2024 |
| Monthly economic activity | Q3, Q4, Q9, Q10 | The primary difference, disruption checks, moving windows and adjustments for weather and calendar effects |
| Predictive value | Q6A, Q6B, Q7 | Annual scenarios using economic growth and paired monthly forecasts with and without manufacturing information |
| Regional comparisons | Q8 | Malaysia and five neighbours on common World Bank measures over 1990–2023 |

### Development

Real gross domestic product (GDP) measures economic output after allowing for changes in prices. Q1 divides national final energy by real GDP. A decrease can reflect changes in the mix of industries as well as better equipment. Q2 estimates how annual electricity growth varies with GDP growth in two equal periods. Its slope describes short-run association.

Q5 uses the national logarithmic mean Divisia index. The identity is **energy = population × real GDP per person × energy per unit of real GDP**. Assign each annual change to the three factors and check that the contributions add back to the observed change. Report negative contributions too. This accounts for changes without identifying their causes. Sector GDP starts in 2015 and the categories do not match household and transport use. The industry breakdown is therefore excluded.

[Project 1](../01-energy-dashboard/data/clean) supplies the overlapping clean values. Check the archived annual files before extending them. Published national totals differ in 28 years. In 1996 the [Energy Commission handbook](https://www.st.gov.my/sites/default/files/2026-02/Malaysia_Energy_Statistics_Handbook_2023.pdf#page=55) shows a combined residential and commercial figure that accounts for a gap of 1,755 thousand tonnes of oil equivalent. The reason is unresolved. The commodity total is the primary source. Show the sector total alongside it throughout Q1 and Q5. Preserve disagreements and the [2012 fishery reporting change](https://www.st.gov.my/contents/publications/statistics_electricity/National%20Energy%20Balance%202012.pdf#page=9).

### Monthly activity

Q4 removes changes with either date in 2020 or 2021. That also removes 2022 because its comparison year is 2021. The remaining 36 observations cover 2019, 2023 and 2024. Never join the gap as though the months were consecutive. Q9 examines all 37 three-year windows and the possible January 2023 reporting change. Q10 repeats the comparison using ranks, adjusting for weather and calendar effects, and leaving out each year. These are separate checks. Keep the original estimate visible even if another looks stronger.

Use [Project 2’s data and source notes](../02-electricity-forecast/data/raw/sources.csv) for manufacturing and controls. Its five-city weather series uses the ERA5 atmospheric reanalysis. Credit [Zippenfenig (2023)](https://doi.org/10.5281/zenodo.7970649) and [Hersbach and colleagues](https://doi.org/10.24381/cds.adbb2d47).

### Predictive value

Q6A asks what knowing future economic growth would add. Q6B substitutes the International Monetary Fund’s autumn forecast for the following year. Check each release against the year-end cutoff. The 20 targets are 2005–2024. Revised historical data limit claims about what could actually have been known.

Q7 uses 2023–2024 as the common test period so the longest horizon has enough training examples under the assumed delays. It compares ridge regression and random forests at one, three and twelve months ahead. The only extra information in each augmented pair is manufacturing production. These forecasts target all local consumption. Q3 separately compares two customer groups. An association in Q3 need not improve forecasts in Q7.

Show absolute forecast errors and the gain from adding economic information. Use the [shared significance functions](../framework/significance.py) for paired loss comparisons and Holm adjustment across the eight planned secondary comparisons. The twelve-month tests have too few errors for the registered minimum, so show effect sizes only. Forecast comparisons remain secondary. Do not select a winner by changing the window, lag or model after seeing the scores.

### Regional comparisons

Use the same World Bank series for Malaysia, Indonesia, Thailand, the Philippines, Viet Nam and Singapore. The [international energy measure](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/EG.USE.PCAP.KG.OE) covers primary energy before conversion losses. Keep it separate from national final energy. Compare each country’s change with Malaysia’s using common purchasing power units. Report the five-peer median without population weights.

## Prior knowledge and amendments

Earlier work reported a correlation of +0.766 over 72 months, −0.145 after exclusions, a rank correlation of +0.440 and an adjusted value of +0.815. The exact specifications are unverified. These are not the registered difference between correlations. Existing Project 2 scores, the data checks and the handbook comparisons were visible before registration. Do not call 2025 an unseen test set.

The validation jobs recorded checksums for external files but did not preserve permanent copies. Verify these before analysis. If a file changes, preserve both versions where available, document the revision and stop the affected question until the decision is recorded.

No post-registration amendments at this checkpoint. For each later change append the date, question, rule before and after, reason, results already seen and commit. Keep any original result or explain why it cannot be computed. Mark changes made after examining results as post hoc.

## Phase 06 | 19 December 2026

[Results, tables and limitations](RESULTS.md) · [Input manifest](validation/phase5-manifest.json) · [Analysis run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464794663)

The initial rebuild stopped at the annual changes checksum before estimating results. The runner configuration in [bdb3dc4](https://github.com/hsfhmmni/uniten-projects/commit/bdb3dc4cfd0abd783ddb7f6e5e436802d6d0892f) added a diagnostic comparison and a fallback for numerical portability. The successful run matched the frozen registration and all 14 table fingerprints on the native build. The fallback was not used. No change to the registration, exclusion rules, estimates or required fingerprints. The cause of the prior mismatch remains unknown.

The strongest limitation is sample sensitivity. The commercial coefficient changes sign in the pandemic-excluded subset even though the difference between the two coefficients stays positive. No Phase 07 forecasts or scores are included.

## Phase 07 | 19 December 2026

[All forecasting results and individual errors](FORECASTS.md) · [Registered forecasting run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50465536069) · [Forecast code](src/forecast.py)

All 14 input hashes matched. There were 20 annual targets and 24 monthly targets evaluated at three horizons and two availability delays. Prediction replays passed for all dates. All eight slots were retained for Holm adjustment. Both twelve-month tests were withheld as planned. The only adjusted comparison below 0.05 was the three-month random forest with a two-month delay, against its paired baseline. The test does not establish superiority over a seasonal forecast. Realised future GDP was restricted to the annual what-if scenario. Published GDP forecasts remained retrospective because other inputs can reflect revisions. No tuning, extra hypothesis tests or amendments.

## Phase 08 | 19 December 2026

[ASEAN report and international data limitations](ASEAN.md) · [Regional dashboard](output/asean.html) · [Regional data checks](https://github.com/hsfhmmni/uniten-projects/actions/runs/50467790284) · [Chrome checks](https://github.com/hsfhmmni/uniten-projects/actions/runs/50468050570)

The original workplan’s regional comparison extends the earlier Q8 report. All 408 annual intensity measurements and six electricity slopes matched Phase 06. No registered rules changed. After seeing the Phase 06 and 07 results, [2c2eeea](https://github.com/hsfhmmni/uniten-projects/commit/2c2eeea5acad58acf4e69548f7bd0acf674d2bd9) added post-hoc descriptive comparisons to address the original workplan. These include annual ranks, growth in output and per-person use, primary energy slopes, comparisons of decoupling and panel feasibility. The growth classification applies Q1’s categories to international totals. No pooled model, additional significance test or forecast was run.

## Phase 09 | 19 December 2026

The [extension plan](extension/PLAN.md) at 2eb5253999fece8cda12124b88a0864bbf0ed1f2 followed the registered results. It added the six-month horizon, alternative inputs, artificial indicators, the growth rule and stability measures. See [every comparison](extension/RESULTS.md) and [the scoring run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50470015165). The 576 overlapping model predictions agreed within 0.000001 gigawatt-hours. Keep the 14 new comparisons separate from the eight original slots.

## Phase 10 | 19 December 2026

The [audit plan](audit/PLAN.md) at f023cb1e52b177d355904779623b4304ecd0e5f1 followed Phase 09. These are additional diagnostics. The encrypted archive could not be read directly in the first run. The replacement build matched all 14 table fingerprints. [ROBUSTNESS.md](ROBUSTNESS.md) describes what was recomputed, and [14 full-precision tables](audit/TABLES.md) retain the results. The audit did not change the original decisions.

## Phases 11 and 12 | Presentation and documentation

The [dashboard](output/dashboard.html) uses saved outputs. Custom correlations use published values rounded to six decimals. User-selected periods and indicators have exploratory status. The [brief](EXECUTIVE_SUMMARY.md), [research background](LITERATURE_REVIEW.md), [beginner guide](EXPLAINED.md), [registration guide](PREREGISTRATION.md) and [questions](QUESTIONS.md) add no tests. The earlier sections preserve their original checkpoint wording.

![Four research tracks and sensitivity checks](methodology.svg)

## Technical reading guide

Use this record together with the original tables linked below. They are the numerical record, including negative results, unavailable comparisons, per-date forecasts and limitations. A positive forecast gain means baseline error minus candidate error. Abbreviations and units follow the [data card](DATA_CARD.md).

| Questions | Estimates and limitations | Tables and implementation |
|---|---|---|
| Q1 | Final energy per unit of output rose 4.97% over 1980–2024 and fell 15.03% over 1997–2024. One rising-output year had falling energy use in each account. Counts of slower positive growth differ by one. | [06G](RESULTS.md) and [national sensitivity](ROBUSTNESS.md) |
| Q2 | Fit 100 ln(Xₜ/Xₜ₋₁) on a constant and 100 ln(Yₜ/Yₜ₋₁). Full slope 0.685, R² 0.407. Early and late slopes 0.532 and 0.662. Without 2020–2022 the late slope is 0.175. | [06G](RESULTS.md) and [estimator](src/analyse.py) |
| Q3 and Q4 | On 72 dates, commercial +0.766 and domestic −0.476 give a gap of 1.243 from unrounded data. The paired 95% interval is 1.000–1.437. Outside pandemic comparisons both correlations are negative and the gap is 0.049. | [06A–D](RESULTS.md) and [exact resampling choices](settings.json) |
| Q5 | For each factor F and each consecutive pair multiply ln(F₂/F₁) by (E₂−E₁)/ln(E₂/E₁). Use E₁ for equal levels. Sum over 44 transitions and repeat for S. Require absolute residual no greater than 10⁻⁹ times the largest of one and the absolute endpoint levels at each step and cumulatively. Both sources reconcile to +61,475 thousand tonnes of oil equivalent. | [06H](RESULTS.md) and [alternative start](audit/TABLES.md) |
| Q6A and Q6B | Average absolute annual growth error fell from 3.278 to 2.666 with future output known and to 3.260 with published forecasts. Adjusted p-values 0.489 and 1.000. | [Annual predictions](FORECASTS.md) and [source evidence](PREPARATION.md) |
| Q7 | Adding manufacturing reduced three-month forest error by 85.67 gigawatt-hours at delay two, adjusted p = 0.000285. Delay three saved 37.41 descriptively. No other registered forecast comparison passed. | [Original forecasts](FORECASTS.md) and [forecast code](src/forecast.py) |
| Q8 | Malaysia’s primary intensity change was −5.38% versus a peer median of −26.88%. Electricity intensity changed +66.03% versus +65.75%. Both divide use per person by comparable output per person. | [06I](RESULTS.md), [regional extension](ASEAN.md) and [code](src/asean.py) |
| Q9 and Q10 | The gap stayed positive in 37 rolling windows. Omitting 2023 gave 1.320, ranks gave 0.926 and residual correlations gave 1.230. All windows still touch pandemic comparisons. | [06E–F](RESULTS.md), [audit checks](audit/check.py) and [tables](audit/TABLES.md) |

### Forecast specification

Annual training targets run from 1983 to y−2 for target y. Fit a constant and a two-year lag of electricity log growth. Add contemporaneous real output log growth for the augmented model. Replace only its target input with the previous autumn forecast converted to log points in Q6B. Also score zero growth.

For monthly target t and horizon h, origin o = t−h. At reporting delay b, let c = o−b. Inputs are local electricity at c, c−1, c−2 and c−11, temperature at o−1 and the sine and cosine of 2π times target month divided by twelve. Add manufacturing at c and c−2. Use the historical cutoff appropriate to each training example and labels only through c, with at least 18 complete examples. Scale ridge inputs on training data. Use penalty 1 and an unpenalised intercept. Average forest predictions over seeds 0–4, 100 trees each, squared error, depth four, minimum leaf size three, all predictors and bootstrap sampling.

Score the mean absolute error and square root of the mean squared error. Use paired absolute losses in [shared significance functions](../framework/significance.py). Preserve unavailable slots at one for Holm adjustment. The [extension](extension/RESULTS.md) adds percentage and scaled errors, annual subperiods, normalized variation across seeds and years, and twenty independent random walks. Its only adjusted rejection favoured the growth rule over the combined ridge model one month ahead. At three months the growth rule scored 545.75 versus the combined forest’s 796.96. This comparison reuses known outcomes.

## Reproducing the outputs

From the repository root in a disposable checkout, use a new output directory for each independent build. The original preparation and model jobs used Python 3.15. The audit and documentation environment targets Python 3.13 on Linux. [Direct dependency pins](requirements.txt) cover this project, with the original numerical model pins shared with Project 2. The briefing build uses LibreOffice Impress and Liberation Sans in addition to the Python packages. Phase 13 tested fresh installations. The browser check uses Playwright 1.66.1 because the earlier 1.56.0 environment could not reliably open the offline page.

```sh
python -m pip install -r 04-energy-economy/requirements.txt
python 04-energy-economy/src/prepare.py prepared
python 04-energy-economy/tests/test_prepared.py prepared
python 04-energy-economy/src/analyse.py prepared associations
python 04-energy-economy/src/forecast.py prepared forecasts
python 04-energy-economy/src/asean.py regional-build
```

If a source or table hash differs, stop and retain the discrepancy. See the [manifest](validation/phase5-manifest.json) and [preparation notes](PREPARATION.md). Do not overwrite raw inputs. The following shell loop uses a fresh preparation workspace per horizon because the input builder requires new table directories. Use a working directory with no existing results, extension-data or audit-results folders.

```sh
for h in 1 3 6 12
do
  python 04-energy-economy/extension/fit.py "fit-$h" "$h" || exit 1
done
python 04-energy-economy/extension/score.py
cp -R results extension-data
python 04-energy-economy/audit/check.py
```

The editable pages are in [src/page](src/page). The build script checks their data and writes the finished pages to [output](output). To check the interface, use the [dashboard workflow](../.github/workflows/phase11-dashboard.yml). The optional refresh flag rewrites the embedded data and requires a reviewed change. The [briefing workflow](../.github/workflows/phase12-brief.yml) builds the editable slides, notes and handout, converts both to PDF and checks page count and bounds. Its source is [briefing.py](src/briefing.py).

```sh
python 04-energy-economy/src/dashboard.py
python -m playwright install --with-deps chromium webkit
python 04-energy-economy/tests/dashboard_browser.py
python 04-energy-economy/src/briefing.py
libreoffice --headless --convert-to pdf --outdir briefing briefing/*.pptx
```
