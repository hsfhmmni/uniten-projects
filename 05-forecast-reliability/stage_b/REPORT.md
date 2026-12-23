# Stage B · Data preparation and historical cutoffs

22 December 2026 · [Plan](PLAN.md) · [Sources and SHA-256 checksums](sources.json) · [Output checksums](output_hashes.json) · [Build workflow](../../.github/workflows/p5-stage-b.yml)

**Ready for Phase 08 on authorisation.** No new forecasts, accuracy measures or model comparisons were produced here. The [registered rules](../PREREGISTRATION.md) and [v1.1 amendment](../METHOD_V1_1.md) remain in force.

## 05 · Which observations are available?

The archive job reads files from Git tree `13d5b9fcee7ddede7b911ac63f4feb4a08c44b93`. The two original Parquet fingerprints agree with the registration. [Initial verification](https://github.com/hsfhmmni/uniten-projects/actions/runs/50997406849/job/157442103182) records the retrieval time for this build. A Git commit date documents the stored copy. The original download time and first-release value of every observation cannot be inferred from it.

| Data | Months | Access |
|---|---:|---|
| Manufacturing, January 2015–December 2017 | 36 | Earlier history only |
| Both series, January 2018–December 2024 | 84 | Development |
| January–December 2025 | 12 | Reserved pilot, including the nested April–December check |
| January–June 2026 | 6 | Reserved provisional period |
| Manufacturing, July–October 2026 | 4 | Outside research window |

The trusted preparation process verifies archive structure, positivity and electrical balance across the source files. Only it reads the original 102 electricity and 142 manufacturing months in the Stage B workflow. The program never logs later values or exports a second copy of them. Separate reserved date ranges point back to the pinned raw archives. These files were already in the public repository. The separation protects the modelling workflow from accidental exposure and cannot make public history blind.

The second job has no repository checkout, no repository permissions and receives eight allow-listed development files plus the checker, calendar code and lock file. It rejects extra data files, symbolic links, post-2024 observation dates, changed hashes and unsupported targets. The original settings contain future **dates**. They contain no future measurements. This is process separation. It is not a network sandbox.

## 06 · What reconciled?

[Preparation code](prepare.py) requires exact calendar alignment. No filling, rounding of inputs or substitution for missing months is permitted.

- Project 1 clean local electricity consumption is the primary national series. One million kilowatt-hours equals one gigawatt-hour (GWh). Commercial includes industry and mining. Domestic includes public lighting. The two components sum to the local total within 0.000001 GWh.
- Manufacturing uses the unadjusted Industrial Production Index, section C, absolute series, 2015 = 100. All 84 joint months agree with Project 2 and the electricity series also agrees with the registered raw archive within 0.000001.
- For both 2026 bulletins, the script verifies file identity and checks the headings, month order and totals on pages 106–107 for 2023–24. February matches the archive within rounding for local, commercial, domestic, public and private series. [The earlier 264-cell check](../SUPPLEMENT.md) covers the wider tables.
- Archive minus January bulletin local totals sum to **3,895.89 GWh for 2023** and **4,003.03 GWh for 2024**. Monthly differences span 319.378–335.863 GWh. The commercial difference spans 319.413–335.886 GWh. Domestic consumption and public generation stay within 0.05 GWh. The private-generation gap follows the local consumption gap to within 0.19 GWh. This association cannot identify why the release changed.
- Twelve of 24 January bulletin months have a generation component mismatch above 0.2 GWh. Preserve these observations and flags. An unavailable or changed source blocks rebuilding the sealed package. Do not silently change the version or claim robustness across releases.

The development package contains `development.csv` (month, local, commercial and domestic electricity plus manufacturing), `early_manufacturing.csv`, `january.csv`, `february.csv`, `differences.csv` (archive minus January), `dates.csv` (publication evidence) and both settings files. The January and February names denote bulletin editions. Each extract contains 24 months.

## 07 · What could the month-end analyst see?

[Calendar code](timeline.py) constructs 60 target months from 2020–24 for each of five delay pairs. January 2022–December 2024 gives the common 36-month evaluation period. For each series the adaptive inputs include 37 levels, enough for the current annual movement plus the preceding 24. Twelve earlier error dates are mapped back to their own issue dates. No errors have been calculated.

For example, a December 2024 target has a 30 September 2024 month-end origin in Malaysia. With two months of delay the latest observations are July 2024. Manufacturing appeared on 10 September and the monthly bulletin on 30 September. The seasonal anchor is December 2023. The most recent past target, July 2024, has an April 2024 origin and a February 2024 electricity cutoff.

| Electricity delay | Manufacturing delay | Target months | Common adaptive months | Seasonal and growth dates entirely in 2023–24 |
|---:|---:|---:|---:|---:|
| 2 | 2 | 60 | 36 | 7 |
| 3 | 2 | 60 | 36 | 6 |
| 4 | 2 | 60 | 36 | 5 |
| 3 | 3 | 60 | 36 | 6 |
| 4 | 4 | 60 | 36 | 5 |

Each row crosses four source paths. Use archived values throughout, substitute the older local totals throughout the overlap, substitute inputs and prior error updates only, or substitute scoring targets only. Scoring labels remain separate from the input views. No adaptive period is completely covered by the older bulletin. January 2023 and January 2024 are flagged only for a later omission diagnostic. They remain in the inputs.

The [release register](../release_dates.tsv) supplies manufacturing publication evidence for 300 of 300 target-and-delay combinations and monthly bulletin dates for 99. The remaining 201 lack a matching bulletin date. Combinations reuse dates. A blank means unknown. The bulletin is a timing proxy, not proof of a contemporaneous OpenDOSM value. Fixed delays are historical simulations even when the release calendar supports them.

[Isolated verification](https://github.com/hsfhmmni/uniten-projects/actions/runs/50997737758/job/157443622895) covers 1,200 source-specific input views, 2,160 prior-origin mappings and 2,400 truncation or replacement checks. Changing only scoring labels leaves inputs identical. Substituting input history changes 89 of 300 target-and-delay views. This count measures exposure to a different source, not improved forecasting.

The audit package contains `calendar.csv` (300 rows), `history.csv` (2,160 rows) and `input_index.csv` (1,200 rows of per-view fingerprints and boundaries). These are repeated scenarios rather than independent samples.

## Reproduce and verify

Use a full Git checkout. From the repository root in a clean Linux environment with Python 3.14, Git and curl, run the following commands. Both output directories must be new.

```sh
P=05-forecast-reliability
python "$P/check_registration.py"
python "$P/review/check_policy.py"
python "$P/check_dates.py"
python -m pip install -r "$P/stage_b/requirements.txt"
python "$P/stage_b/prepare.py" development
python "$P/stage_b/timeline.py" development audit
python "$P/stage_b/verify.py"
```

The workflow performs the isolated version. Download both artifacts from a successful [Stage B run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50997737758). GitHub retains these for 30 days. The original run preceded freezing the three audit hashes. Use the latest committed checker for a rebuild. The pin file allows the identical input version to be recovered after routine dashboard refreshes. The two external bulletin PDFs still require network access on a fresh build.

Daily regional demand and weekly operator forecasts remain outside the national dataset. Stage C would implement the seasonal and growth baselines first. Keep the pilot and provisional period closed through the Phase 12 implementation lock.
