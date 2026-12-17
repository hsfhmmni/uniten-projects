# Malaysia electricity dashboard, 2018-2024

By Hasif Hammani Mohd Alizam

**[Open the live dashboard](https://hsfhmmni.github.io/uniten-projects/01-energy-dashboard/)** on a phone or a computer.

One web page, `output/dashboard.html`, showing Malaysia's electricity demand,
supply and regional capacity. Double-click it to open it in any browser. It
works without internet.

## Reading the charts

The study uses 2018-2024 to compare seven complete years across the monthly,
annual and regional files. Monthly data continues into June 2026. The controls
change charts, while tables and findings cover the complete study period.
The years and Reset are at the top of the page. Each chart that can be split
by sector has its own Sector menu, and the Region menu is above the regional
charts. Sector menus work separately, and Reset clears all of them.
The findings come first, and links under the headline numbers jump to each
section. To make a paper or PDF copy, use your browser's Print command: the
menus are left out and the charts are resized to fit A4.
The calendar-month chart can show average monthly totals or average daily use.
For the latter, divide each sector's monthly consumption by that month's
actual day count, including leap days, then take the mean for each calendar
month across the selected years. Reset returns to monthly totals.

A dashed vertical line marks the change in capacity definition when both
periods are visible. For Sabah in 2024 the annual report series has no
observation. The dashboard series is separate and is never substituted.

## Phone and keyboard controls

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

## Validation

The cleaner checks dates, categories, duplicate records, finite nonnegative
measurements, monthly balances, published totals and regional source coverage
before exporting any clean files. It checks the 21 regional observations and
13 annual report entries for this study. Update the coverage checks if new
sources become available. Numeric comparisons allow 0.000001 for floating
point error. The sector total exceeds the commodity total by 1 ktoe in
2019, 2021 and 2022. The 2024 commodity components fall 2 ktoe short of
the published total. Only those specific differences are allowed, and
none of the published values have been changed.

## How to run it

You need Python, a free programming language, from python.org. Open a terminal
in the `01-energy-dashboard` folder and run these one at a time:

```
python -m pip install -r requirements.txt
python src/load_clean.py
python src/build_dashboard.py
```

1. The first installs three code libraries: pandas (tables), pyarrow (reads
   Parquet files, a compressed table format) and plotly (charts). You only need
   to do this once.
2. The second reads `data/raw`, checks the numbers and saves tidy CSV
   (comma-separated values) files in `data/clean`.
3. The third calculates the findings and writes `output/dashboard.html`.

If Windows reports an error about a long path, move the folder somewhere
shorter, such as `C:\uniten-projects`.

## Data sources

| File in `data/raw` | Contents | Source |
|---|---|---|
| `electricity_consumption.parquet` | Monthly, MKWh | [DOSM](https://open.dosm.gov.my/data-catalogue/electricity_consumption) |
| `electricity_supply.parquet` | Monthly, MKWh | [DOSM](https://open.dosm.gov.my/data-catalogue/electricity_supply) |
| `energy_consumption_sector.parquet` | Annual, ktoe | [DOSM](https://open.dosm.gov.my/data-catalogue/energy_consumption_sector) |
| `energy_consumption_commodity.parquet` | Annual by fuel, ktoe | [DOSM](https://open.dosm.gov.my/data-catalogue/energy_consumption_commodity) |
| `st_regional.csv` | Annual, by region, MW (megawatts) and % | Typed in by hand; see `st_regional_sources.csv` |
| `st_regional_sources.csv` | The source and link for every regional row | |
| `st_annual_report_margins.csv` | A second set of reserve margins, % | Energy Commission Annual Reports, linked in the file |

- DOSM: Department of Statistics Malaysia. Files downloaded 16 December 2026.
- MKWh: millions of kilowatt-hours, the same size as a gigawatt-hour (GWh).
- ktoe: kilotonnes of oil equivalent, one unit for comparing different fuels.
- The Movement Control Order (MCO) dates, 18 March to 3 May 2020, are from
  [Bernama](https://www.bernama.com/en/general/news.php?id=1920867).

## Regional figures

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

### The two official sources disagree

| Reserve margin | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Sabah, main file | 33.7% | 23.4% | 36.9% | 31.0% | 26.1% | 31% | 27% |
| Sabah, Annual Reports | 28.6% | 23% | 19% | 19% | 23% | 10% | not found |
| Peninsular, main file | 32.1% | 38.3% | 33.2% | 42.5% | 43.8% | 31% | 29% |
| Peninsular, Annual Reports | 31.6% | 38% | 32% | 42% | 40% | 33% | 29% |

Sources: main file, references 6-12; Annual Reports, references 14-20.

For Sabah, the Annual Reports use dependable capacity, what the power stations
can really deliver. The 2023 report blames unplanned power station problems and
delayed projects for the fall to 10%, and says low reserves caused supply cuts
(reference 19). The reported percentages do not always equal a simple calculation
from the published dependable capacity: for 2023, 1,177 MW against a 1,090.7 MW
peak gives about 8%, not 10%. The published percentage is the one used.
The dashboard shows both sets and does not choose one silently.

### Other decisions

- **Capacity is not measured the same way throughout.** It is available
  capacity for 2018-2022 and the dashboard's installed capacity after that.
  Do not read the Peninsular fall from 43.8% to 31% as entirely real. One
  Peninsular plant (720 MW) did close in February 2023.
- **The 2024 Peninsular peak is 20,066 MW.** TNB (Tenaga Nasional Berhad), the
  2024 Annual Report and the archived dashboard all agree. The website's
  Database tab shows 24,873 MW, which is not used.
- **The 2022 National Energy Balance disagrees with itself.** Its text gives
  29.8% for Sabah and 29.3% for Sarawak; its table gives 26.1% and 25.2%. The
  table is used because it matches its own capacity and peak figures.

To change a figure, edit the CSV, update its source, and run both scripts again.
Region names must be exactly `Peninsular Malaysia`, `Sabah` or `Sarawak`.

## Limitations

1. **Only two electricity sectors.** DOSM's commercial label includes industry and
   mining. Its domestic label includes public lighting.
2. **What total consumption means here.** It is electricity used inside
   Malaysia (DOSM's `local` row). DOSM's own `total` adds exports and losses
   and always equals total supply, so using it would show no gap at all.
3. **A possible recording change in 2023.** Private generation more than
   doubles in January 2023 and recorded losses step down at about the same
   time. Some of the growth in consumption may come from this.
4. **Provisional data.** DOSM marks its latest six months as provisional. This
   file runs to June 2026, so those months are outside 2018-2024. Any figure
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

## Design

The page layout follows the Minimalism & Swiss Style guidance from the
[UI/UX Pro Max skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill).
The font is Fira Sans, stored in `assets/fonts` under the SIL Open Font License
and copied into the page so it works offline. The palette is pine green and brass on a light
page; neighbouring colours were tested for colour-blind readers.

## References

All checked on 16 December 2026. The dashboard uses the same numbers.

1. Department of Statistics Malaysia (DOSM). *Monthly Electricity Consumption*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/electricity_consumption>
2. Bernama. *Chronology of MCO phases in the country*. news article; source of the MCO and Conditional MCO dates. <https://www.bernama.com/en/general/news.php?id=1920867>
3. Department of Statistics Malaysia (DOSM). *Monthly Electricity Supply*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/electricity_supply>
4. Department of Statistics Malaysia (DOSM). *Annual Final Energy Consumption by Commodity*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/energy_consumption_commodity>
5. Department of Statistics Malaysia (DOSM). *Annual Final Energy Consumption by Sector*. OpenDOSM data catalogue. <https://open.dosm.gov.my/data-catalogue/energy_consumption_sector>
6. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2018*. Table 16, PDF page 56; reserve margin formula, PDF page 81. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_20181.pdf>
7. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2019*. Table 16, PDF page 55. <https://www.st.gov.my/sites/default/files/2026-02/NEB_2019.pdf>
8. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2020*. Table 16, PDF page 55. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2020.pdf>
9. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2021*. Table 17, PDF page 57. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2021.pdf>
10. Suruhanjaya Tenaga (Energy Commission). *National Energy Balance 2022*. Table 17, PDF page 57; non-energy use definition, PDF page 85. <https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2022.pdf>
11. Suruhanjaya Tenaga (Energy Commission). *MyEnergyStats Energy Dashboard, figures for 2023*. copy archived 10 February 2025. <https://web.archive.org/web/20250210231731/https://myenergystats.st.gov.my/dashboard>
12. Suruhanjaya Tenaga (Energy Commission). *MyEnergyStats Energy Dashboard, figures for 2024*. copy archived 14 July 2025. <https://web.archive.org/web/20250714190220/https://myenergystats.st.gov.my/dashboard>
13. Tenaga Nasional Berhad (TNB). *Analyst Briefing, 4th Quarter FY2024*. PDF pages 6 and 28; confirms the 2024 Peninsular peak. <https://www.tnb.com.my/assets/quarterly_results/Analyst_Briefing_4QFY2024_Deck.pdf>
14. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2018*. PDF page 5. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_2018.pdf>
15. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2019*. PDF page 35. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_20191.pdf>
16. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2020*. PDF page 12. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_2020.pdf>
17. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2021*. PDF pages 16 and 17. <https://www.st.gov.my/sites/default/files/2026-02/ST_Annual_Report_2021_Compressed1.pdf>
18. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2022*. PDF pages 18 and 26. <https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan-ST_2022.pdf>
19. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2023*. PDF pages 24, 84 and 105. <https://www.st.gov.my/sites/default/files/2026-02/LaporanTahunan2023_0.pdf>
20. Suruhanjaya Tenaga (Energy Commission). *Annual Report 2024*. PDF page 27. <https://www.st.gov.my/sites/default/files/2026-09/Annual-Report-2024.pdf>
