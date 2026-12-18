# Data card

A data card is a fact sheet for data. It says where it came from, what it covers, what was checked and what is
wrong with it. This one covers every cleaned dataset in the three projects.

**Words used here:** DOSM is the Department of Statistics Malaysia. TNB is Tenaga Nasional Berhad. CSV means
comma-separated values, a plain-text table. MKWh is millions of kilowatt-hours, ktoe is kilotonnes of oil
equivalent, and MW is megawatts. CC BY 4.0 is the Creative Commons Attribution 4.0 licence, which means the data is free to use and
share if the source is credited.

## At a glance

The files are in [data/clean](data/clean). None has a missing value. The sizes and dates come from
[data_check.csv](output/tables/data_check.csv).

| File | Rows | Range | Units | Source | Used by |
|---|---|---|---|---|---|
| `electricity_consumption.csv` | 504 | 2018-01 to 2024-12 | MKWh a month | DOSM | Projects 1 and 2 |
| `electricity_supply.csv` | 504 | 2018-01 to 2024-12 | MKWh a month | DOSM | Project 1 |
| `energy_consumption_sector.csv` | 56 | 2018 to 2024 | ktoe a year | DOSM | Project 1 |
| `energy_consumption_commodity.csv` | 91 | 2018 to 2024 | ktoe a year | DOSM | Project 1 |
| `st_regional.csv` | 63 | 2018 to 2024 | MW and % | Energy Commission, typed by hand | Project 1 |
| `st_annual_report_margins.csv` | 13 | 2018 to 2024 | % | Energy Commission, typed by hand | Project 1 |
| `source_disagreements.csv` | 10 | 2022 to 2024 | MW and % | Energy Commission and TNB, typed by hand | Project 1 |

## The four DOSM files

**Source pages:** [electricity consumption](https://open.dosm.gov.my/data-catalogue/electricity_consumption),
[electricity supply](https://open.dosm.gov.my/data-catalogue/electricity_supply),
[energy by sector](https://open.dosm.gov.my/data-catalogue/energy_consumption_sector) and
[energy by fuel](https://open.dosm.gov.my/data-catalogue/energy_consumption_commodity).

**Downloaded:** first on 16 December 2026. The monthly refresh can replace the files, so the date, link and
fingerprint of each current copy are in [downloads.csv](data/raw/downloads.csv).

**Licence:** CC BY 4.0, stated on each source page.

**Checks passed**

- Every month or year from 2018 to 2024 is there once, with every category and no blanks.
- No value is negative.
- The parts add up to the published total, within 0.000001, apart from the differences listed below.
- Total supply equals electricity used in Malaysia plus exports and losses, in every month.
- Every clean figure equals the published figure. Nothing was changed or filled in.

**Known problems**

| File | Problem |
|---|---|
| Both monthly files | DOSM marks its latest six months as provisional. They are after 2024, so they are not used |
| Both monthly files | A possible recording change in January 2023: private generation went from 190 to 520 MKWh in a month, and recorded losses from 11.2% of supply in 2022 to 7.6% in 2023 |
| `electricity_consumption.csv` | Commercial includes industry and mining, and domestic includes public lighting. Its `total` includes exports and losses, so the projects use `local` |
| `energy_consumption_commodity.csv` | The 2024 fuels add up to 2 ktoe less than the published total |
| Both annual files | The total by sector is 1 ktoe more than the total by fuel in 2019, 2021 and 2022 |
| Both annual files | Their electricity figures do not match the monthly files, so the two should not be mixed |

## The three hand-typed files

**Sources:** National Energy Balance 2018 to 2022, Annual Reports 2018 to 2024 and the MyEnergyStats website
of the Energy Commission (Suruhanjaya Tenaga), and a TNB results briefing. The link and page for each row are in
[st_regional_sources.csv](data/raw/st_regional_sources.csv),
[st_annual_report_margins.csv](data/raw/st_annual_report_margins.csv) and
[source_disagreements.csv](data/raw/source_disagreements.csv). The full references are in
[DETAILS.md](DETAILS.md#11-references).

**Collected:** 16 December 2026. The disagreements list was made and checked on 17 December 2026.

**The licence is not an open one.** The National Energy Balance 2022 and Annual Report 2024 (both on PDF page 4) say
all rights are reserved, that reproduction needs written consent, and that excerpts should be credited
to the Energy Commission as the source. No licence was found on the MyEnergyStats disclaimer page or in the TNB briefing.
These files hold individual figures with their source, not copies of the reports. Anyone who wants to reuse them
more widely should ask the Energy Commission or TNB first.

**Checks passed**

- Every expected region and year is there once, with a source and a link.
- Each published reserve margin in `st_regional.csv` matches the one calculated from its capacity and peak,
  within rounding.
- Every value marked as used in `source_disagreements.csv` is the value in `st_regional.csv`.

**Known problems**

- The figures were typed by hand, so a typing error is possible.
- The source changes after 2022, and so does the meaning of capacity, which is available capacity up to 2022 and installed
  capacity after that.
- The official sources disagree. See [DETAILS.md](DETAILS.md#4-where-the-official-sources-disagree).
- The Annual Reports have no Sarawak figures, and no 2024 figure was found for Sabah.

## Data that belongs to the other projects

| File | Rows | Range | What it holds | Source and licence | Downloaded | Full notes |
|---|---|---|---|---|---|---|
| Project 2, `monthly.csv` | 84 | 2018-01 to 2024-12 | Electricity from this project, with five economic indicators | DOSM, CC BY 4.0 | Indicators: 17 December 2026 | [README](../02-electricity-forecast/README.md#data) |
| Project 2, `drivers.csv` | 84 | 2018-01 to 2024-12 | Temperature, working days and Ramadan | Open-Meteo and ERA5, CC BY 4.0. Public holiday and Ramadan dates from two sources that agree | 17 December 2026 | [sources.csv](../02-electricity-forecast/data/raw/sources.csv) |
| Project 3, `daily.csv` | 2,083 | 2016-06-20 to 2024-12-31 | Exchange rate, interest rates, currency trading and gold | Bank Negara Malaysia, [its terms of use](https://data.bnm.gov.my/terms-of-use) | 17 December 2026 | [DETAILS](../03-ringgit-forecast/DETAILS.md#5-the-data) |
