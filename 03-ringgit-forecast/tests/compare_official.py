"""
compare_official.py  -  checks our raw files against BNM's official files.

Run from the 03-ringgit-forecast folder with:   python tests/compare_official.py
(it needs internet, so it is not part of run_all.py)

BNM = Bank Negara Malaysia. BNM publishes the same data in two places: the API
(Application Programming Interface) that we used, and files for download at
https://data.bnm.gov.my. BNM's guide to its API could not be opened, so this
check shows that we asked the API for the right series, in the right units.

It makes   output/tables/official_check.csv
"""

import io                          # lets pandas read a file held in memory
import sys                         # lets us point Python at the src folder
import urllib.request              # built-in tool for downloading
from pathlib import Path           # handles folder paths

import pandas as pd                # the main library for working with tables

# Let Python find the files in src/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import settings as s                           # our own choices
from load_clean import load_series, read       # step 2

FILES = "https://data.bnm.gov.my/dataset/"     # shown on every dataset page


def official(name):
    """Download one official file into memory. Nothing is saved."""
    # BNM's own example code sends "pandas" as the name of the program.
    request = urllib.request.Request(f"{FILES}{name}.parquet", headers={"User-Agent": "pandas"})
    with urllib.request.urlopen(request, timeout=60) as response:
        table = pd.read_parquet(io.BytesIO(response.read()))
    table["date"] = pd.to_datetime(table["date"])    # text -> real dates
    return table.set_index("date").sort_index()


def official_series():
    """The same series as ours, in the same units, from the official files."""
    rates = official("interbank_rates_daily")
    volumes = official("interbank_volume_daily")
    gold = official("kijang_emas_daily")
    traded = official("usd_interbank_intraday_daily")

    def overnight(table, market, column):
        """The overnight interbank numbers of one market."""
        keep = ((table["market"] == market) & (table["product"] == "interbank")
                & (table["tenure"] == "overnight"))
        return table.loc[keep, column]

    return {
        "usd": official("usd_reference_rate_daily")["rate"],
        "overnight": overnight(rates, "conventional", "rate"),
        "islamic": overnight(rates, "islamic", "rate"),
        "turnover": official("fx_turnover_daily")["value"] / 1e9,        # USD billion
        "swaps": official("interbank_swap_daily").groupby("date")["value"].sum() / 1e6,
        "gold": gold.loc[gold["weight"] == "one_oz", "selling"],
        "volume": overnight(volumes, "conventional", "value") / 1e6,     # RM million
        "opr": official("opr_decisions")["opr"],
        "traded_high": traded["high"],
        "traded_low": traded["low"],
    }


def main():
    """Compare every series, day by day, from 2015 to 2024."""
    ours = load_series()                             # from our raw files
    ours["opr"] = read("opr_decisions")["new_opr_level"]
    ours["traded_high"] = read("usd_intraday_range")["highest_rate"]
    ours["traded_low"] = read("usd_intraday_range")["lowest_rate"]
    rows = []                                        # collects the results
    for name, theirs in official_series().items():
        theirs = theirs.loc[str(s.DOWNLOAD_FROM):str(s.LAST_YEAR)].astype(float).dropna()
        mine = ours[name].astype(float).dropna()
        both = mine.index.intersection(theirs.index)       # days in both places
        gap = (mine[both] - theirs[both]).abs()
        rows.append({"series": name, "days_compared": len(both),
                     "only_in_api": len(mine.index.difference(theirs.index)),
                     "only_in_official_file": len(theirs.index.difference(mine.index)),
                     "days_different": int((gap > 1e-6).sum()),
                     "largest_difference": round(gap.max(), 6),
                     "different_days": " ".join(gap[gap > 1e-6].index.strftime("%Y-%m-%d"))})
    table = pd.DataFrame(rows)
    table.to_csv(s.TABLES / "official_check.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":     # true only when this file is run directly
    main()
