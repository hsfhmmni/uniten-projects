"""
settings.py  -  every choice in the project, kept in one place.

Everything in sections 3 to 8 was written down BEFORE any model was run, and
was not changed afterwards. Anything added later is listed in DETAILS.md.

Words used in this file
  BNM     = Bank Negara Malaysia, Malaysia's central bank
  USD/MYR = how many ringgit (MYR) one US dollar (USD) costs. When it goes UP,
            the ringgit has become WEAKER.
  OPR     = Overnight Policy Rate: the interest rate that BNM sets
  FX      = Foreign Exchange: buying and selling currencies
  ML      = Machine Learning (a program learns patterns from past examples)
  RFE     = Recursive Feature Elimination (drop the weakest feature, repeat)
  Feature = one input column given to a model
  Target  = the answer we want to predict: will USD/MYR be higher in 5 days?
  Lag     = how many trading days old a value is
"""

from pathlib import Path           # handles folder paths on Windows/Mac/Linux

# ---------------------------------------------------------------- 1. FOLDERS
ROOT = Path(__file__).resolve().parent.parent  # the 03-ringgit-forecast folder
RAW = ROOT / "data" / "raw"                    # original answers, never edited
CLEAN = ROOT / "data" / "clean"                # tidy files made by the code
TABLES = ROOT / "output" / "tables"            # result tables
CHARTS = ROOT / "output" / "charts"            # result pictures

# ------------------------------------------------------------------- 2. DATA
# We ask for 2015 to 2024, as planned. But BNM only publishes the reference
# rate from 20 June 2016, so that is where the study really starts.
DOWNLOAD_FROM, LAST_YEAR = 2015, 2024
FIRST_DAY, LAST_DAY = "2016-06-20", "2024-12-31"

API = "https://api.bnm.gov.my/public/"         # BNM's data address for programs
# Every request must say which version of the answers we want.
API_HEADERS = {"Accept": "application/vnd.BNM.API.v1+json", "User-Agent": "python"}
CATALOGUE = "https://data.bnm.gov.my/data-catalogue"    # pages for people
TERMS = "https://data.bnm.gov.my/terms-of-use"
LICENCE = "Terms of Use for BNM Datasets (free to use with attribution)"

MONTHLY = "/year/{year}/month/{month}"         # most endpoints answer by month
# For each series: its endpoint, its page in BNM's catalogue, when BNM
# publishes it, and "lag": how many EXTRA days we wait before using it.
# "Today" in our forecast means 15:30, when the reference rate comes out. A
# series that is later than that, or whose timing we could not confirm, waits
# one more trading day.
SOURCES = {
    "usd_reference_rate": {
        "endpoint": "kl-usd-reference-rate" + MONTHLY, "by_year": False,
        "page": "usd_reference_rate_daily", "lag": 0,
        "timing": "Confirmed: published at 15:30 the same day"},
    "interbank_rates": {
        "endpoint": "interest-rate" + MONTHLY + "?product=interbank", "by_year": False,
        "page": "interbank_rates_daily", "lag": 1,
        "timing": "After 15:30: at 15:22 on 17 Dec 2026 the newest value was for 16 Dec"},
    "interbank_volumes": {
        "endpoint": "interest-volume" + MONTHLY + "?product=interbank", "by_year": False,
        "page": "interbank_volume_daily", "lag": 1,
        "timing": "Not confirmed. Saved and checked, but not used as a feature"},
    "islamic_rates": {
        "endpoint": "islamic-interbank-rate" + MONTHLY, "by_year": False,
        "page": "interbank_rates_daily", "lag": 1,
        "timing": "After 15:30: at 15:22 on 17 Dec 2026 the newest value was for 16 Dec"},
    "fx_turnover": {
        "endpoint": "fx-turn-over" + MONTHLY, "by_year": False,
        "page": "fx_turnover_daily", "lag": 1,
        "timing": "After 15:30: scheduled for the evening, and sometimes later"},
    "interbank_swap": {
        "endpoint": "interbank-swap" + MONTHLY, "by_year": False,
        "page": "interbank_swap_daily", "lag": 1,
        "timing": "After 15:30: scheduled for the evening, and sometimes later"},
    "kijang_emas": {
        "endpoint": "kijang-emas" + MONTHLY, "by_year": False,
        "page": "kijang_emas_daily", "lag": 1,
        "timing": "Morning in Dec 2026, but not confirmed for 2016-2024, so we wait a day"},
    "opr_decisions": {
        "endpoint": "opr/year/{year}", "by_year": True,
        "page": "opr_decisions", "lag": 1,
        "timing": "Date confirmed, time of day not confirmed, so we wait a day"},
    "usd_intraday_range": {
        "endpoint": "usd-interbank-intraday-rate" + MONTHLY, "by_year": False,
        "page": "usd_interbank_intraday_daily", "lag": 1,
        "timing": "Only used to check the reference rate, never as a feature"},
}

# Two published reference rates cannot be right. Both DAYS are left out; no
# value is replaced. The code stops if it meets any other impossible value.
EXCLUDED_DAYS = {
    "2017-10-15": "A Sunday, when the market is closed",
    "2024-02-02": "4.4607 is outside BNM's own traded range that day, 4.7155 to 4.7320",
}
LONGEST_CLOSURE = 6                # more calendar days than this = a gap: stop
RANGE_TOLERANCE = 0.0005           # allows for rounding in the traded range

# ------------------------------------------------------ 3. TARGET AND FEATURES
HORIZON = 5                        # predict 5 trading days ahead
USD_RETURNS = [1, 5, 20]           # USD/MYR change over 1, 5 and 20 days
GOLD_RETURNS = [1, 5]              # gold price change over 1 and 5 days
RATE_CHANGE = 5                    # interest rate change over 5 days
WINDOW = 20                        # days in the averages and the volatility

# Column in the clean table -> extra days to wait, taken from SOURCES above.
LAGS = {
    "usd": SOURCES["usd_reference_rate"]["lag"],
    "overnight": SOURCES["interbank_rates"]["lag"],
    "islamic": SOURCES["islamic_rates"]["lag"],
    "turnover": SOURCES["fx_turnover"]["lag"],
    "swaps": SOURCES["interbank_swap"]["lag"],
    "gold": SOURCES["kijang_emas"]["lag"],
    "opr": SOURCES["opr_decisions"]["lag"],
    "opr_move": SOURCES["opr_decisions"]["lag"],
}

# The six BNM indicator families, with the name shown to readers. The other
# two families, "usd" and "weekday", are the starting point without BNM data.
INDICATORS = {
    "overnight": "Interbank rate",
    "islamic": "Islamic interbank rate",
    "turnover": "FX turnover",
    "swaps": "Swap volume",
    "gold": "Gold price (Kijang Emas)",
    "opr": "Policy rate (OPR) decisions",
}
FAMILIES = {"usd": "Past USD/MYR moves", "weekday": "Day of the week", **INDICATORS}

# ---------------------------------------------------------------- 4. TESTING
TEST_YEARS = [2019, 2020, 2021, 2022, 2023, 2024]   # each tested on its past
GAP = HORIZON                      # days left out between training and testing
SEEDS = [0, 1, 2, 3, 4]            # five fixed starting points for randomness

# ------------------------------------------------------ 5. FEATURE SELECTION
FILTER_KEEP = 12                   # the filter keeps the best 12 features
WRAPPER_KEEP = 6                   # the wrapper then cuts those 12 down to 6

# --------------------------------------------------------- 6. MODEL SETTINGS
# Small on purpose: exchange rates are noisy, and big models memorise noise.
FOREST = {"n_estimators": 100,     # number of decision trees
          "max_depth": 4,          # each tree asks at most 4 questions in a row
          "min_samples_leaf": 20}  # every final answer is based on 20+ days
BOOST = {"n_estimators": 50,       # number of small trees, built one by one
         "learning_rate": 0.5}     # how strongly each new tree corrects the rest
BOOST_DEPTH = 1                    # each small tree asks only 1 question

# ------------------------------------------- 7. WHAT "MEANINGFULLY BEATS" IS
# Balanced accuracy = the average of two scores: the share of "up" days we got
# right and the share of "not up" days we got right. A coin flip scores 50%.
#
# The best baseline = the simple method with the highest balanced accuracy,
# averaged over the six test years.
# A model meaningfully beats it only if BOTH are true:
#   (a) its balanced accuracy is higher in at least 5 of the 6 test years, and
#   (b) the 95% block-bootstrap interval for the improvement is above zero.
YEARS_NEEDED = 5
BOOTSTRAP_ROUNDS = 10_000          # how many times the days are re-drawn
BLOCK_DAYS = 20                    # days are drawn in runs of 20, because
                                   # neighbouring days are related
BOOTSTRAP_SEED = 2024              # fixed, so the interval is repeatable

# ------------------------------------------------- 8. PLACEBO (FAKE) SERIES
PLACEBO_COUNT = 100                # how many times the fake series are re-made
PLACEBO_SEED = 99                  # fixed, so the fake series are repeatable
# An indicator shows a real signal, for one model, only if BOTH are true:
#   (a) adding it raises balanced accuracy in at least 5 of the 6 years, and
#   (b) at most 5% of its fake versions raise the average as much.
PLACEBO_LIMIT = 5                  # in %

# Two designs. The second one shows what the models can do without BNM's
# market indicators, so that we can see whether the indicators add anything.
VARIANTS = {"main": list(FAMILIES), "price_only": ["usd", "weekday"]}
