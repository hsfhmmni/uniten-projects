"""
load_clean.py  -  STEP 2: read the raw answers, check them, line them up by day.

Run from the 03-ringgit-forecast folder with:   python src/load_clean.py
(download.py must be run first)

It makes   data/clean/daily.csv             one row per trading day
           output/tables/data_check.csv     missing days and filled values
           output/tables/class_balance.csv  how often the rate rose, by year
           output/tables/source_check.csv   other counts quoted in DETAILS.md

A "trading day" is a day on which BNM published a reference rate, apart from
the two days in settings.py that cannot be right.
"""

import json                        # turns JSON text into Python lists
import sys                         # lets us stop the program with a message

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py


def read(name, date_column="date"):
    """Read one raw file: one JSON answer per line, all joined into one table."""
    rows = []                                        # collects every day
    for line in (s.RAW / f"{name}.jsonl").read_text(encoding="utf-8").splitlines():
        rows += json.loads(line)["data"]             # the days in this answer
    table = pd.DataFrame(rows)
    table["date"] = pd.to_datetime(table[date_column])   # text -> real dates
    if table["date"].duplicated().any():             # the same day twice?
        sys.exit(f"{name}: a day appears twice")     # then something is wrong
    return table.set_index("date").sort_index()      # oldest first


def load_series():
    """Pick the one number we need from each raw file."""
    swaps = read("interbank_swap")                   # one column per length
    gold = read("kijang_emas", "effective_date")     # one column per coin size
    return {
        "usd": read("usd_reference_rate")["rate"],              # MYR per USD
        "overnight": read("interbank_rates")["overnight"],      # % a year
        "islamic": read("islamic_rates")["overnight"],          # % a year
        "turnover": read("fx_turnover")["total_sum"],           # USD billion
        "swaps": swaps.sum(axis=1),                             # USD million
        # The selling price of the one-ounce coin, in ringgit.
        "gold": gold["one_oz"].map(lambda prices: prices["selling"]),
        # Not a feature, but the brief asks for it, so it is checked too.
        "volume": read("interbank_volumes")["overnight"],       # RM million
    }


def trading_days(rate):
    """Check every reference rate. Return the days of the study, and how many
    of their rates could be compared with that day's traded range."""
    rate = rate.loc[s.FIRST_DAY:s.LAST_DAY]
    for day in s.EXCLUDED_DAYS:                      # the two known bad days
        if pd.Timestamp(day) not in rate.index:      # has BNM corrected it?
            sys.exit(f"{day} is no longer in the raw file: review EXCLUDED_DAYS")
    rate = rate.drop(pd.to_datetime(list(s.EXCLUDED_DAYS)))
    if (rate <= 0).any() or rate.isna().any():       # a rate must be above zero
        sys.exit("A reference rate is missing, zero or negative")
    weekend = rate.index[rate.index.day_of_week >= 5]     # 5 = Saturday
    if len(weekend):                                 # the market is closed then
        sys.exit(f"Reference rate on a weekend: {list(weekend)}")
    # An average of the day's trades must lie between the lowest and the
    # highest trade of that day. (Days without a published range are skipped.)
    traded = read("usd_intraday_range").reindex(rate.index)
    outside = ((rate > traded["highest_rate"] + s.RANGE_TOLERANCE)
               | (rate < traded["lowest_rate"] - s.RANGE_TOLERANCE))
    if outside.any():
        sys.exit(f"Reference rate outside the day's traded range:\n{rate[outside]}")
    closed = rate.index.to_series().diff().dt.days.max()  # longest break
    if closed > s.LONGEST_CLOSURE:                   # longer than any holiday?
        sys.exit(f"A gap of {closed} days in the reference rate")
    return rate.index, int(traded["highest_rate"].notna().sum())


def count_sources(days, checked):
    """Count a few facts about the raw files that the write-up mentions."""
    rates = read("interbank_rates").reindex(days)    # the interbank rates
    return pd.DataFrame([
        {"item": "reference rates checked against the traded range", "count": checked},
        {"item": "reference rates with no traded range", "count": len(days) - checked},
        {"item": "trading days without a 1-week rate", "count": rates["1_week"].isna().sum()},
        {"item": "trading days without a 1-month rate", "count": rates["1_month"].isna().sum()}])


def line_up(series, days):
    """Put one series on the trading days, filling gaps from EARLIER days only."""
    on_days = series.astype(float).reindex(days)     # blank where missing
    blank = on_days.isna()                           # remember the blank days
    # ffill = "forward fill": repeat the last known value. It can only look
    # back, never ahead.
    filled = on_days.ffill()
    # Count the longest run of blanks in a row. (~blank).cumsum() gives every
    # run of blanks its own number.
    longest = int(blank.groupby((~blank).cumsum()).sum().max())
    return filled, {"trading_days": len(days), "missing": int(blank.sum()),
                    "filled_from_earlier": int((blank & filled.notna()).sum()),
                    "longest_run": longest,
                    "missing_days": " ".join(days[blank].strftime("%Y-%m-%d")),
                    "lowest": filled.min(), "highest": filled.max()}


def add_policy_rate(daily):
    """Add the OPR level, the last decision, and which days had a decision."""
    decisions = read("opr_decisions")                # one row per decision
    # For each trading day, look up the latest decision made by that day.
    latest = decisions.reindex(daily.index, method="ffill")
    daily["opr"] = latest["new_opr_level"].astype(float)          # % a year
    # The direction of the latest decision: 1 = hike, -1 = cut, 0 = hold.
    change = latest["change_in_opr"]
    daily["opr_move"] = (change > 0).astype(float) - (change < 0).astype(float)
    # 1 on the first trading day that knows about a new decision, otherwise 0.
    # (Two decisions fell on days without a reference rate, so they count from
    # the next trading day.) Only used to make the fake decisions later.
    number = decisions.index.searchsorted(daily.index, side="right")   # how many so far
    daily["opr_decision"] = (pd.Series(number, index=daily.index).diff() > 0).astype(int)


def class_balance(rate):
    """How often was the rate higher 5 trading days later? One row per year."""
    later = rate.shift(-s.HORIZON)                   # the rate 5 rows further on
    known = later.notna()                            # the last 5 have no answer
    up = (later > rate)[known]                       # True = higher
    table = up.groupby(up.index.year).agg(days="size", up_days="sum")
    table.loc["all"] = table.sum()                   # a total at the bottom
    table["up_pct"] = (100 * table["up_days"] / table["days"]).round(1)
    return table.rename_axis("year")


def main():
    """Run step 2 from start to finish."""
    for folder in (s.CLEAN, s.TABLES, s.CHARTS):     # make the output folders
        folder.mkdir(parents=True, exist_ok=True)
    series = load_series()                           # read
    days, checked = trading_days(series["usd"])      # check the reference rate
    count_sources(days, checked).to_csv(s.TABLES / "source_check.csv", index=False)
    columns, report = {}, {}                         # collect the results
    for name, values in series.items():              # line up the others
        columns[name], report[name] = line_up(values, days)
        if columns[name].isna().any() or (columns[name] <= 0).any():
            sys.exit(f"{name}: a blank, zero or negative value is left")
    daily = pd.DataFrame(columns).rename_axis("date")
    add_policy_rate(daily)
    daily.to_csv(s.CLEAN / "daily.csv")              # save the tidy table
    check = pd.DataFrame(report).T.rename_axis("series")
    check.to_csv(s.TABLES / "data_check.csv")        # save the check report
    balance = class_balance(daily["usd"])
    balance.to_csv(s.TABLES / "class_balance.csv")
    print(check.drop(columns="missing_days").to_string())     # show on screen
    print(balance.to_string())


if __name__ == "__main__":     # true only when this file is run directly
    main()
