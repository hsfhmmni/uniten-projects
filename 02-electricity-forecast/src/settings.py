"""
settings.py  -  every choice in the project, kept in one place.

The model settings and the rule for "meaningfully better" were fixed before any
result was seen, and were not changed afterwards. Two checks were added after the
first run: testing the indicators with the "predict the change" design too, and
testing groups of fake indicators (PLACEBO_GROUPS below). The framework upgrade
then added new drivers, checks and a ranking. Those settings (the drivers in
section 3, and sections 9 to 11) were fixed before any of the new results existed.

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

# The new drivers, added in the framework upgrade. Column name -> shown name.
DRIVERS = {
    "temperature": "Temperature",              # previous month's mean, in degrees C
    "working_days": "Working days",            # weekdays minus public holidays
    "ramadan_share": "Ramadan",                # share of the month's days in Ramadan
}
# The calendar is printed years ahead, so this month's value is already known.
KNOWN_IN_ADVANCE = ["working_days", "ramadan_share"]

# Where temperature comes from. ERA5 is one consistent record of past weather.
# We name it, because the default ("Best Match") mixes several weather models.
WEATHER_API = "https://archive-api.open-meteo.com/v1/archive"
WEATHER_MODEL, WEATHER_VARIABLE = "era5", "temperature_2m_mean"
CITIES = {                                     # city -> latitude, longitude
    "Kuala Lumpur": (3.1390, 101.6869),
    "Johor Bahru": (1.4927, 103.7414),
    "George Town": (5.4141, 100.3288),
    "Kota Kinabalu": (5.9804, 116.0735),
    "Kuching": (1.5533, 110.3592),
}
# Each state uses the city closest to its own capital, in a straight line.
STATE_CITY = {
    "Selangor": "Kuala Lumpur", "W.P. Kuala Lumpur": "Kuala Lumpur",
    "W.P. Putrajaya": "Kuala Lumpur", "Negeri Sembilan": "Kuala Lumpur",
    "Melaka": "Kuala Lumpur", "Pahang": "Kuala Lumpur",
    "Terengganu": "Kuala Lumpur", "Johor": "Johor Bahru",
    "Pulau Pinang": "George Town", "Kedah": "George Town",
    "Perlis": "George Town", "Perak": "George Town", "Kelantan": "George Town",
    "Sabah": "Kota Kinabalu", "W.P. Labuan": "Kota Kinabalu",
    "Sarawak": "Kuching",
}
POPULATION_LINK = "https://storage.dosm.gov.my/population/population_state.parquet"
POPULATION_YEAR = 2018                         # fixed, so no later year leaks in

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
# The design of project 2 before the upgrade, kept exactly as it was.
_ORIGINAL = {
    "consumption_lags": CONSUMPTION_LAGS,   # which consumption lags to offer
    "indicator_lags": INDICATOR_LAGS,       # which indicator lags to offer
    "indicators": list(INDICATORS),         # which indicators to offer
    "drivers": [],                          # no temperature or calendar drivers
    "known_temperature": False,             # use last month's temperature
    "filter": "correlation",                # which filter method to use
    "select": True,                         # use feature selection at all?
    "predict_change": False,                # forecast the level, not the change
}
# The main design now also offers the three new drivers.
_MAIN = {**_ORIGINAL, "drivers": list(DRIVERS)}
# "{**_MAIN, ...}" copies the main settings, then replaces the ones listed.
VARIANTS = {
    "main": _MAIN,
    # ---- Two robustness checks
    # Much older inputs, because DOSM publishes its figures with a delay.
    # Temperature stays at 1 month: ERA5 is published about 5 days later.
    "publication_delay": {**_MAIN, "consumption_lags": [12],
                          "indicator_lags": [3]},
    # Forecast the change since the same month last year, then add it back.
    "predict_change": {**_MAIN, "predict_change": True},
    # ---- An upper bound, not a real forecast: pretend that the weather of the
    # month being forecast is already known perfectly.
    "perfect_weather": {**_MAIN, "known_temperature": True},
    # ---- Appendix: the designs from before the upgrade, without new drivers
    "original": _ORIGINAL,
    "original_no_economics": {**_ORIGINAL, "indicators": []},
    "original_publication_delay": {**_ORIGINAL, "consumption_lags": [12],
                                   "indicator_lags": [3]},
    "original_predict_change": {**_ORIGINAL, "predict_change": True},
    "original_predict_change_no_economics": {**_ORIGINAL, "predict_change": True,
                                             "indicators": []},
    "original_mutual_information": {**_ORIGINAL, "filter": "mutual_information"},
    "original_no_selection": {**_ORIGINAL, "select": False},
}
USES_THE_FUTURE = ["perfect_weather"]          # on purpose, and always labelled

# --------------------------------------- 10. FUZZY MULTI-CRITERIA RANKING
# FIXED ON 17 DECEMBER 2026, BEFORE THE RANKING WAS RUN. Any later change must
# be listed in DETAILS.md as a post-hoc change.
#
# Not fully blind: these rules were chosen after project 2's earlier accuracy
# results were known. The stability distance was also changed twice on that day,
# before any ranking was calculated. DETAILS.md lists both changes and why.
#
# Method: 2TLFFDOSM (2-Tuple Linguistic Fermatean Fuzzy Decision by Opinion
# Score Method), from Shayea et al. (2024), doi.org/10.1007/s44196-024-00543-3.
# The paper used the opinions of three experts. We have none yet, so a rule
# turns each distance from the ideal into an opinion. Show this label wherever
# the opinions appear, and never call them expert opinions.
OPINION_LABEL = "Rule-based opinions defined by the author"

# The five opinions, from best to worst, with their two grades out of 6:
# how good and how bad. These grades come from Table 3 of the paper.
TOP_GRADE = 6
OPINIONS = [
    ("Negligible deviation", 5, 1),
    ("Minimal difference", 4, 2),
    ("Moderate discrepancy", 3, 3),
    ("Substantial variation", 2, 4),
    ("Considerable shift", 1, 5),
]

# "Widening bands": the largest distance allowed for the first four opinions.
# Anything above the last limit is a "Considerable shift". A distance exactly
# on a limit gets the better opinion.
BAND_LIMITS = [0.05, 0.10, 0.20, 0.40]         # 5%, 10%, 20% and 40%
# Sensitivity check: the same limits, multiplied by these numbers.
BAND_SCALES = {"main": 1.0, "half_as_wide": 0.5, "twice_as_wide": 2.0}

# How the distance from the ideal is measured for each criterion:
#   above_lowest   (value - lowest) / lowest      the ideal is the lowest value
#   share_of_naive value / the seasonal naive's MAPE for the same target, so
#                  every method is divided by the same number. The ideal is 0
#   below_ceiling  (ceiling - value) / ceiling    the ideal is a known maximum
#   below_highest  (highest - value) / highest    the ideal is the highest value
# "Lowest" and "highest" are taken among the methods in the same table.
# MAPE = Mean Absolute Percentage Error: the average miss, in %.
# SHAP = SHapley Additive exPlanations: how much each feature mattered.
CRITERIA = {
    # The average miss over the three test years.
    "accuracy": {"distance": "above_lowest"},
    # Standard deviation of MAPE across the five seeds. Methods without any
    # randomness have 0, so their distance is 0%.
    "seed_stability": {"distance": "share_of_naive"},
    # MAPE in the worst test year minus MAPE in the best test year.
    "year_stability": {"distance": "share_of_naive"},
    # How many of the top 3 SHAP features two test years share, on average.
    # This already has a fixed scale, from 0 to an ideal of 3.
    "explanation_stability": {"distance": "below_ceiling", "ceiling": 3},
    # A RemOve And Retrain (ROAR) style test: extra error after removing the top
    # 1, 2 and 3 SHAP features, minus the extra error after removing random
    # features, averaged over the three. It shows whether the features a model
    # relies on are useful, not whether SHAP describes the model correctly.
    # If no model scores above 0, every model gets "Considerable shift".
    "top_feature_usefulness": {"distance": "below_highest"},
}

# Which design from section 9 is ranked. "main" was already defined, with the new
# drivers, before the ranking was run, and the code already used it. These two
# lines were added later, to say so openly, together with a robustness check:
# the same ranking for the design without the new drivers.
RANKING_DESIGN = "main"
RANKING_CHECK_DESIGN = "original"
# Files for the main design have a plain name, such as ranking.csv. Files for the
# check end in the design's name, such as ranking_original.csv.
RANKED_DESIGNS = {RANKING_DESIGN: "", RANKING_CHECK_DESIGN: f"_{RANKING_CHECK_DESIGN}"}

STABILITY_REFERENCE = "Seasonal naive"         # whose MAPE share_of_naive divides by

# Two tables. The simple methods have no SHAP values, so they are compared only
# on the three criteria that every method has.
RANKING_TABLES = {
    "all_methods": ["accuracy", "seed_stability", "year_stability"],
    "ml_models": list(CRITERIA),               # all five criteria
}

# Weights for each table, in the same order as its criteria. They add up to 1.
# "equal" is the main setting. The others are sensitivity checks.
RANKING_WEIGHTS = {
    "all_methods": {
        "equal": [1 / 3, 1 / 3, 1 / 3],
        "accuracy_heavy": [0.50, 0.25, 0.25],
        "stability_heavy": [0.40, 0.30, 0.30],     # 60% on the two stabilities
    },
    "ml_models": {
        "equal": [0.20, 0.20, 0.20, 0.20, 0.20],
        "accuracy_heavy": [0.50, 0.125, 0.125, 0.125, 0.125],
        "stability_heavy": [0.40 / 3, 0.30, 0.30, 0.40 / 3, 0.40 / 3],
    },
}
# One more check, from the follow-up paper (Shayea et al., 2025,
# doi.org/10.58496/MJBD/2025/027): start from equal weights, then give each
# criterion in turn twice the weight of the others.
DOUBLE_ONE_CRITERION = True

# ------------------------------------------------- 11. THE OTHER NEW CHECKS
# Also fixed on 17 December 2026, before any of these results existed.

# Forecast 1, 3 and 12 months ahead. With a horizon of 3, the forecast for June
# may only use facts from March or earlier, and the model may only have been
# trained on months that were known when the first forecast of the year is made.
HORIZONS = [1, 3, 12]

# Fake drivers: the real values in a shuffled order, so each number is realistic
# but belongs to the wrong month.
DRIVER_PLACEBOS = 20                           # how many shuffled copies
DRIVER_PLACEBO_SEED = 7                        # fixed, so they are repeatable

# RemOve And Retrain (ROAR) style test: remove the top 1, 2 and 3 SHAP features, retrain, and compare
# with removing every possible choice of 1, 2 or 3 features. Trying them all
# gives the exact average of random removal, so no luck is involved.
# We call the top features useful only if removing them hurts more than random
# removal for all three counts, and in at least 2 of 3 test years.
REMOVE_TOP = [1, 2, 3]
USEFUL_YEARS = 2

# Diebold-Mariano test: is the difference between two methods more than luck?
# It compares the size of the misses (absolute error) month by month.
SIGNIFICANCE_LEVEL = 0.05                      # below 5% counts as significant
SIGNIFICANCE_AGAINST = ["Naive + latest growth", "Seasonal naive"]
