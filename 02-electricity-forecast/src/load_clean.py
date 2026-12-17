"""
load_clean.py  -  STEP 1: read the data, check it, line it up by month.

Electricity consumption comes from project 1's cleaned file. The economic
files are in this project's own data/raw folder.

Run from the 02-electricity-forecast folder with:   python src/load_clean.py

It makes   data/clean/monthly.csv          one row per month, one column per series
           output/tables/data_check.csv    missing values and date ranges

Words used in this file
  Parquet = a compressed table format; pandas reads it much like a CSV
  CSV     = Comma-Separated Values (a plain-text table)
  Series  = one column of numbers measured every month
"""

import sys                         # lets us stop the program with a message
import urllib.request              # built-in tool for downloading files

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py


def get_raw_file(name):
    """Return the path of one raw file, downloading it only if it is missing."""
    path = s.RAW / f"{name}.parquet"           # where the file should be
    if path.exists():                          # already there?
        return path                            # then use it untouched
    url = s.LINKS[name]                        # the official download link
    print(f"Downloading {url}")                # tell the user what is happening
    try:                                       # try something that may fail
        with urllib.request.urlopen(url, timeout=60) as response:
            content = response.read()          # read the whole file first
    except OSError as error:                   # no internet, site down, etc.
        sys.exit(f"Could not download it ({error}).\n"
                 f"Open {url} in a browser and save the file as {path}")
    s.RAW.mkdir(parents=True, exist_ok=True)   # make the folder if needed
    path.write_bytes(content)                  # save the file in one go
    return path                                # hand back its location


def read(name):
    """Read one raw file and turn its date column into real dates."""
    table = pd.read_parquet(get_raw_file(name))      # load the file
    table["date"] = pd.to_datetime(table["date"])    # text -> real dates
    return table


def read_electricity():
    """Read electricity consumption from project 1: one row per month + category."""
    if not s.ELECTRICITY.exists():                   # is project 1 there?
        sys.exit(f"{s.ELECTRICITY} is missing.\nDownload the whole repository, "
                 "not only this folder, or run load_clean.py in project 1 first.")
    # "round_trip" reads every decimal exactly as it was saved. The default is
    # faster, but can change the 16th digit, and we want identical results.
    table = pd.read_csv(s.ELECTRICITY, float_precision="round_trip")
    if set(table["unit"]) != {"MKWh"}:               # the unit we expect
        sys.exit("Electricity consumption is no longer in MKWh")
    table["date"] = pd.to_datetime(table["date"])    # text -> real dates
    return table


def one_series(table, column):
    """Return one column as a series labelled by month."""
    series = table.set_index("date")[column]         # dates become row labels
    if series.index.has_duplicates:                  # same month twice?
        sys.exit(f"{column}: a month appears twice")  # then something is wrong
    return series.sort_index().astype(float)         # oldest first, as decimals


def build_monthly():
    """Read every file and put them side by side, one row per month."""
    electricity = read_electricity()                 # from project 1
    # Turn the sector names into columns, so each month is a single row.
    wide = electricity.pivot(index="date", columns="category", values="value")

    ipi = read("ipi_1d")                             # IPI by section
    # "abs" = the index itself, not its growth. "C" = manufacturing.
    # We avoid the headline IPI because it includes electricity generation,
    # which is nearly the same thing as the number we are forecasting.
    ipi = ipi[(ipi["series"] == "abs") & (ipi["section"] == "C")]

    cpi = read("cpi_2d")                             # CPI by type of goods
    cpi = cpi[cpi["division"] == "overall"]          # keep the overall index

    trade = read("trade_headline")                   # trade in ringgit (RM)
    trade = trade[trade["series"] == "abs"]          # values, not growth

    labour = read("lfs_month")                       # labour force survey

    # DOSM's "local" row is electricity used inside Malaysia. DOSM's own
    # "total" row also adds exports and losses, so it is not consumption.
    monthly = pd.DataFrame({
        "total": wide["local"].astype(float),                  # MKWh
        "commercial": wide["local_commercial"].astype(float),  # MKWh
        "domestic": wide["local_domestic"].astype(float),      # MKWh
        "ipi_manufacturing": one_series(ipi, "index"),         # 2015 = 100
        "cpi": one_series(cpi, "index"),                       # 2010 = 100
        "exports": one_series(trade, "exports") / 1e9,         # RM billion
        "imports": one_series(trade, "imports") / 1e9,         # RM billion
        "unemployment": one_series(labour, "u_rate"),          # %
    })

    # A complete list of the months we expect: January 2018 to December 2024.
    # "MS" means "month start", because DOSM dates every month as day 01.
    months = pd.date_range(f"{s.FIRST_YEAR}-01-01", f"{s.LAST_YEAR}-12-01", freq="MS")
    # reindex keeps exactly those months. A missing month would become a blank
    # row, so it would be counted below and could not go unnoticed.
    return monthly.reindex(months).rename_axis("date")


def check(monthly):
    """Report missing values, then stop if anything is wrong."""
    report = pd.DataFrame({
        # The first and last month that have a value.
        "first_month": monthly.apply(lambda c: c.first_valid_index().strftime("%Y-%m")),
        "last_month": monthly.apply(lambda c: c.last_valid_index().strftime("%Y-%m")),
        "months": monthly.notna().sum(),       # how many months have a value
        "missing": monthly.isna().sum(),       # how many months are blank
        "lowest": monthly.min().round(2),      # quick check for silly values
        "highest": monthly.max().round(2),     # the same, at the top end
    }).rename_axis("series")
    if monthly.isna().any().any():             # any blank anywhere?
        sys.exit(f"Missing values found, nothing was filled in:\n{report}")
    if (monthly <= 0).any().any():             # none of these can be 0 or less
        sys.exit("A value is zero or negative")
    # The two sectors must add up to the total (allowing for tiny rounding).
    if not np.allclose(monthly["commercial"] + monthly["domestic"],
                       monthly["total"], rtol=0, atol=0.01):
        sys.exit("The two sectors do not add up to the total")
    return report


def main():
    """Run step 1 from start to finish."""
    for folder in (s.CLEAN, s.TABLES, s.CHARTS):     # make the output folders
        folder.mkdir(parents=True, exist_ok=True)
    monthly = build_monthly()                        # read and line up
    report = check(monthly)                          # check
    monthly.to_csv(s.CLEAN / "monthly.csv")          # save the tidy table
    report.to_csv(s.TABLES / "data_check.csv")       # save the check report
    print(report.to_string())                        # show it on screen


if __name__ == "__main__":     # true only when this file is run directly
    main()
