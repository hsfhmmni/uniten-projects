"""
load_clean.py  -  STEP 1 of 4: read the raw files, check them, save tidy CSVs.

Run from the 01-energy-dashboard folder with:   python src/load_clean.py

Words used in this file
  DOSM    = Department of Statistics Malaysia
  ST      = Suruhanjaya Tenaga (the Energy Commission)
  CSV     = Comma-Separated Values (a plain-text table)
  Parquet = a compressed table format; pandas reads it much like a CSV
  MKWh    = millions of kilowatt-hours (the same size as a gigawatt-hour)
  ktoe    = kilotonnes of oil equivalent (one unit for comparing all fuels)
  MW      = megawatts (power at one moment, not energy over time)
  "Long format" = one row per measurement, instead of one column per sector.
  SHA-256 = Secure Hash Algorithm, 256-bit: a fingerprint of a file. If even
            one character changes, the fingerprint changes.
"""

# ---------------------------------------------------------------- 1. IMPORTS
import datetime                    # gives today's date
import hashlib                     # makes the file fingerprints
import math                                    # checks that a number is a normal, finite number
import sys                         # lets us stop the program with a message
import urllib.request              # built-in tool for downloading files
from pathlib import Path           # handles folder paths on Windows/Mac/Linux

import pandas as pd                # the main library for working with tables

# --------------------------------------------------------------- 2. SETTINGS
ROOT = Path(__file__).resolve().parent.parent  # the 01-energy-dashboard folder
RAW = ROOT / "data" / "raw"                    # original files, never edited
CLEAN = ROOT / "data" / "clean"                # where tidy files are saved
TABLES = ROOT / "output" / "tables"            # tables of results and checks
DOWNLOADS = RAW / "downloads.csv"              # when each DOSM file was fetched
FIRST_YEAR, LAST_YEAR = 2018, 2024             # the years we keep

BASE_URL = "https://storage.data.gov.my/energy/"  # where DOSM stores files
REGIONS = ["Peninsular Malaysia", "Sabah", "Sarawak"]  # allowed region names

# One entry per DOSM file. "parts" lists ONLY the rows that should add up to
# "total". Subtotals such as "local" are left out, or we would count twice.
DATASETS = {
    "electricity_consumption": {
        "label_col": "sector",         # column holding the category names
        "value_col": "consumption",    # column holding the numbers
        "unit": "MKWh",                # unit of those numbers
        "time": "date",                # monthly data, so keep the full date
        "parts": ["local_commercial", "local_domestic", "exports", "losses"],
    },
    "electricity_supply": {
        "label_col": "sector",
        "value_col": "supply",
        "unit": "MKWh",
        "time": "date",
        # "distribution" is NOT a part: it repeats the total (checked below).
        "parts": ["local_public", "local_private", "imports"],
    },
    "energy_consumption_sector": {
        "label_col": "sector",
        "value_col": "consumption",
        "unit": "ktoe",
        "time": "year",                # annual data, so the year is enough
        "parts": ["residential", "commercial", "industrial", "transport",
                  "agriculture", "fishery", "non_energy"],
    },
    "energy_consumption_commodity": {
        "label_col": "commodity",      # this file says "commodity" for fuel
        "value_col": "consumption",
        "unit": "ktoe",
        "time": "year",
        "parts": ["petrol", "diesel", "fuel_oil", "lpg", "kerosene",
                  "jet_fuel", "refinery_gas", "non_energy", "natural_gas",
                  "coal_coke", "biodiesel", "electricity"],
    },
}


# -------------------------------------------------------------- 3. FUNCTIONS
def get_raw_file(name):
    """Return the path of a raw Parquet file, downloading it if missing."""
    path = RAW / f"{name}.parquet"             # where the file should be
    if path.exists():                          # already downloaded?
        return path                            # then use it untouched
    url = f"{BASE_URL}{name}.parquet"          # the web address of the file
    # Tell the person running it what is happening.
    print(f"Downloading {url}")
    try:                                       # try something that may fail
        with urllib.request.urlopen(url, timeout=60) as response:
            content = response.read()          # read the whole file first
        path.write_bytes(content)              # then save it in one go
        record_download(name)                  # note the date and fingerprint
    except OSError as error:                   # no internet, site down, etc.
        sys.exit(f"Could not download it ({error}).\n"
                 f"Open {url} in a browser and save the file as {path}")
    return path                                # hand back the location of the saved file


def fingerprint(path):
    """Return the SHA-256 fingerprint of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_download(name):
    """Write today's date and the new fingerprint into downloads.csv."""
    table = pd.read_csv(DOWNLOADS)
    row = table["file"] == f"{name}.parquet"       # the line for this file
    table.loc[row, "downloaded"] = datetime.date.today().isoformat()
    table.loc[row, "sha256"] = fingerprint(RAW / f"{name}.parquet")
    table.to_csv(DOWNLOADS, index=False, lineterminator="\n")


def check_fingerprint(name):
    """Stop if a raw file is not exactly the one that was downloaded."""
    table = pd.read_csv(DOWNLOADS).set_index("file")
    if fingerprint(RAW / f"{name}.parquet") != table.loc[f"{name}.parquet", "sha256"]:
        raise ValueError(f"{name}.parquet was changed after it was downloaded")


# The last month in each raw file, before we cut it down to 2018-2024.
SOURCE_ENDS = {}


def clean_dosm(name, info):
    """Turn one DOSM file into long format: time, category, value, unit."""
    path = get_raw_file(name)                  # download it if missing
    check_fingerprint(name)                    # make sure nobody edited it
    df = pd.read_parquet(path)                 # df = "data frame" (a table)

    # A "set" is a group of unique items; sets are easy to compare.
    # Stop early if DOSM has renamed a column, instead of guessing.
    needed = {"date", info["label_col"], info["value_col"]}
    if not needed <= set(df.columns):          # "<=" means "is a subset of"
        sys.exit(f"{name}: expected columns {needed}, found {list(df.columns)}")

    # Stop early if the category names are not exactly the ones we expect.
    known = set(info["parts"]) | {"total", "local", "distribution"}
    found = set(df[info["label_col"]])         # every label in the file
    # "|" joins two sets. First half: an expected label is missing.
    # Second half: the file has a label we have never seen.
    if not set(info["parts"]) | {"total"} <= found or not found <= known:
        sys.exit(f"{name}: category names have changed. Found {sorted(found)}")

    df["date"] = pd.to_datetime(df["date"])    # turn text into real dates
    # isna() finds blanks; any() asks "is there at least one?"
    if df["date"].isna().any():
        raise ValueError(f"{name}: missing date")  # stop with an error
    SOURCE_ENDS[name] = df["date"].max()      # remember where the file ends
    # True for each row whose year is from 2018 to 2024, otherwise False.
    in_range = df["date"].dt.year.between(FIRST_YEAR, LAST_YEAR)
    df = df[in_range]                          # keep 2018-2024 only

    # Build the tidy table with the same column names for every dataset.
    tidy = pd.DataFrame({
        "date": df["date"],
        "category": df[info["label_col"]],
        "value": df[info["value_col"]],
        "unit": info["unit"],                  # the same unit on every row
    })
    if info["time"] == "year":                 # annual file:
        tidy["date"] = tidy["date"].dt.year    # 2018-01-01 becomes 2018
        tidy = tidy.rename(columns={"date": "year"})  # so the column is called year
    # Sort by time, then by category, and number the rows from 0 again.
    return tidy.sort_values([info["time"], "category"]).reset_index(drop=True)


def require_keys(frame, columns, expected, name):
    """Check that each expected row appears exactly once, with none extra.

    A "key" is what identifies a row, such as (2020, "losses").
    """
    # Make a list of every row's key, taken from the identifying columns.
    keys = list(frame[columns].itertuples(index=False, name=None))
    # A set removes repeats, so a shorter set means a row was repeated.
    if len(keys) != len(set(keys)):
        raise ValueError(f"{name}: duplicate {columns}")
    actual = set(keys)                         # the keys that are really there
    # Subtracting sets shows what is only in one of them. [:3] shows just
    # the first three, so the error message stays short.
    if actual != expected:
        raise ValueError(f"{name}: missing {list(expected-actual)[:3]}, "
                         f"unexpected {list(actual-expected)[:3]}")


def validate_numbers(frame, name):
    """Check that every value is a real number and is not negative."""
    # "coerce" turns anything that is not a number into a blank.
    values = pd.to_numeric(frame["value"], errors="coerce")
    # Three tests: any blank? any infinite number? any number below zero?
    if values.isna().any() or not values.map(math.isfinite).all() or (values < 0).any():
        raise ValueError(f"{name}: missing, negative or non-finite measurement")
    frame["value"] = values                    # keep the checked numbers


def check_total(name, tidy, info):
    """Check one DOSM file is complete and its parts add up to its total.

    Returns the total for each period, so files can be compared later.
    """
    time = info["time"]                        # the time column: "date" or "year"
    labels = set(info["parts"]) | {"total"}    # categories every period needs
    # Monthly files also have subtotals, so expect those labels as well.
    if time == "date":
        labels.add("local")
        if name == "electricity_supply":
            labels.add("distribution")
        # "MS" = month start: the first day of all 84 months.
        periods = pd.date_range(f"{FIRST_YEAR}-01-01", f"{LAST_YEAR}-12-01", freq="MS")
    else:
        periods = range(FIRST_YEAR, LAST_YEAR + 1)  # 2018 to 2024 (the end is not included)
    # Expect every period (t) paired with every label (k).
    require_keys(tidy, [time, "category"], {(t, k) for t in periods for k in labels}, name)
    validate_numbers(tidy, name)               # no blanks or negative numbers
    # Pivot = one row per period and one column per category.
    wide = tidy.pivot(index=time, columns="category", values="value")
    gap = wide[info["parts"]].sum(axis=1) - wide["total"]  # parts minus total
    # One known gap: DOSM says the 2024 fuels may not add up exactly because
    # of rounding. Accept exactly -2 in that year only, and say so.
    if name == "energy_consumption_commodity" and 2024 in gap.index and gap.loc[2024] == -2:
        print("  2024 commodity components are 2 ktoe below the published total.")
        gap = gap.drop(2024)                   # leave 2024 out of the next check
    # 1e-6 means 0.000001. Computers store decimals with tiny errors, so we
    # allow that much and no more. abs() ignores plus or minus signs.
    if (gap.abs() > 1e-6).any():
        raise ValueError(f"{name}: component totals disagree at {gap[gap.abs()>1e-6].index.tolist()}")
    # Extra checks that only the monthly files need.
    if time == "date":
        # The first two parts should add up to the "local" subtotal.
        local = wide[info["parts"][:2]].sum(axis=1)
        if (local - wide["local"]).abs().max() > 1e-6:
            raise ValueError(f"{name}: local subtotal mismatch")
        # In the supply file, "distribution" should simply repeat the total.
        if "distribution" in wide and (wide["distribution"] - wide["total"]).abs().max() > 1e-6:
            raise ValueError(f"{name}: distribution differs from supply")
    return wide["total"]                       # used to compare one file with another


def compare_totals(a, b, name, known=None):
    """Check that two files agree on the total in every period.

    'known' lists differences already found in the published data.
    """
    delta = a - b                              # difference in each period
    # "known or {}" uses an empty list of exceptions when none were given.
    for year, difference in (known or {}).items():
        # Accept it only if it is exactly the difference we expect.
        if year in delta.index and delta.loc[year] == difference:
            print(f"  {year}: sector total exceeds commodity total by {difference} ktoe.")
            delta = delta.drop(year)           # explained, so remove it
    # Stop if the files cover different periods, or a gap is unexplained.
    if not a.index.equals(b.index) or (delta.abs() > 1e-6).any():
        raise ValueError(f"{name}: totals disagree across files")


def check_regions(regional, reports):
    """Check both hand-typed regional files and their sources."""
    years = range(FIRST_YEAR, LAST_YEAR + 1)   # 2018 to 2024
    full = {(r, y) for r in REGIONS for y in years}  # 3 regions x 7 years = 21 pairs
    # The published annual-report series has two regions and no Sabah 2024.
    covered = {(r, y) for r, y in full if r != "Sarawak" and (r, y) != ("Sabah", 2024)}
    # Run the same checks on both files. Each entry has: the table, its
    # source file's name, the (region, year) pairs expected, its measures.
    for data, stem, pairs, measures in [
        (regional, "st_regional_sources", full,
         ["peak_demand_mw", "installed_capacity_mw", "reserve_margin_pct"]),
        (reports, "st_annual_report_margins", covered, ["reserve_margin_pct"])
    ]:
        # Every region, year and measure must appear exactly once.
        require_keys(data, ["region", "year", "category"],
                     {(r, y, m) for r, y in pairs for m in measures}, stem)
        validate_numbers(data, stem)
        # Now open the file that says where each number came from.
        sources = pd.read_csv(RAW / f"{stem}.csv", encoding="utf-8-sig")
        require_keys(sources, ["region", "year"], pairs, stem)
        # Each row needs a source name, and a link that starts with https://.
        # The r"..." text is a pattern: https://, a site name, "/", then a page.
        if (sources["source"].fillna("").str.strip().eq("").any() or
                not sources["link"].str.fullmatch(r"https://[^/\s]+/\S+", na=False).all()):
            raise ValueError(f"{stem}: missing source or invalid URL")
    # Put capacity, peak and margin side by side for each region and year.
    wide = regional.pivot(index=["region", "year"], columns="category", values="value")
    # Reserve margin formula: (capacity - peak) / peak, as a percentage.
    margin = (wide["installed_capacity_mw"] / wide["peak_demand_mw"] - 1) * 100
    # Compare our calculation with the published margin, one row at a time.
    for key, diff in (margin - wide["reserve_margin_pct"]).abs().items():
        # key[1] is the year. Up to 2022 margins have one decimal place, so
        # rounding explains 0.05. Later ones are whole numbers, so allow 0.5.
        if diff > (0.05 if key[1] <= 2022 else 0.5) + 1e-6:
            raise ValueError(f"Regional margin exceeds published rounding at {key}")


def print_summary(name, tidy, time_col):
    """Print rows, date range, missing values, and missing periods."""
    print(f"  Rows      : {len(tidy)}")
    # The earliest and the latest period in the table.
    first, last = tidy[time_col].min(), tidy[time_col].max()
    if time_col == "date":                     # show monthly dates as YYYY-MM
        first, last = f"{first:%Y-%m}", f"{last:%Y-%m}"
    print(f"  Range     : {first} to {last}")
    print(f"  Missing   : {int(tidy['value'].isna().sum())} values")
    years = LAST_YEAR - FIRST_YEAR + 1                    # 7 years
    expected = years * 12 if time_col == "date" else years  # 84 months or 7
    # nunique() counts how many different periods there are.
    print(f"  Periods   : {tidy[time_col].nunique()} of {expected} expected")


def clean_regional():
    """Read the hand-filled ST file. Coverage is checked before export."""
    path = RAW / "st_regional.csv"
    measures = {"peak_demand_mw": "MW", "installed_capacity_mw": "MW",
                "reserve_margin_pct": "%"}     # column name -> its unit
    columns = ["region", "year", *measures]    # the five expected columns
    if not path.exists():                      # file missing? make a template
        path.write_text(",".join(columns) + "\n", encoding="utf-8")

    df = pd.read_csv(path, encoding="utf-8-sig")  # utf-8-sig copes with Excel
    df.columns = df.columns.str.strip()        # remove accidental spaces
    if not set(columns) <= set(df.columns):
        sys.exit(f"st_regional.csv needs these columns: {columns}")
    df = df[columns].dropna(how="all")         # ignore completely blank rows

    if not df.empty:                           # only check if there is data
        # Remove spaces typed by accident before or after the name.
        df["region"] = df["region"].astype(str).str.strip()
        wrong = sorted(set(df["region"]) - set(REGIONS))   # unknown names
        if wrong:
            sys.exit(f"st_regional.csv: unknown region {wrong}. Use {REGIONS}")
        # Turn the year into a number; anything else becomes a blank.
        df["year"] = pd.to_numeric(df["year"], errors="coerce")
        if df["year"].isna().any():
            sys.exit("st_regional.csv: every row needs a year, such as 2023")
        # "% 1" gives the part after the decimal point, so 2020.5 is refused.
        if (df["year"] % 1 != 0).any():
            raise ValueError("Regional years must be whole numbers")
        df["year"] = df["year"].astype(int)    # store as a whole number
        df = df[df["year"].between(FIRST_YEAR, LAST_YEAR)]  # keep 2018-2024 only
        # The same region and year must not be typed twice.
        if df.duplicated(["region", "year"]).any():
            sys.exit("st_regional.csv: a region and year appear twice")

        for col in measures:                   # clean each number column
            # Allow numbers typed as "1,234" or "36.4%".
            text = df[col].astype(str).str.replace(",", "").str.strip()
            number = pd.to_numeric(text.str.rstrip("%"), errors="coerce")
            typed = df[col].notna()            # cells that were not blank
            # Something was typed, but it could not be read as a number.
            if (typed & number.isna()).any():
                sys.exit(f"st_regional.csv: {col} contains text, not a number")
            if col.endswith("_mw"):            # ST shows 0.00 for "no data"
                zero = number <= 0             # True where the number is zero or less
                if zero.any():
                    print(f"  WARNING   : {col}: {zero.sum()} zero(s) "
                          "treated as missing")
                number = number.mask(zero)     # replace the zeros with blanks
            df[col] = number                   # put the cleaned numbers back

        # Compare the typed margin with the textbook formula. This is only a
        # warning to catch typing slips: the typed number is never changed.
        peak, cap = df["peak_demand_mw"], df["installed_capacity_mw"]
        formula = (cap - peak) / peak * 100
        for i in df.index[(formula - df["reserve_margin_pct"]).abs() > 3]:
            print(f"  WARNING   : {df.region[i]} {df.year[i]}: margin typed as "
                  f"{df.reserve_margin_pct[i]}%, formula gives {formula[i]:.1f}%")

    # Melt = turn the three number columns into long format.
    tidy = df.melt(id_vars=["region", "year"], value_vars=list(measures),
                   var_name="category", value_name="value")
    tidy["unit"] = tidy["category"].map(measures)         # look up each unit
    # Sort the rows so the saved file is always in the same order.
    return tidy.sort_values(["region", "year", "category"])


def clean_report_margins():
    """Read the second set of reserve margins, from ST's annual reports."""
    path = RAW / "st_annual_report_margins.csv"
    columns = ["region", "year", "reserve_margin_pct"]    # columns we need
    if not path.exists():                      # optional file: allow none
        return pd.DataFrame(columns=["region", "year", "category", "value",
                                     "unit"])
    df = pd.read_csv(path, encoding="utf-8-sig")[columns]
    wrong = sorted(set(df["region"]) - set(REGIONS))      # unknown names
    if wrong or df.isna().any().any():
        sys.exit(f"{path.name}: blank cells, or unknown regions {wrong}")
    # Keep 2018-2024, then use the same column names as the other tables.
    df = df[df["year"].between(FIRST_YEAR, LAST_YEAR)]
    tidy = df.rename(columns={"reserve_margin_pct": "value"})
    tidy.insert(2, "category", "reserve_margin_pct")      # what it measures
    tidy["unit"] = "%"                         # reserve margins are percentages
    return tidy


def clean_disagreements(regional):
    """Read and check the hand-typed list of places where sources disagree."""
    path = RAW / "source_disagreements.csv"
    table = pd.read_csv(path)
    if table.isna().any().any():                   # every cell must be filled
        raise ValueError(f"{path.name}: a cell is blank")
    validate_numbers(table, path.name)
    if not set(table["used"]) <= {"yes", "no"}:
        raise ValueError(f"{path.name}: the used column must be yes or no")
    # The value we say we use must be the value the dashboard really uses.
    real = regional.set_index(["region", "year", "category"])["value"]
    for _, row in table[table["used"] == "yes"].iterrows():
        if row["value"] != real.loc[(row["region"], row["year"], row["measure"])]:
            raise ValueError(f"{path.name}: {row['source']} is marked as used, but "
                             "st_regional.csv has a different value")
    # Each topic needs a value we use and a value we do not.
    for topic, rows in table.groupby("topic"):
        if set(rows["used"]) != {"yes", "no"}:
            raise ValueError(f"{path.name}: {topic} does not compare two values")
    return table


def save_data_check(frames):
    """Save one line per clean file: size, range, missing values, extremes."""
    rows = []
    for name, frame in frames.items():
        time = "date" if "date" in frame else "year"      # monthly or annual
        first, last = frame[time].min(), frame[time].max()
        if time == "date":
            first, last = f"{first:%Y-%m}", f"{last:%Y-%m}"
        source_end = SOURCE_ENDS.get(name)                # DOSM files only
        style = "%Y-%m" if time == "date" else "%Y"       # month or year
        rows.append({
            "file": f"{name}.csv", "rows": len(frame),
            "first": first, "last": last,
            "missing": int(frame["value"].isna().sum()),
            "units": " and ".join(sorted(frame["unit"].unique())),
            "source_file_ends": "" if source_end is None else source_end.strftime(style),
        })
    TABLES.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(TABLES / "data_check.csv", index=False,
                              lineterminator="\n")


# ----------------------------------------------------------- 4. MAIN PROGRAM
def main():
    """Run every step in order. Files are saved only if all checks pass."""
    RAW.mkdir(parents=True, exist_ok=True)     # make the folders if missing
    CLEAN.mkdir(parents=True, exist_ok=True)
    # Two empty dictionaries: the clean tables, and each file's totals.
    frames, totals = {}, {}
    for name, info in DATASETS.items():        # repeat for all four files
        frames[name] = clean_dosm(name, info)  # clean it
        totals[name] = check_total(name, frames[name], info)  # test it
        print_summary(name, frames[name], info["time"])  # describe it
    # DOSM's consumption total includes exports and losses, so it should
    # equal total supply in every month.
    compare_totals(totals["electricity_consumption"], totals["electricity_supply"], "monthly electricity")
    # Annual energy should have the same total by sector and by fuel. Three
    # years differ by 1 ktoe in the published files, so those are allowed.
    compare_totals(totals["energy_consumption_sector"], totals["energy_consumption_commodity"], "annual energy",
                   {2019: 1, 2021: 1, 2022: 1})
    # The two regional files that were typed in by hand.
    frames["st_regional"] = clean_regional()
    frames["st_annual_report_margins"] = clean_report_margins()
    check_regions(frames["st_regional"], frames["st_annual_report_margins"])
    frames["source_disagreements"] = clean_disagreements(frames["st_regional"])
    # Everything passed, so save each table as a CSV without row numbers.
    for name, frame in frames.items():
        frame.to_csv(CLEAN / f"{name}.csv", index=False)
    save_data_check(frames)                    # the summary table
    print(f"\nSaved tidy files in {CLEAN}")


if __name__ == "__main__":                     # run only when started directly
    main()
