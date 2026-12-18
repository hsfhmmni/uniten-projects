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

# ---------------------------------------- 9. FUZZY MULTI-CRITERIA RANKING
# Fixed on 17 December 2026 and committed BEFORE any ranking of this project was
# calculated. Any later change must be listed in DETAILS.md.
#
# Not fully blind: these rules were written after this project's accuracy and
# stability results were known. No ranking score had been calculated.
#
# The method, the bands, the weights and the rule for ties are the same as in
# project 2. The method is 2TLFFDOSM (2-Tuple Linguistic Fermatean Fuzzy
# Decision by Opinion Score Method), explained in framework/fuzzy_ranking.py.
OPINION_LABEL = "Rule-based opinions defined by the author"   # never "expert"

# The five opinions, from best to worst, with two grades out of 6: good and bad.
TOP_GRADE = 6
OPINIONS = [
    ("Negligible deviation", 5, 1),
    ("Minimal difference", 4, 2),
    ("Moderate discrepancy", 3, 3),
    ("Substantial variation", 2, 4),
    ("Considerable shift", 1, 5),
]
# "Widening bands": the largest distance for the first four opinions. Anything
# further is a "Considerable shift". A value on a limit gets the better opinion.
BAND_LIMITS = [0.05, 0.10, 0.20, 0.40]         # 5%, 10%, 20% and 40%
BAND_SCALES = {"main": 1.0, "half_as_wide": 0.5, "twice_as_wide": 2.0}

# What a coin flip scores, in %. Two uses: accuracy is measured as the edge over
# it, and both stability criteria are divided by it, so that every method is
# divided by the same number.
CHANCE = 50

# How the distance from the ideal is measured for each criterion:
#   below_highest   (highest - value) / highest   the ideal is the highest value.
#                   If no method is above 0, all get "Considerable shift".
#   share_of_chance value / CHANCE                the ideal is 0
#   below_ceiling   (ceiling - value) / ceiling   the ideal is a known maximum
# "Highest" is taken among the methods in the same table.
CRITERIA = {
    # Edge over chance = balanced accuracy - 50, averaged over the test years. A
    # method at or below chance is 100% or more away from the best one. This
    # differs from project 2: for an up-or-not-up question, the meaningful zero
    # point is a coin flip, not zero error.
    "edge_over_chance": {"distance": "below_highest"},
    # Standard deviation of balanced accuracy across the five seeds.
    "seed_stability": {"distance": "share_of_chance"},
    # Balanced accuracy in the best test year minus the worst test year.
    "year_stability": {"distance": "share_of_chance"},
    # How many of the top 3 SHAP features two test years share, on average.
    "explanation_stability": {"distance": "below_ceiling", "ceiling": 3},
    # RemOve And Retrain (ROAR) style test: the fall in balanced accuracy after
    # removing the top 1, 2 and 3 SHAP features, minus the fall after removing
    # random ones, averaged over the three.
    "top_feature_usefulness": {"distance": "below_highest"},
}

# Two methods know nothing about the market, so they are shown as reference lines
# and not ranked. "Most common class" always scores exactly 50%, which would earn
# it perfect marks for stability without any skill.
NOT_RANKED = ["Random guess", "Most common class"]
# A method whose average is CHANCE or less gets this flag. Its score is unchanged.
NO_SKILL_FLAG = "no skill shown"

# Two tables: every ranked method on three criteria, and the machine learning
# models on all five. The simple methods have no SHAP values.
RANKING_TABLES = {
    "all_methods": ["edge_over_chance", "seed_stability", "year_stability"],
    "ml_models": list(CRITERIA),
}
# Weights in the same order as the criteria. "equal" is the main setting.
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
DOUBLE_ONE_CRITERION = True        # also give each criterion double weight in turn

# The design that is ranked, and the one used as a robustness check.
RANKING_DESIGN = "main"
RANKING_CHECK_DESIGN = "price_only"            # without BNM's market indicators

# The removal test: take away the top 1, 2 and 3 of the 6 features. "Random" means
# every possible choice of the same number, so no luck is involved. The top
# features count as useful only if removing them hurts more than random removal
# for all three counts, and in at least 4 of the 6 test years.
REMOVE_TOP = [1, 2, 3]
USEFUL_YEARS = 4


# ------------------------------------------------------------- 10. FILE NAMES
# Not a rule. Added after the rules above were committed.
def ending(design):
    """Files for the main design have a plain name, such as ranking.csv. Files for
    the check end in its name, such as ranking_price_only.csv."""
    return "" if design == RANKING_DESIGN else f"_{design}"


# ------------------------------------------- 11. ROBUSTNESS EXPERIMENT
# FIXED ON 18 DECEMBER 2026 AND COMMITTED BEFORE ANY ROBUSTNESS RESULT EXISTED.
# Any later change must be listed in DETAILS.md as a post-hoc change.
#
# The question: how much do the models, their verdicts and their SHAP
# explanations change when the reference rate contains errors, and do the
# validation checks protect against this? It follows the robustness and
# explanation stages of Shayea, Zabil et al. (2025), Mesopotamian Journal of Big
# Data, doi.org/10.58496/MJBD/2025/027.
#
# Not fully blind: the clean results were known when these rules were written.
# Nothing in sections 1 to 10 changes. The committed ranking stays as it is.

# ---- Where errors go in. Corruption happens only in memory, on a copy of the
# reference rate, BEFORE features and answers are built from it, so an error
# spreads the way it really would. data/raw is never written to.
ROBUSTNESS_DESIGN = "main"                     # the design that is tested

# ---- How the models are marked. They learn from, and are tested on, the data
# as it arrived (with the errors). But every test-year prediction is marked
# against the CLEAN answer for that date. A date that has no clean answer (an
# inserted weekend, or one of the two excluded days) is not marked.
MARK_AGAINST_CLEAN = True

# ---- Step 1: the two real errors, put back in with the checks switched off.
REAL_ERRORS = list(EXCLUDED_DAYS)              # 2017-10-15 and 2024-02-02

# ---- Step 2: simulated errors, always with the checks switched off.
CORRUPTION_REPEATS = 20                        # repeats of every setting
CORRUPTION_SEED = 2026                         # repeat r uses seed [2026, setting, r]
SHIFT_DAYS = [1, 5, 20]                        # 2a: how many trading days are moved
SHIFT_SIZE = 0.05                              # 2a: moved 5% up or 5% down, at random
NOISE_SIZES = [0.001, 0.005]                   # 2b: noise on every day, as a standard
                                               #     deviation: 0.1% and 0.5%
WEEKEND_ROWS = [1, 5, 20]                      # 2c: fake weekend rows inserted. Each is a
                                               #     Saturday or Sunday between two trading
                                               #     days, valued at the average of the
                                               #     Friday before and the Monday after.

# ---- Step 3: the same corruptions as 2a and 2c, with the checks switched ON.
# "On" means: a day is flagged if it falls on a weekend, or if it is outside
# that day's traded range (by more than RANGE_TOLERANCE). Flagged days are
# dropped, as the two real errors are, and the rest is used. Days without a
# published traded range cannot be checked for range.
CHECKED_STEPS = ["shift", "weekend"]
# Step 2b is not repeated with the checks on, but we report how many noisy days
# the checks would flag. They are not designed to catch small noise.

# ---- Step 4: a white-box stress test. The attacker knows the trained model and
# the true answers, and may move each numeric feature of each test day by at
# most this share of that feature's standard deviation (measured on the
# training days). This is the budget of the Fast Gradient Sign Method (FGSM),
# Goodfellow, Shlens and Szegedy (2015), arxiv.org/abs/1412.6572. FGSM needs a
# gradient, which tree models do not have, so we search instead: every feature
# is moved down by the budget, up by the budget, or not at all, every
# combination is tried (3 to the power of the number of numeric features), and
# the one that gives the true answer the lowest probability is kept. For
# Logistic Regression this finds the same move as FGSM.
ATTACK_BUDGETS = [0.005, 0.01]                 # 0.5% and 1% of a standard deviation
# Yes/no columns are not moved, because a value between yes and no is
# meaningless: the five weekday columns and the latest OPR decision.
NOT_ATTACKED = ["weekday_monday", "weekday_tuesday", "weekday_wednesday",
                "weekday_thursday", "weekday_friday", "opr_last_move"]

# ---- What is measured, for every corrupted run, compared with the clean run:
#   balanced accuracy and edge over chance (balanced accuracy - CHANCE), each
#     averaged over the six test years and five model seeds
#   the verdict of the "meaningfully beats" rule of section 7, recalculated on
#     the corrupted run (the best baseline is chosen again by the same rule)
#   for the ML models: how many of the top 3 SHAP features of each trained
#     model (one year, one seed) are the same as for the clean model, 0 to 3,
#     averaged. SHAP is run on every test day, exactly as in explain.py.
# "Prevented" (step 3): 1 - (average size of the change with the checks on)
#   / (average size with the checks off), for each measure, in %.

# ---- Step 5: the robustness ranking. A SEPARATE ranking: the committed one of
# section 9 does not change. Three ML models, five criteria, the same method,
# opinions, grades, bands, band scales, weight patterns, double-one check and
# tie rule as section 9. Rule-based opinions defined by the author, not expert
# opinions (OPINION_LABEL).
ROBUSTNESS_CRITERIA = {
    # The same as section 9: balanced accuracy - 50, distance below the highest.
    "edge_over_chance": {"distance": "below_highest"},
    # The average size of the change in balanced accuracy, in points, over every
    # setting of steps 2a, 2b and 4 (each setting counts once: the size is first
    # averaged over its 20 repeats, or over its trained models in step 4).
    # Divided by CHANCE (50).
    "accuracy_robustness": {"distance": "share_of_chance"},
    # 3 minus the average top-3 SHAP overlap with the clean model, over the same
    # settings, divided by 3.
    "explanation_robustness": {"distance": "below_ceiling", "ceiling": 3},
    # The same as section 9.
    "seed_stability": {"distance": "share_of_chance"},
    "year_stability": {"distance": "share_of_chance"},
}
ROBUSTNESS_RANKED_STEPS = ["shift", "noise", "attack"]   # 2a, 2b and 4
# Weights in the same order as ROBUSTNESS_CRITERIA. The same patterns as
# section 9: equal; half on accuracy; 60% on the two stabilities.
ROBUSTNESS_WEIGHTS = {
    "equal": [0.20, 0.20, 0.20, 0.20, 0.20],
    "accuracy_heavy": [0.50, 0.125, 0.125, 0.125, 0.125],
    "stability_heavy": [0.40 / 3, 0.40 / 3, 0.40 / 3, 0.30, 0.30],
}

# ---- The fingerprint of the committed ranking. tests/test_robustness.py checks
# that these files are byte-for-byte the same after this experiment (with line
# endings ignored, because Windows and GitHub store them differently).
COMMITTED_RANKING_FILES = [
    "ranking.csv", "ranking_opinions.csv", "ranking_sensitivity.csv",
    "ranking_summary.csv", "ranking_price_only.csv",
    "ranking_opinions_price_only.csv", "ranking_sensitivity_price_only.csv",
    "ranking_summary_price_only.csv", "reference_lines.csv",
]

# ---- Added AFTER the first robustness results (a post-hoc correction, listed in
# DETAILS.md). Not a rule of the experiment: it only stops rounding noise of
# about 1e-16 from being counted as a changed feature in the contamination table.
CHANGE_TOLERANCE = 1e-9
