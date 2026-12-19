# Phase 05 | Data preparation and validation

[Registration](https://github.com/hsfhmmni/uniten-projects/blob/fc3528a1bee2beb3ee01b1f14365e7b29787b948/04-energy-economy/settings.json) · [Builder](src/prepare.py) · [Independent checks](tests/test_prepared.py) · [Workflow](../.github/workflows/phase5-inputs.yml)

No models, correlations, group comparisons or forecast scores are computed here. The workflow builds the inputs on the project branch and keeps the source archives out of the public repository.

## How to read the tables

| File | Key and coverage | Use |
|---|---|---|
| annual | Year, 1980–2024 | E and S are commodity and sector totals. X is electricity. All three are in thousand tonnes of oil equivalent. Y is real gross domestic product in millions of 2015 ringgit. P counts people. |
| annual_changes | Target year, 1981–2024 | dX, dY, dE and dS are 100 times natural log changes. Flags identify changes touching disputed years and pandemic exclusions. |
| annual_origins | Target year, 2005–2024 | Earlier autumn forecast, release month, official evidence, training limits and historical electricity growth. Actual target economic growth belongs only in the hypothetical scenario. |
| monthly | Calendar month, January 2018 through December 2024 | Local electricity, commercial and domestic use in million kilowatt-hours, manufacturing index M, temperature in degrees Celsius, working days and Ramadan share. |
| monthly_changes | Target month, January 2019 through December 2024 | Growth from the same month a year earlier in percent. Controls are differences in their original units. Filter only after joining dates. |
| windows | Ending month | Inclusive start and end for each three-year window. |
| features_h*_b* | Target month | Six tables for horizon h and delay b in months. The origin, cutoff and temperature date are audit fields. Use local_0, local_1, local_2, local_11, temperature, sin and cos for both variants. Only the augmented model adds M_0 and M_2. |
| monthly_origins | Target, horizon, delay | Both models use the same inclusive training interval. Get labels from monthly.local by date. season_date points to the last available same-month observation. |
| regional | Country and year, 1990–2023 | Primary energy and electricity per person, output per person at purchasing power parity, population and real output. The source manifest gives units. |

## Boundaries and checks

The two national energy totals remain separate. All 28 disagreements stay visible. The 2012 flag records a reporting change. The 2024 flag records a discrepancy of two energy units in the commodity components. No repairs, interpolation or replacement of the published totals. No separate interpretation of early residential, agricultural or fishery zeros.

The international panel uses World Bank primary energy. Domestic energy is final energy. The monthly commercial series includes industry and mining, and the domestic series includes public lighting. Project 2 supplies manufacturing and the weather and calendar variables. For weather credit [Zippenfenig (2023)](https://doi.org/10.5281/zenodo.7970649) and [Hersbach and colleagues](https://doi.org/10.24381/cds.adbb2d47).

The [International Monetary Fund workbook](https://data.imf.org/-/media/iData/External-Storage/Documents/D2AC2BB4C12C4A8CB2B6DAF1159263EB/en/WEOhistorical.xlsx) contains forecasts from multiple editions. Only the previous autumn column and exact Malaysian target year enter each row. The links below identify the edition or briefing available before year end. Edition months do not establish exact file upload times. Historical energy and national accounts can contain later revisions. Simulations remain retrospective.

[2004](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr040929) · [2005](https://www.imf.org/en/publications/weo/weo-database/2005/september) · [2006](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr060914) · [2007](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr071017) · [2008](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr081008) · [2009](https://www.imf.org/en/publications/weo/weo-database/2009/october) · [2010](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr101006) · [2011](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr092011a) · [2012](https://www.imf.org/en/publications/weo/weo-database/2012/october) · [2013](https://www.imf.org/en/News/Articles/2015/09/28/04/54/tr100813) · [2014](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr100714) · [2015](https://www.imf.org/en/news/articles/2015/09/28/04/54/tr100615) · [2016](https://www.imf.org/en/news/articles/2016/10/04/am16-tr100416-transcript-of-october-2016-world-economic-outlook) · [2017](https://www.imf.org/en/news/articles/2017/10/11/transcript-of-the-press-conference-on-the-release-of-the-october-2017-world-economic-outlook) · [2018](https://www.imf.org/en/news/articles/2018/10/09/tr100918-transcript-of-press-conference-on-release-of-october-2018-world-economic-outlook) · [2019](https://www.imf.org/en/news/articles/2019/10/16/tr101519-weo-world-economic-outlook-press-conference-transcript) · [2020](https://www.imf.org/en/News/Articles/2020/10/13/tr101320-transcript-of-october-2020-world-economic-outlook-press-briefing) · [2021](https://www.imf.org/en/Publications/WEO/Issues/2021/10/12/world-economic-outlook-october-2021) · [2022](https://www.imf.org/en/Publications/WEO/Issues/2022/10/11/world-economic-outlook-october-2022) · [2023](https://www.imf.org/en/publications/weo/issues/2023/10/10/world-economic-outlook-october-2023)

Electricity and manufacturing delays of two and three months are assumptions. Temperature uses the prior month. The builder changes unavailable future observations and requires that the eligible inputs and labels remain identical. The separate test reads the exported files again and checks positional lags against a verified complete calendar. Prediction-level checks require a fitted model and remain for the modelling phase.

## Verified run and recovery

[Run 50464096219](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464096219) passed on commit b7a5d8b2e9ce10296775580dc7ecfcb55b3b38fb. The earlier run stopped when the IMF host returned 403. The retry used the same URL and matched the registered digest. [Manifest](validation/phase5-manifest.json) records file hashes, coverage and provenance. No registered rule changed.

All four downloaded files matched their registered hashes. The annual overlap covered 56 sector and 91 commodity records. All 504 electricity records matched the archived subset and the 252 shared values matched Project 2. All 20 annual forecast origins and 144 monthly target, horizon and delay combinations were usable. The monthly combinations share 24 target months, not 144 independent outcomes.

| Horizon in months | Training rows with two-month delay | Training rows with three-month delay |
|---|---|---|
| 1 | 44–67 | 42–65 |
| 3 | 40–63 | 38–61 |
| 12 | 22–45 | 20–43 |

The encrypted artifacts expire on 19 March 2027 at 08:14 UTC. The repository contains no private recovery key. Keep the key and downloaded artifacts separately. The [prepared archive](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464096219/artifacts/17300276708) contains the tables, manifest and package list. The [source archive](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464096219/artifacts/17300226788) contains the four downloaded files and manifest. GitHub requires sign-in to download. Project 1 and 2 inputs remain at the registered repository revision.

After extracting the artifact ZIP files into a private folder outside the repository, use age with the local recovery key and tar to unpack them. Substitute the absolute path of the key for KEY below. Each archive contains a copy of the same manifest. Use fresh directories.

```sh
mkdir prepared originals
age -d -i KEY -o tables.tar tables.tar.age
tar -xf tables.tar -C prepared
age -d -i KEY -o sources.tar sources.tar.age
tar -xf sources.tar -C originals
```

The SHA-256 digests of the encrypted files before ZIP packaging are

```
a9d621bdd130a3519f08202bbc890687722140355f04bddd1552cde90f5918ab  sources.tar.age
44fbe9979369f0d640ec291dfcda632c4f7f19b0f28503555383698783479476  tables.tar.age
```

From the repository root, using Python 3.15 and the prepared environment versions, run the following with paths pointing outside the checkout. The builder accepts an output directory containing an existing sources folder but requires a new tables folder. Use an empty directory instead to download fresh copies subject to the same hashes.

```sh
python 04-energy-economy/tests/test_prepared.py PATH_TO_PREPARED
python 04-energy-economy/src/prepare.py PATH_TO_ORIGINALS
python 04-energy-economy/tests/test_prepared.py PATH_TO_ORIGINALS
```

Before analysis compare the SHA-256 of each rebuilt table with the committed manifest. Record any change before use. The workflow validated plaintext tables before packaging. No independent local decryption test was performed.
