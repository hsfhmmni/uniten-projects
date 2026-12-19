# Data card · Malaysia’s energy use and economy

**Purpose.** Study associations and simulated forecasts using published aggregates. The unit of observation is a year, month or country-year. The records cannot identify individual households, businesses or causal effects.

## National accounts · 45 years from 1980 through 2024

| Variable | Origin and meaning | Unit |
|---|---|---|
| Y | [Department of Statistics Malaysia real gross domestic product](https://storage.dosm.gov.my/gdp/gdp_gni_annual_real.csv), absolute series | Millions of 2015 ringgit |
| P | [Population](https://storage.dosm.gov.my/population/population_malaysia.csv), both sexes, overall age and ethnicity | Thousands multiplied by 1,000 to count people |
| E and S | [Project 1](../01-energy-dashboard/) national final energy totals by commodity and sector from Malaysia’s published energy accounts | Thousand tonnes of oil equivalent |
| X | Electricity within the commodity account | Thousand tonnes of oil equivalent |

Retain non-energy uses in the published totals. The two accounts disagree in 28 years. Flag 1990–1996, 2011 and 2017 for sensitivity checks. When a change touches a flagged endpoint, remove the pair without connecting across the gap. Flag the 2012 fishery reporting change and the 2024 component sum two units below the commodity total. Do not infer zero real consumption from early category zeros. No interpolation or manual repairs. National energy intensity uses E/Y or S/Y. The dashboard multiplies by 1,000 to report tonnes per million ringgit.

## Monthly activity · 84 months from January 2018 through December 2024

[Project 1 clean electricity](../01-energy-dashboard/data/clean/electricity_consumption.csv) is the single consumption source. Check raw totals against the cleaned file. Local consumption excludes exports and equals commercial plus domestic. One million kilowatt-hours equals one gigawatt-hour. Commercial includes industrial and mining activity. Domestic includes public lighting. These groups cannot identify factories or household meters separately.

[Project 2 monthly inputs](../02-electricity-forecast/data/clean/monthly.csv) supply the manufacturing industrial production index. [Calendar and weather](../02-electricity-forecast/data/clean/drivers.csv) supply temperature in degrees Celsius, working-day counts and the fraction of the month in Ramadan. Use Open-Meteo’s ERA5 reanalysis only, credited to [Zippenfenig, 2023](https://doi.org/10.5281/zenodo.7970649) and [Hersbach and colleagues](https://doi.org/10.24381/cds.adbb2d47). Weather is modelled. Calendar counts are controls.

Use year-on-year percentage changes for the four positive level series and simple twelve-month differences for controls. This yields 72 aligned observations. The suspected January 2023 reporting change is unconfirmed. Recent monthly releases can be provisional for six months. The upstream refresh can add later rows, so dates are fixed explicitly. Preserve the original raw files.

## Forecast expectations · 20 annual targets

Use the [International Monetary Fund historical World Economic Outlook workbook](https://data.imf.org/-/media/iData/External-Storage/Documents/D2AC2BB4C12C4A8CB2B6DAF1159263EB/en/WEOhistorical.xlsx). For target year y, select country MYS and the previous autumn’s F{y−1}ngdp_rpch column. Convert percent f to 100 ln(1 + f/100). The [release evidence](PREPARATION.md) documents the editions. Historical energy and national accounts can contain revisions. The simulation does not recover every original release.

## Regional comparison · 204 country-years, 1990–2023

Use the [World Development Indicators archive](https://databankfiles.worldbank.org/public/ddpext_download/WDI_CSV.zip) for Malaysia, Indonesia, Thailand, the Philippines, Viet Nam and Singapore. Require all 1,020 cells positive, finite and unique.

| Indicator | Use |
|---|---|
| EG.USE.PCAP.KG.OE | Primary energy per person, kilograms of oil equivalent |
| EG.USE.ELEC.KH.PC | Electricity per person, kilowatt-hours |
| NY.GDP.PCAP.PP.KD | Real output per person in constant 2021 international dollars at purchasing power parity |
| SP.POP.TOTL | Population to reconstruct national use |
| NY.GDP.MKTP.KD | Real output in constant 2015 United States dollars for domestic growth slopes |

Divide each per-person use series by per-person output and multiply by 1,000 for intensity. The peer median weights countries equally. Primary and final energy measure different stages. Keep the international and domestic series separate.

## Provenance and reuse

[Input manifest](validation/phase5-manifest.json) · [Preparation code](src/prepare.py) · [Table dictionary and release evidence](PREPARATION.md) · [Project 1 source ledger](../01-energy-dashboard/data/raw/downloads.csv)

The manifest records source fingerprints and 14 prepared table hashes. Live files can change. Stop the affected analysis if fingerprints differ and document any revision. The two Department of Statistics downloads are recorded under Creative Commons Attribution 4.0. Retain attribution and consult the [Fund’s terms](https://www.imf.org/en/About/copyright-and-terms) and [World Bank dataset terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) for redistribution. The repository provides code and results. It does not grant a blanket licence over upstream data.

## Publication credits

* The [Malaysian monthly electricity series](https://open.dosm.gov.my/data-catalogue/electricity_consumption) credits the Energy Commission and Department of Statistics Malaysia. See [Project 2’s source records](../02-electricity-forecast/data/raw/sources.csv) for manufacturing and calendar inputs. [Open-Meteo](https://open-meteo.com/en/license) supplies weather data under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Weather and calendar differences and all fitted estimates are project calculations.
* The International Energy Agency supplies the [electricity](https://data.worldbank.org/indicator/EG.USE.ELEC.KH.PC) and [primary energy](https://data.worldbank.org/indicator/EG.USE.PCAP.KG.OE) indicators through World Development Indicators. Their catalogue entries list Creative Commons Attribution 4.0. Hasif Hammani Mohd Alizam calculated changes, intensities, comparisons and forecasts. No endorsement is implied.
* The International Monetary Fund is the source of the historical World Economic Outlook projections. We convert published percentages to log growth for the annual model. The downloaded workbook is not included in the presentation.
* [Public Sans](../02-electricity-forecast/assets/fonts/OFL.txt) uses the SIL Open Font License 1.1. The [Taste Skill background](../framework/page/LICENSE-taste-skill.txt) is credited to Leonxlnx under the MIT licence. Both notices accompany the standalone dashboard. The presentation uses Liberation Sans by name and does not distribute a standalone font file.
* These notices apply to their respective sources. No new licence is assigned to the author’s own code or text.
