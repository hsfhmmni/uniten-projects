"""
settings.py  -  every choice in the project, kept in one place.

The model settings and the rule for "meaningfully better" were fixed before any
result was seen, and were not changed afterwards. Two checks were added after the
first run: testing the indicators with the "predict the change" design too, and
testing groups of fake indicators (PLACEBO_GROUPS below).

Words used in this file
  DOSM = Department of Statistics Malaysia
  ML   = Machine Learning (a program learns patterns from past examples)
  CPI  = Consumer Price Index (the cost of a typical basket of goods)
  IPI  = Industrial Production Index (how much factories, mines and power
         stations produce)
  MKWh = millions of kilowatt-hours (the same size as a gigawatt-hour)
  RFE  = Recursive Feature Elimination (drop the weakest feature, repeat)
  Feature = one input column given to a model
  Target  = the number we want to forecast
  Lag     = an older value; "lag 1" means last month's value
"""

from pathlib import Path           # handles folder paths on Windows/Mac/Linux

# ---------------------------------------------------------------- 1. FOLDERS
ROOT = Path(__file__).resolve().parent.parent  # the 02-electricity-forecast folder
RAW = ROOT / "data" / "raw"                    # original files, never edited
CLEAN = ROOT / "data" / "clean"                # tidy files made by the code
TABLES = ROOT / "output" / "tables"            # result tables
CHARTS = ROOT / "output" / "charts"            # result pictures

# Electricity consumption comes from project 1, which downloads, checks and
# documents it. There is only one copy, so the projects can never disagree.
ELECTRICITY = (ROOT.parent / "01-energy-dashboard" / "data" / "clean"
               / "electricity_consumption.csv")

# ------------------------------------------------------------------- 2. DATA
FIRST_YEAR, LAST_YEAR = 2018, 2024             # the years we keep

# The economic files. File name -> download link. Each link was copied from the dataset's own page
# at https://open.dosm.gov.my/data-catalogue/<dataset id>
LINKS = {
    # dataset id: ipi_1d  (the IPI split into mining, manufacturing, electricity)
    "ipi_1d": "https://storage.dosm.gov.my/ipi/ipi_1d.parquet",
    # dataset id: cpi_headline  (the file itself is called cpi_2d)
    "cpi_2d": "https://storage.dosm.gov.my/cpi/cpi_2d.parquet",
    # dataset id: trade_headline
    "trade_headline": "https://storage.dosm.gov.my/trade/trade_headline.parquet",
    # dataset id: lfs_month  (LFS = Labour Force Survey)
    "lfs_month": "https://storage.dosm.gov.my/labour/lfs_month.parquet",
}

# The three things we forecast. Column name -> name shown to readers.
TARGETS = {
    "total": "Total",
    "commercial": "Commercial and industrial",
    "domestic": "Domestic (homes)",
}

# The five economic indicators. Column name -> name shown to readers.
INDICATORS = {
    "ipi_manufacturing": "Manufacturing output (IPI)",
    "cpi": "Consumer prices (CPI)",
    "exports": "Exports",
    "imports": "Imports",
    "unemployment": "Unemployment rate",
}

# --------------------------------------------------------------- 3. FEATURES
CONSUMPTION_LAGS = [1, 2, 3, 12]   # consumption 1, 2, 3 and 12 months earlier
INDICATOR_LAGS = [1, 3]            # each indicator 1 and 3 months earlier

# ---------------------------------------------------------------- 4. TESTING
TEST_YEARS = [2022, 2023, 2024]    # train on everything before, test on this
SEEDS = [0, 1, 2, 3, 4]            # five fixed starting points for randomness

# ------------------------------------------------------ 5. FEATURE SELECTION
FILTER_KEEP = 15                   # the filter keeps the best 15 features
WRAPPER_KEEP = 8                   # the wrapper then cuts those 15 down to 8

# --------------------------------------------------------- 6. MODEL SETTINGS
# Small on purpose: the first training period has only 36 usable months.
FOREST = {"n_estimators": 100,     # number of decision trees
          "max_depth": 4,          # each tree asks at most 4 questions in a row
          "min_samples_leaf": 3}   # every final answer averages 3+ months
BOOST = {"n_estimators": 50,       # number of small trees, built one by one
         "learning_rate": 0.5}     # how strongly each new tree corrects the rest
BOOST_DEPTH = 2                    # each small tree asks at most 2 questions

# ------------------------------------------- 7. WHAT "MEANINGFULLY BETTER" IS
# A model meaningfully beats a baseline only if BOTH are true:
#   (a) its MAE (mean absolute error) is lower in all three test years, and
#   (b) the 95% bootstrap interval for the MAE saving stays above zero.
BOOTSTRAP_ROUNDS = 10_000          # how many times the months are re-drawn
BLOCK_MONTHS = 6                   # months are drawn in runs of 6, because
                                   # neighbouring months have similar errors
BOOTSTRAP_SEED = 2024              # fixed, so the interval is repeatable

# ------------------------------------------------- 8. PLACEBO (FAKE) SERIES
PLACEBO_COUNT = 20                 # random fake "indicators", used as a control
PLACEBO_SEED = 99                  # fixed, so the fake series are repeatable
PLACEBO_GROUPS = 20                # groups of five fakes, to copy the five real ones

# ---------------------------------------------------------------- 9. VARIANTS
# "main" is the experiment that was asked for. Each other variant changes ONE
# idea, to see whether the conclusion depends on it.
_MAIN = {
    "consumption_lags": CONSUMPTION_LAGS,   # which consumption lags to offer
    "indicator_lags": INDICATOR_LAGS,       # which indicator lags to offer
    "indicators": list(INDICATORS),         # which indicators to offer
    "filter": "correlation",                # which filter method to use
    "select": True,                         # use feature selection at all?
    "predict_change": False,                # forecast the level, not the change
}
# "{**_MAIN, ...}" copies the main settings, then replaces the ones listed.
VARIANTS = {
    "main": _MAIN,
    # The same thing without any economic data. The fair test of their value.
    "no_economics": {**_MAIN, "indicators": []},
    # Much older inputs only, because DOSM publishes its figures with a delay.
    "publication_delay": {**_MAIN, "consumption_lags": [12],
                          "indicator_lags": [3]},
    # Forecast the change since the same month last year, then add it back.
    "predict_change": {**_MAIN, "predict_change": True},
    # The same, without any economic data. (Added after the first run.)
    "predict_change_no_economics": {**_MAIN, "predict_change": True,
                                    "indicators": []},
    # Use mutual information as the filter instead of correlation.
    "mutual_information": {**_MAIN, "filter": "mutual_information"},
    # Give the models all 26 features.
    "no_selection": {**_MAIN, "select": False},
}
