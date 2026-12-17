"""
models.py  -  STEP 4: the baselines, the feature selection and the ML models.

Words used in this file
  ML       = Machine Learning (a program learns patterns from past examples)
  Baseline = a simple method that any ML model must beat to be worth using
  Filter   = score each feature on its own, keep the best scores (fast)
  Wrapper  = train a real model repeatedly to see which features it needs
  Hybrid   = filter first, then wrapper
  Seed     = a fixed starting point for random numbers, so a run is repeatable
  Score    = a number from 0 to 1: how likely is "up"? Above 0.5 means "up".
  X, y     = the usual names for the input table (X) and the answers (y)

This file is a toolbox: the other files use it, so it is not run by itself.
"""

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier   # tree models
from sklearn.feature_selection import RFE, mutual_info_classif   # selection tools
from sklearn.linear_model import LogisticRegression   # a weighted sum -> a probability
from sklearn.pipeline import make_pipeline         # joins two steps into one
from sklearn.preprocessing import StandardScaler   # puts features on one scale
from sklearn.tree import DecisionTreeClassifier    # one single decision tree

import settings as s               # our own choices, from settings.py
from features import split         # cuts the days into past and test year


# -------------------------------------------------------------- 1. BASELINES
# Each baseline gets the rate, the training answers, the test days and a seed,
# and returns one score per test day.
def random_guess(rate, y_train, days, seed):
    """A coin flip for every day."""
    return pd.Series(np.random.default_rng(seed).random(len(days)), index=days)


def most_common(rate, y_train, days, seed):
    """Always give the answer that was most common in the training days."""
    return pd.Series(float(y_train.mean() > 0.5), index=days)


def momentum(rate, y_train, days, seed):
    """The last 5-day direction continues: it rose, so it will rise again."""
    return (rate > rate.shift(s.HORIZON)).astype(float).loc[days]


def mean_reversion(rate, y_train, days, seed):
    """The opposite: it rose, so it will now fall back."""
    return 1 - momentum(rate, y_train, days, seed)


BASELINES = {                                  # name shown to readers -> function
    "Random guess": random_guess,
    "Most common class": most_common,
    "Momentum": momentum,
    "Mean reversion": mean_reversion,
}


# -------------------------------------------------------------- 2. ML MODELS
MODELS = ["Logistic Regression", "Random Forest", "AdaBoost"]


def new_model(name, seed):
    """Create a fresh, untrained model."""
    if name == "Logistic Regression":
        # StandardScaler puts every feature on the same scale first. There is
        # no randomness in this model, so it does not need the seed.
        return make_pipeline(StandardScaler(), LogisticRegression())
    if name == "Random Forest":
        # Many trees, each trained on a random re-draw of the days. The score
        # is the average of all the trees.
        return RandomForestClassifier(**s.FOREST, random_state=seed)
    if name == "AdaBoost":
        # Small trees built one after another. Each new tree pays more
        # attention to the days that the earlier trees got wrong.
        return AdaBoostClassifier(DecisionTreeClassifier(max_depth=s.BOOST_DEPTH),
                                  **s.BOOST, random_state=seed)
    raise ValueError(f"Unknown model: {name}")   # catches a typing mistake


# ------------------------------------------------------ 3. FEATURE SELECTION
def choose_features(X, y, seed):
    """Hybrid selection. It must only ever be given TRAINING days."""
    # Part 1, the filter. Mutual information measures how much knowing one
    # feature tells us about the answer. 0 means nothing at all. It must be
    # told which columns hold categories instead of measurements.
    categories = X.columns.str.startswith("weekday_") | (X.columns == "opr_last_move")
    scores = pd.Series(mutual_info_classif(X, y, discrete_features=categories,
                                           random_state=seed), index=X.columns)
    # "stable" means tied scores keep their original order, so it is repeatable.
    kept = scores.sort_values(ascending=False, kind="stable").index[:s.FILTER_KEEP]
    # Part 2, the wrapper: train a Random Forest on the 12, drop the feature it
    # used least, and repeat until 6 are left.
    wrapper = RFE(new_model("Random Forest", seed),
                  n_features_to_select=s.WRAPPER_KEEP, step=1)
    wrapper.fit(X[kept], y)
    # support_ is a list of True/False: did this feature survive?
    chosen = kept[wrapper.support_]
    # Return both lists in the table's own column order, so that every step
    # that trains on these features gets exactly the same model.
    return ([c for c in X.columns if c in kept],       # after the filter
            [c for c in X.columns if c in chosen])     # after the wrapper


# --------------------------------------------------------- 4. ONE PREDICTION
def train(X, y, test_year, name, seed, chosen):
    """Train one model on the past. Return it with its training and test days."""
    X_train, y_train, X_test, _ = split(X[chosen], y, test_year)
    return new_model(name, seed).fit(X_train, y_train), X_train, X_test


def up_score(model, X):
    """The model's probability of "up" for every day in X."""
    return pd.Series(model.predict_proba(X)[:, 1], index=X.index)
