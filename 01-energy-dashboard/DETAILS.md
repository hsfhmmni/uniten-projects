# Every detail of the electricity dashboard

The short version is the [README](README.md). Beginners can start with [EXPLAINED.md](EXPLAINED.md).
The datasets are described in [DATA_CARD.md](DATA_CARD.md).

**Contents:** [1. Reading the charts](#1-reading-the-charts) ·
[2. Phone and keyboard](#2-phone-and-keyboard-controls) · [3. Checks](#3-checks) ·
[4. Where sources disagree](#4-where-the-official-sources-disagree) ·
[5. Regional figures](#5-regional-figures) · [6. How to run it](#6-how-to-run-it) ·
[7. Monthly refresh](#7-the-monthly-refresh) · [8. Limitations](#8-limitations) ·
[9. Changes](#9-decisions-and-changes) · [10. Design](#10-design) · [11. References](#11-references)

## 1. Reading the charts

The study uses 2018-2024 to compare seven complete years across the monthly,
annual and regional files. Monthly data continues after 2024, but is not used. The controls
change charts, while tables and findings cover the complete study period.
The years and Reset are at the top of the page. Each chart that can be split
by sector has its own Sector menu, and the Region menu is above the regional
charts. Sector menus work separately, and Reset clears all of them.
The findings come first, then the places where sources disagree, and links in the title panel at the top jump to each
section. To make a paper or PDF copy, use your browser's Print command. The
menus are left out and the charts are resized to fit A4.
The calendar-month chart can show average monthly totals or average daily use.
For the latter, divide each sector's monthly consumption by that month's
actual day count, including leap days, then take the mean for each calendar
month across the selected years. Reset returns to monthly totals.

A dashed vertical line marks the change in capacity definition when both
periods are visible. For Sabah in 2024 the annual report series has no
observation. The dashboard series is separate and is never substituted.

## 2. Phone and keyboard controls

Click or tap any point or bar to pin a label with its period and value. Click it
again, or press Escape, to remove the label. You can also choose a period under
Read values to see every series at once.
The displayed numbers follow the filters and include any series toggled off
in the legend. Select the blank prompt to clear a reading. Escape dismisses
a floating desktop tooltip. The calendar-month selector switches between
monthly totals and daily averages. Use Reset to clear all selections.
The full-period data tables can be scrolled with the keyboard.

Run `node --no-opt tests/mobile.cjs` from this directory after rebuilding to test
filtering, touch-event handling, period selection, daily units and missing
values using simulated controls. Node is only needed for this test.
The widths are approximations. The test does not measure CSS layout, browser
rendering, actual gestures or screen reader output.

## 3. Checks

The cleaner checks dates, categories, duplicate records, finite nonnegative
measurements, monthly balances, published totals and regional source coverage
before exporting any clean files. It checks the 21 regional observations and
13 annual report entries for this study. Update the coverage checks if new
sources become available. Numeric comparisons allow 0.000001 for floating
point error. The sector total exceeds the commodity total by 1 ktoe in
2019, 2021 and 2022. The 2024 commodity components fall 2 ktoe short of
the published total. Only those specific differences are allowed, and
none of the published values have been changed.

Each DOSM (Department of Statistics Malaysia) file also has a fingerprint in `data/raw/downloads.csv`,
made with SHA-256 (Secure Hash Algorithm, 256-bit). If the file is edited, the cleaner stops.

`tests/test_data.py` checks that each of these is true.

- the raw files have not been edited, and every clean DOSM figure equals the published one
- the comparison tables are up to date, and their values are on the page
- [DATA_CARD.md](DATA_CARD.md) gives the right size and dates for every clean file
- the monthly refresh notices one changed, missing or extra 2018-2024 figure
- every hand-typed file is on the refresh's do-not-touch list

Project 2 has its own test, `tests/test_shared_data.py`. It fails if this data and the data behind its
results are ever different.

## 4. Where the official sources disagree

Numbers in square brackets are [references](#11-references). Page numbers are PDF pages. The typed
values are in `data/raw/source_disagreements.csv`, and `src/disagreements.py` makes the tables.

### Sabah's reserve margin

| Year | Annual Reports | Where | Energy Balance, then dashboard | Where | Gap (points) |
|---|---|---|---|---|---|
| 2018 | 28.6% | PDF page 5 [14] | 33.7% | PDF page 56 [6] | 5.1 |
| 2019 | 23% | PDF page 35 [15] | 23.4% | PDF page 55 [7] | 0.4 |
| 2020 | 19% | PDF page 12 [16] | 36.9% | PDF page 55 [8] | 17.9 |
| 2021 | 19% | PDF pages 16 and 17 [17] | 31% | PDF page 57 [9] | 12.0 |
| 2022 | 23% | PDF pages 18 and 26 [18] | 26.1% | PDF page 57 [10] | 3.1 |
| 2023 | 10% | PDF pages 24 and 84 [19] | 31% | web page [11] | 21.0 |
| 2024 | not found | - | 27% | web page [12] | - |

**Used:** the Energy Balance and dashboard series, because it covers all three regions in every year.
The Annual Reports have their own chart. For Sabah, the Annual Reports use dependable capacity, what the power stations
can really deliver. The 2023 report blames unplanned power station problems and
delayed projects for the fall to 10%, and says low reserves caused supply cuts
(reference 19). The reported percentages do not always equal a simple calculation
from the published dependable capacity. For 2023, 1,177 MW against a 1,090.7 MW
peak gives about 8%, not 10%. The published percentage is the one used.

Both sets are shown below, for the two regions that have both.

| Reserve margin | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Sabah, main file | 33.7% | 23.4% | 36.9% | 31.0% | 26.1% | 31% | 27% |
| Sabah, Annual Reports | 28.6% | 23% | 19% | 19% | 23% | 10% | not found |
| Peninsular, main file | 32.1% | 38.3% | 33.2% | 42.5% | 43.8% | 31% | 29% |
| Peninsular, Annual Reports | 31.6% | 38% | 32% | 42% | 40% | 33% | 29% |

The main file comes from references 6 to 12, and the Annual Reports from references 14 to 20.

### The 2022 National Energy Balance against itself

| Region | Text, PDF page 11 | Table 17, PDF page 57 | Formula check |
|---|---|---|---|
| Peninsular Malaysia | 43.8% | 43.8% | 43.8% |
| Sabah | 29.8% | 26.1% | 26.1% |
| Sarawak | 29.3% | 25.2% | 25.2% |

**Used:** the table [10]. The formula check is (capacity - peak) / peak, using the capacity and peak
printed in the same table. It gives the table's margins, not the ones in the text.

### Peninsular Malaysia's 2024 peak demand

| Source | Where | Peak (MW) | Growth since 2023 | Used |
|---|---|---|---|---|
| Tenaga Nasional Berhad (TNB) results briefing | PDF pages 6 and 28 [13] | 20,066 | 1.8% | yes |
| Energy Commission Annual Report 2024 | PDF pages 14 and 27 [20] | 20,066 | 1.8% | yes |
| Energy Commission dashboard: archived copy | web page [12] | 20,066 | 1.8% | yes |
| Energy Commission website: Database tab | web page [21] | 24,873 | 26.2% | no |

**Used:** 20,066 MW, because three sources agree. The other figure may be a typing error, but that has
not been confirmed.

### A sudden change in January 2023

| Measure | Period | Before | After |
|---|---|---|---|
| Private generation | December 2022 to January 2023 | 190 MKWh | 520 MKWh |
| Private generation | Full year, 2022 to 2023 | 2,259 MKWh | 6,155 MKWh |
| Losses, share of supply | December 2022 to January 2023 | 10.4% | 8.9% |
| Losses, share of supply | Full year, 2022 to 2023 | 11.2% | 7.6% |

**Used:** both periods as published [1][3]. DOSM's dataset pages do not mention a change, so a real change
cannot be told apart from a new way of recording. That it may be a recording change is our reading, not
something a source says. These are online datasets, so there are no page numbers.

## 5. Regional figures

`data/raw/st_regional.csv` has peak demand, capacity and reserve margin for
every region and year, 2018-2024. `data/raw/st_regional_sources.csv` gives the
source and link for each row. Nothing was estimated.

- **2018-2022:** the Energy Commission's National Energy Balance reports.
- **2023-2024:** the Energy Commission's own dashboard. It only shows the latest
  year, so older years were read from copies saved by the Internet Archive
  (web.archive.org) on 10 February and 14 July 2025.

`data/raw/st_annual_report_margins.csv` holds a second official set of reserve
margins, from the Commission's Annual Reports. It covers Peninsular Malaysia
(2018-2024) and Sabah (2018-2023), not Sarawak.

**Capacity is not measured the same way throughout.** It is available
  capacity for 2018-2022 and the dashboard's installed capacity after that.
  Do not read the Peninsular fall from 43.8% to 31% as entirely real. One
  Peninsular plant (720 MW) did close in February 2023.

To change a figure, edit the CSV, update its source, and run every step again.
Region names must be exactly `Peninsular Malaysia`, `Sabah` or `Sarawak`.

## 6. How to run it

You need Python, a free programming language, from python.org. Open a terminal
in the `01-energy-dashboard` folder and run these commands one at a time.

```
python -m pip install -r requirements.txt
python src/load_clean.py
python src/disagreements.py
python src/build_dashboard.py
python tests/test_data.py
```

1. The first installs three code libraries, which are pandas (tables), pyarrow (reads
   Parquet files, a compressed table format) and plotly (charts). You only need
   to do this once.
2. The second reads `data/raw`, checks the numbers and saves tidy CSV
   (comma-separated values) files in `data/clean`.
3. The third compares the official sources and saves the tables in `output/tables`.
4. The fourth calculates the findings and writes `output/dashboard.html`.
5. The last runs the tests.

If Windows reports an error about a long path, move the folder somewhere
shorter, such as `C:\uniten-projects`.

## 7. The monthly refresh

`.github/workflows/monthly-refresh.yml` tells GitHub to start a fresh computer at 10:00 Malaysian time on
the 15th of each month. It runs `src/refresh.py`, which does these steps in order.

1. downloads the four DOSM files into memory
2. compares every 2018-2024 figure with the saved file, and stops if even one was revised
3. if there is something new, saves the files, then runs every step and test
4. checks that no hand-typed file and no clean file changed
5. puts all the old files back if anything failed

Only then does GitHub save the new files, under the repository owner's name, and rebuild the website. The
only thing that normally changes on the page is the sentence saying when the monthly files end.

A revision stops the refresh on purpose. The findings, the write-ups and project 2's results all depend on
those figures, so a person should review it. GitHub switches off scheduled runs in a public repository
after 60 days without activity. If that happens, press Enable workflow in the Actions tab.

## 8. Limitations

1. **Only two electricity sectors.** DOSM's commercial label includes industry and
   mining. Its domestic label includes public lighting.
2. **What total consumption means here.** It is electricity used inside
   Malaysia (DOSM's `local` row). DOSM's own `total` adds exports and losses
   and always equals total supply, so using it would show no gap at all.
3. **A possible recording change in 2023.** Private generation more than
   doubles in January 2023 and recorded losses step down at about the same
   time. Some of the growth in consumption may come from this.
4. **Provisional data.** DOSM marks its latest six months as provisional. Those
   months are after 2024, so they are outside this study. Any figure
   may still be revised.
5. **Peak month is not peak load.** Monthly data shows the month with the most
   energy used, not the highest demand at one moment in MW.
6. **Seasonal averages are affected by lockdowns** in 2020 and 2021, and the
   differences between months are small.
7. **The MCO comparison** is April 2020 against April 2019. It does not remove
   other causes, such as weather or growth that would have happened anyway.
8. **Two different series.** Annual electricity in the energy data does not
   match the monthly electricity data, so do not mix them.
9. **Small differences in the published totals.** The 2024 fuel figures add up to
   2 ktoe less than the total. In 2019, 2021 and 2022 the total by sector is
   1 ktoe more than the total by fuel. The published values are kept.
10. **Regional data is typed in by hand**, its source changes after 2022, and
    official sources disagree on reserve margin (see above).
11. **No missing years or months** in the four DOSM files for 2018-2024.

## 9. Decisions and changes

These changes were made on 17 December 2026, after the dashboard was first finished.

- **Added** the section on sources that disagree, DATA_CARD.md, this file, EXPLAINED.md, file fingerprints,
  the tests in `tests/test_data.py` and the monthly refresh.
- **References:** 10 and 20 gained page numbers, and 21 is new.
- **Moved** the long detail from the README to this file.
- **Project 2 now reads this project's electricity file.** It used to keep its own identical copy.
- **Not changed:** the charts, the five findings, the clean data from the first version, and the rules for
  which source is used. Those choices were made before this section was written.

These changes were made on 18 December 2026. They change how the page looks, not what it says.

- **New look.** A rounded title panel with a topographic texture, the headline numbers in a lighter panel below
  it, and the charts on white plates on warm paper (see section 10). The findings are no longer numbered.
- **New font.** Public Sans replaced Fira Sans.
- **Fixed** charts that were cut off at the right edge and the bottom by their plate.
- **Not changed:** every number, finding, chart and table.

## 10. Design

The page opens with a rounded panel of topographic contour lines, a texture drawn in code by
[Taste Skill](https://github.com/leonxlnx/taste-skill) (MIT License; the code and its licence are in
`framework/page`), placed the way [MYResearchGuide](https://www.myresearchguide.org/) places its textured
panels. The rest of the page is plain paper, so the charts stay easy to read.
The font is Public Sans, stored in `assets/fonts` under the SIL Open Font License
and copied into the page so it works offline. The palette is pine green and brass on a light
page; neighbouring colours were tested for colour-blind readers.

## 11. References

Checked on 16 December 2026, and reference 21 again on 17 December. The dashboard uses the same numbers.

1. Department of Statistics Malaysia (DOSM). *Monthly Electricity Consumption*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/electricity_consumption>
2. Bernama. *Chronology of MCO phases in the country*. news article; source of the MCO and Conditional MCO dates. <https://www.bernama.com/en/general/news.php?id=1920867>
3. Department of Statistics Malaysia (DOSM). *Monthly Electricity Supply*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/electricity_supply>
4. Department of Statistics Malaysia (DOSM). *Annual Final Energy Consumption by Commodity*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/energy_consumption_commodity>
5. Department of Statistics Malaysia (DOSM). *Annual Final Energy Consumption by Sector*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/energy_consumption_sector>
6. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2018*. Table 16, PDF page 56; reserve margin formula, PDF page 81. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_20181.pdf>
7. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2019*. Table 16, PDF page 55. <https://www.st.gov.my/sites/default/files/2026-02/NEB_2019.pdf>
8. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2020*. Table 16, PDF page 55. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2020.pdf>
9. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2021*. Table 17, PDF page 57. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2021.pdf>
10. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2022*. Table 17, PDF page 57; written text, PDF page 11; non-energy use definition, PDF page 85. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2022.pdf>
11. Suruhanjaya Tenaga (Energy Commission). *MyEnergyStats Energy Dashboard, figures for 2023*. copy archived 10 February 2025. <https://web.archive.org/web/20250210231731/https://myenergystats.st.gov.my/dashboard>
12. Suruhanjaya Tenaga (Energy Commission). *MyEnergyStats Energy Dashboard, figures for 2024*. copy archived 14 July 2025. <https://web.archive.org/web/20250714190220/https://myenergystats.st.gov.my/dashboard>
13. Tenaga Nasional Berhad (TNB). *Analyst Briefing, 4th Quarter FY2024*. PDF pages 6 and 28; confirms the 2024 Peninsular peak. <https://www.tnb.com.my/assets/quarterly_results/Analyst_Briefing_4QFY2024_Deck.pdf>
14. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2018*. PDF page 5. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_2018.pdf>
15. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2019*. PDF page 35. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_20191.pdf>
16. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2020*. PDF page 12. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_2020.pdf>
17. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2021*. PDF pages 16 and 17. <https://www.st.gov.my/sites/default/files/2026-02/ST_Annual_Report_2021_Compressed1.pdf>
18. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2022*. PDF pages 18 and 26. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan-ST_2022.pdf>
19. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2023*. PDF pages 24, 84 and 105. <https://www.st.gov.my/sites/default/files/2026-02/LaporanTahunan2023_0.pdf>
20. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2024*. PDF pages 14 and 27. <https://www.st.gov.my/sites/default/files/2026-09/Annual-Report-2024.pdf>
21. Suruhanjaya Tenaga (Energy Commission). *MyEnergyStats, Database tab*. choose Electricity, Maximum Demand, Utility; still showed 24,873 MW on 17 December 2026. <https://myenergystats.st.gov.my/dashboard>
