"""
disagreements.py  -  STEP 2 of 4: compare the official sources with each other.

Run from the 01-energy-dashboard folder with:   python src/disagreements.py
(Run load_clean.py first.)

It saves four tables in output/tables. The dashboard, README.md and DETAILS.md
take their numbers from these tables:
  sabah_margins.csv    Sabah's reserve margin in two official series, by year
  neb2022_margins.csv  the 2022 National Energy Balance: its text and its table
  peak_2024.csv        the 2024 peak demand in four official places
  january_2023.csv     the sudden change in the monthly data

Words used in this file
  Reserve margin = spare generating capacity, as a percentage of peak demand
  MW   = megawatts (power at one moment)
  MKWh = millions of kilowatt-hours (energy over a month or a year)
  NEB  = National Energy Balance, a yearly report by the Energy Commission
"""

import re                              # finds patterns in text
from pathlib import Path               # handles folder paths

import pandas as pd                    # tables

ROOT = Path(__file__).resolve().parent.parent      # 01-energy-dashboard folder
RAW = ROOT / "data" / "raw"                        # typed files and sources
CLEAN = ROOT / "data" / "clean"                    # tidy files from step 1
TABLES = ROOT / "output" / "tables"                # where our tables go


def page_of(source):
    """Pick the page out of a source, for example 'PDF page 56'."""
    found = re.search(r"PDF pages? [\d and,]*\d", source)
    return found.group(0) if found else "web page"


def sabah_margins():
    """Sabah's reserve margin, year by year, in both official series."""
    # The main series: National Energy Balance, then the archived dashboard.
    main = pd.read_csv(CLEAN / "st_regional.csv")
    main = main[(main["region"] == "Sabah") & (main["category"] == "reserve_margin_pct")]
    main = main.set_index("year")["value"]
    where = pd.read_csv(RAW / "st_regional_sources.csv")
    where = where[where["region"] == "Sabah"].set_index("year")["source"]
    # The second series: the Energy Commission's annual reports.
    reports = pd.read_csv(RAW / "st_annual_report_margins.csv")
    reports = reports[reports["region"] == "Sabah"].set_index("year")

    table = pd.DataFrame({"main_pct": main, "annual_report_pct": reports["reserve_margin_pct"]})
    # How many percentage points higher the main series is. 2024 stays blank,
    # because there is no annual report figure for that year.
    table["gap_points"] = (table["main_pct"] - table["annual_report_pct"]).round(1)
    table["main_location"] = where.map(page_of)
    table["annual_report_location"] = reports["source"].map(page_of)
    return table.rename_axis("year").reset_index()


def neb2022_margins():
    """What the 2022 National Energy Balance says in its text and its table."""
    rows = pd.read_csv(CLEAN / "source_disagreements.csv")
    rows = rows[rows["topic"] == "neb2022"]
    table = pd.DataFrame({
        "text_pct": rows[rows["used"] == "no"].set_index("region")["value"],
        "table_pct": rows[rows["used"] == "yes"].set_index("region")["value"],
    })
    # Work the margin out again from the capacity and peak in the same table:
    # (capacity - peak) / peak, as a percentage.
    data = pd.read_csv(CLEAN / "st_regional.csv")
    data = data[data["year"] == 2022].pivot(index="region", columns="category", values="value")
    table["formula_pct"] = ((data["installed_capacity_mw"] / data["peak_demand_mw"] - 1)
                            * 100).round(1)
    return table.reset_index()


def peak_2024():
    """The 2024 Peninsular peak in each source, and its growth since 2023."""
    rows = pd.read_csv(CLEAN / "source_disagreements.csv")
    rows = rows[rows["topic"] == "peak2024"]
    data = pd.read_csv(CLEAN / "st_regional.csv")
    before = data[(data["region"] == "Peninsular Malaysia") & (data["year"] == 2023)
                  & (data["category"] == "peak_demand_mw")]["value"].iloc[0]
    table = rows[["source", "location", "reference", "value", "used"]].copy()
    table["growth_since_2023_pct"] = ((table["value"] / before - 1) * 100).round(1)
    return table


def january_2023():
    """Private generation and recorded losses, before and after January 2023."""
    def wide(name):                                # one column per category
        table = pd.read_csv(CLEAN / f"{name}.csv", parse_dates=["date"])
        return table.pivot(index="date", columns="category", values="value")
    use, supply = wide("electricity_consumption"), wide("electricity_supply")
    dec, jan = pd.Timestamp(2022, 12, 1), pd.Timestamp(2023, 1, 1)
    # Losses as a share of supply, so that growth does not affect them.
    loss_month = use["losses"] / supply["total"] * 100
    by_year = supply.index.year
    loss_year = (use["losses"].groupby(by_year).sum()
                 / supply["total"].groupby(by_year).sum() * 100)
    private_year = supply["local_private"].groupby(by_year).sum()
    return pd.DataFrame([
        ["Private generation", "month", "MKWh", supply.loc[dec, "local_private"],
         supply.loc[jan, "local_private"]],
        ["Private generation", "year", "MKWh", private_year[2022], private_year[2023]],
        ["Losses, share of supply", "month", "%", loss_month[dec], loss_month[jan]],
        ["Losses, share of supply", "year", "%", loss_year[2022], loss_year[2023]],
    ], columns=["measure", "period", "unit", "before", "after"]).round(1)


def main():
    """Build the four tables and save them."""
    TABLES.mkdir(parents=True, exist_ok=True)
    for make in (sabah_margins, neb2022_margins, peak_2024, january_2023):
        table = make()                             # run one function above
        table.to_csv(TABLES / f"{make.__name__}.csv", index=False, lineterminator="\n")
        print(f"\n{make.__name__}\n{table.to_string(index=False)}")


if __name__ == "__main__":             # true only when this file is run directly
    main()
