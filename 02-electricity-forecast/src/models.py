"""
models.py  -  STEP 4: the baselines, the feature selection and the ML models.

Words used in this file
  ML       = Machine Learning (a program learns patterns from past examples)
  Baseline = a simple method that any ML model must beat to be worth using
  Filter   = score each feature on its own, keep the best scores (fast)
  Wrapper  = train a real model repeatedly to see which features it needs
  Hybrid   = filter first, then wrapper
  Seed     = a fixed starting point for random numbers, so a run is repeatable
  X, y     = the usual names for the input table (X) and the target (y)

This file is a toolbox: the other files use it, so it is not run by itself.
"""

import pandas as pd                # the main library for working with tables
from sklearn.ensemble import AdaBoostRegressor, RandomForestRegressor   # tree models
from sklearn.feature_selection import RFE, mutual_info_regression  # selection tools
from sklearn.linear_model import LinearRegression  # fits a weighted sum
from sklearn.pipeline import make_pipeline         # joins two steps into one
from sklearn.preprocessing import StandardScaler   # puts features on one scale
from sklearn.tree import DecisionTreeRegressor     # one single decision tree

import settings as s               # our own choices, from settings.py
from features import MONTH_COLUMNS, last_training_month, split


# -------------------------------------------------------------- 1. BASELINES
# "horizon" is how many months ahead the forecast is made.
def seasonal_naive(y, test_year, horizon=1):
    """Forecast = the same month last year. Known for any horizon up to 12."""
    return y.shift(12)[y.index.year == test_year]


def trend_inputs(index):
    """Inputs for the trend baseline: a month counter and 12 yes/no columns."""
    table = pd.DataFrame(index=index)          # one row per month
    # Months since January 2018: 0, 1, 2, ... This draws the straight line.
    table["time"] = (index.year - s.FIRST_YEAR) * 12 + index.month - 1
    for number, column in enumerate(MONTH_COLUMNS, start=1):
        table[column] = (index.month == number).astype(float)   # 1 = yes, 0 = no
    return table


def trend_and_month(y, test_year, horizon=1):
    """Forecast = a straight line through time + a fixed bump for each month."""
    train = y[y.index <= last_training_month(test_year, horizon)]   # the known past
    test_index = y.index[y.index.year == test_year]             # the 12 test months
    model = LinearRegression().fit(trend_inputs(train.index), train)   # learn
    return pd.Series(model.predict(trend_inputs(test_index)), index=test_index)


def naive_with_growth(y, test_year, horizon=1):
    """Forecast = same month last year x the latest yearly growth.

    This extra reference was not in the brief. The ML models see last month's
    consumption, but the two baselines above do not. This one does, so it shows
    whether ML adds anything beyond simply having fresher data.
    """
    # The newest known month, divided by the same month one year before it.
    growth = y.shift(horizon) / y.shift(horizon + 12)
    return (y.shift(12) * growth)[y.index.year == test_year]


BASELINES = {                                  # name shown to readers -> function
    "Seasonal naive": seasonal_naive,
    "Trend + month": trend_and_month,
    "Naive + latest growth": naive_with_growth,
}


# -------------------------------------------------------------- 2. ML MODELS
MODELS = ["Linear Regression", "Random Forest", "AdaBoost"]


def new_model(name, seed):
    """Create a fresh, untrained model."""
    if name == "Linear Regression":
        # StandardScaler puts every feature on the same scale first. Linear
        # Regression has no randomness, so it does not need the seed.
        return make_pipeline(StandardScaler(), LinearRegression())
    if name == "Random Forest":
        # Many trees, each trained on a random re-draw of the months. The
        # forecast is the average of all the trees.
        return RandomForestRegressor(**s.FOREST, random_state=seed)
    if name == "AdaBoost":
        # Small trees built one after another. Each new tree pays more
        # attention to the months that the earlier trees got wrong.
        return AdaBoostRegressor(DecisionTreeRegressor(max_depth=s.BOOST_DEPTH),
                                 **s.BOOST, random_state=seed)
    raise ValueError(f"Unknown model: {name}")   # catches a typing mistake


# ------------------------------------------------------ 3. FEATURE SELECTION
def filter_scores(X, y, method, seed):
    """Score every feature on its own. A higher score means a closer link."""
    if method == "correlation":
        # Correlation runs from -1 to 1. abs() ignores the sign, because a
        # strong opposite movement is just as useful as a strong matching one.
        return X.corrwith(y).abs()
    # Mutual information also notices links that are not straight lines. It
    # must be told which columns are yes/no columns.
    yes_no = X.columns.isin(MONTH_COLUMNS)
    values = mutual_info_regression(X, y, discrete_features=yes_no, random_state=seed)
    return pd.Series(values, index=X.columns)


def choose_features(X, y, method, seed):
    """Hybrid selection. It must only ever be given TRAINING months."""
    # Part 1, the filter: keep the 15 highest scores.
    scores = filter_scores(X, y, method, seed)
    # "stable" means tied scores keep their original order, so it is repeatable.
    kept = scores.sort_values(ascending=False, kind="stable").index[:s.FILTER_KEEP]
    # Part 2, the wrapper: train a Random Forest on the 15, drop the feature it
    # used least, and repeat until 8 are left.
    wrapper = RFE(new_model("Random Forest", seed),
                  n_features_to_select=s.WRAPPER_KEEP, step=1)
    wrapper.fit(X[kept], y)
    # support_ is a list of True/False: did this feature survive?
    return list(kept), list(kept[wrapper.support_])   # after filter, after wrapper


# ----------------------------------------------------------- 4. ONE FORECAST
def forecast(X, y, test_year, model_name, seed, chosen, predict_change=False,
             horizon=1):
    """Train on the years before test_year, then forecast that year.

    It returns the forecasts, the trained model and the two feature tables.
    """
    X_train, y_train, X_test, _ = split(X[chosen], y, test_year, horizon)
    model = new_model(model_name, seed)            # a fresh model every time
    if predict_change:
        # Learn the CHANGE since the same month last year, then add last
        # year's value back. y.shift(12) is already known, so it is no leak.
        last_year = y.shift(12)
        model.fit(X_train, y_train - last_year.loc[X_train.index])
        values = model.predict(X_test) + last_year.loc[X_test.index].to_numpy()
    else:
        model.fit(X_train, y_train)                # learn from the past
        values = model.predict(X_test)             # forecast the test year
    return pd.Series(values, index=X_test.index), model, X_train, X_test
