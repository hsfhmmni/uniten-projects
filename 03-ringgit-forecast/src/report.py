"""
report.py  -  STEP 7: turn the raw results into tables and charts.

Run from the 03-ringgit-forecast folder with:   python src/report.py
(walk_forward.py and explain.py must be run first)

It makes, in output/tables:
    summary.csv             the main result: every method on every axis
    by_year.csv             three scores for every method in every test year
    versus_baselines.csv    every model against every simple method
    surviving_features.csv  how often each feature survived selection
    real_vs_placebo.csv     the real BNM indicators against fake ones
    indicator_verdicts.csv  which single indicators really helped
    shap_shares.csv         how much each family of inputs mattered, in %
    shap_stability.csv      do the top features stay the same?
    up_calls.csv            how often each method answered "up"
    split_sizes.csv         how many days each model learned from and was tested on
    later_checks.csv        two checks added after the first results
and three charts in output/charts.

Words used in this file
  Balanced accuracy = the average of two shares: "up" days got right and
         "not up" days got right. A coin flip scores 50%.
  F1   = one score that punishes both false "up" calls and missed "up" days
  AUC  = Area Under the ROC (Receiver Operating Characteristic) Curve: the
         chance that a random "up" day got a higher score than a random
         "not up" day. 50% = no skill, 100% = perfect.
  SD   = Standard Deviation: how spread out some numbers are (0 = identical)
"""

from itertools import combinations  # makes every possible pair from a list

import matplotlib                   # the drawing library

matplotlib.use("Agg")               # draw straight to files, open no windows
import matplotlib.pyplot as plt     # the usual short name for its tools
import numpy as np                  # fast maths on lists of numbers
import pandas as pd                 # the main library for working with tables
from sklearn.metrics import f1_score, roc_auc_score   # two standard scores

import settings as s                # our own choices, from settings.py
from features import family_of, load_daily, make_features, make_target, split
from models import BASELINES, MODELS
from walk_forward import balanced_accuracy

METHODS = [*BASELINES, *MODELS]     # all seven methods, simple ones first
SCORES = ["balanced_accuracy", "f1", "auc"]

# Colours, checked for colour-blind readers. Text stays black or grey.
INK, GREY, GRID, LIGHT_GREY = "#1c2421", "#55605a", "#e2e5e0", "#8a938e"
BRASS, GREEN, PINE, RED = "#b8821b", "#2a8c74", "#1f6f5f", "#b4452f"


# ----------------------------------------------------------------- 1. SCORES
def load_predictions(variant="main"):
    """Read the predictions of the simple methods and of one design."""
    table = pd.read_csv(s.TABLES / "predictions.csv", parse_dates=["date"])
    table = table[table["variant"].isin(["baseline", variant])].copy()
    table["year"] = table["date"].dt.year                      # the test year
    table["hit"] = (table["score"] > 0.5) == (table["actual"] == 1)   # right?
    return table


def yearly(table):
    """Three scores for every method, seed and test year, all in %."""
    rows = []                                                  # collects results
    for (method, seed, year), part in table.groupby(["method", "seed", "year"]):
        actual, score = part["actual"], part["score"]
        rows.append({"method": method, "seed": seed, "year": year,
                     "balanced_accuracy": 100 * balanced_accuracy(actual, score),
                     # zero_division=0: if "up" was never predicted, F1 is 0.
                     "f1": 100 * f1_score(actual, score > 0.5, zero_division=0),
                     "auc": 100 * roc_auc_score(actual, score)})
    return pd.DataFrame(rows)


def find_best_baseline(per_year):
    """The simple method with the highest average balanced accuracy."""
    means = per_year.groupby("method")["balanced_accuracy"].mean()
    return means[list(BASELINES)].idxmax()


def improvement_interval(table, method, reference):
    """95% range for the gain in balanced accuracy, by re-drawing the days.

    This is the "block bootstrap". We ask: if history had dealt us a slightly
    different set of days, would the gain still be there? If the range
    includes zero, the gain could be luck. Days are re-drawn in runs of 20,
    inside each test year, because neighbouring days are related.
    """
    def hits(name):
        """Share of the five seeds that were right, for every day."""
        return table[table["method"] == name].groupby("date")["hit"].mean()
    gain = hits(method) - hits(reference)                      # + means better
    up = table.groupby("date")["actual"].first() == 1          # the true answers
    generator = np.random.default_rng(s.BOOTSTRAP_SEED)        # repeatable
    totals = np.zeros(s.BOOTSTRAP_ROUNDS)                      # one per re-draw
    for year in s.TEST_YEARS:
        g = gain[gain.index.year == year].to_numpy()
        u = up[up.index.year == year].to_numpy()
        n = len(g)                                             # days this year
        blocks = int(np.ceil(n / s.BLOCK_DAYS))                # runs per re-draw
        starts = generator.integers(0, n, size=(s.BOOTSTRAP_ROUNDS, blocks))
        # Turn each start into 20 days in a row. "% n" wraps round at the end.
        days = (starts[:, :, None] + np.arange(s.BLOCK_DAYS)) % n
        days = days.reshape(s.BOOTSTRAP_ROUNDS, -1)[:, :n]
        g, u = g[days], u[days]                                # the re-drawn year
        on_up = (g * u).sum(axis=1) / u.sum(axis=1)            # gain on "up" days
        on_not = (g * ~u).sum(axis=1) / (~u).sum(axis=1)       # and on the others
        totals += (on_up + on_not) / 2
    return np.percentile(100 * totals / len(s.TEST_YEARS), [2.5, 97.5])


def compare(table, per_year, method, reference):
    """Compare one model with one simple method, using our rule."""
    scores = per_year.groupby(["method", "year"])["balanced_accuracy"].mean()
    gain = scores[method] - scores[reference]                  # one per year
    low, high = improvement_interval(table, method, reference)
    years = int((gain > 0).sum())
    return {"gain_points": gain.mean(), "gain_low": low, "gain_high": high,
            "years_better": years,
            "meaningful": bool(years >= s.YEARS_NEEDED and low > 0)}


# ------------------------------------------------------- 2. SHAP
def shap_stability(table):
    """Measure whether the top three features stay the same."""
    def top3(model, year, seed):
        """The three most important features of one trained model."""
        rows = table[(table["model"] == model) & (table["test_year"] == year)
                     & (table["seed"] == seed)]
        return set(rows.nlargest(3, "importance")["feature"])

    def shared(groups):
        """Average number of features (0 to 3) shared by every pair of groups."""
        return np.mean([len(a & b) for a, b in combinations(groups, 2)])

    rows = []                                                  # collects results
    for model in MODELS:
        rows.append({
            "method": model,
            # Same seed, different test years.
            "top3_shared_across_years": np.mean([shared(
                [top3(model, y, seed) for y in s.TEST_YEARS]) for seed in s.SEEDS]),
            # One year and the next one only.
            "top3_shared_next_year": np.mean([len(top3(model, a, seed) & top3(model, b, seed))
                                              for a, b in zip(s.TEST_YEARS, s.TEST_YEARS[1:])
                                              for seed in s.SEEDS]),
            # Same test year, different seeds.
            "top3_shared_across_seeds": np.mean([shared(
                [top3(model, y, seed) for seed in s.SEEDS]) for y in s.TEST_YEARS])})
    return pd.DataFrame(rows)


def make_shap_shares(table):
    """Share of the total SHAP importance for each family of inputs, in %."""
    family = table["feature"].map(family_of).map(s.FAMILIES)
    sums = (table.assign(input=family)
            .pivot_table(index=["model", "input"], columns="test_year",
                         values="importance", aggfunc="sum", fill_value=0)
            .reindex(pd.MultiIndex.from_product([MODELS, s.FAMILIES.values()],
                                                names=["model", "input"]), fill_value=0))
    # Divide by each model's total, so that every column adds up to 100%.
    shares = 100 * sums / sums.groupby("model").transform("sum")
    shares.insert(0, "average", shares.mean(axis=1))           # all years alike
    return shares.reset_index()


# ----------------------------------------------------------- 3. MAIN SUMMARY
def make_summary(table, per_year, best_baseline, shap_table, stability):
    """One row per method, with every axis side by side."""
    # How strict would it be to face the best simple method of EACH year?
    means = per_year.groupby(["method", "year"])["balanced_accuracy"].mean().unstack()
    toughest = means.loc[list(BASELINES)].max()                # one per year
    rows = []                                                  # collects results
    for method in METHODS:
        part = per_year[per_year["method"] == method]
        by_seed = part.groupby("seed")["balanced_accuracy"].mean()   # 1 per seed
        by_year = means.loc[method]                                  # 1 per year
        row = {"method": method,
               # Axis 1: performance.
               **{score: part[score].mean() for score in SCORES},
               **{f"ba_{year}": by_year[year] for year in s.TEST_YEARS},
               # Axis 2: stability.
               "sd_seeds": by_seed.std() if len(by_seed) > 1 else 0.0,
               "range_years": by_year.max() - by_year.min()}
        if method in MODELS:
            result = compare(table, per_year, method, best_baseline)
            row.update({"gain_vs_best_baseline": result["gain_points"],
                        "gain_low": result["gain_low"], "gain_high": result["gain_high"],
                        "years_better": result["years_better"],
                        "years_better_than_all_baselines": int((by_year > toughest).sum()),
                        "meaningfully_beats": result["meaningful"]})
            # Axis 3: explainability. Features that were not chosen count as 0.
            top = (shap_table[shap_table["model"] == method]
                   .groupby("feature")["importance"].sum().nlargest(3))
            row["top3_features"] = ", ".join(top.index)
            same = stability[stability["method"] == method].iloc[0]
            row.update({k: same[k] for k in stability.columns if k.startswith("top3_")})
        rows.append(row)
    return pd.DataFrame(rows)


def make_versus(table, per_year):
    """Every model against every simple method, judged by the same rule."""
    return pd.DataFrame([{"method": model, "baseline": baseline,
                          **compare(table, per_year, model, baseline)}
                         for model in MODELS for baseline in BASELINES])


# ---------------------------------------------- 4. FEATURES AND REAL VS FAKE
def make_survivors():
    """Count in how many of the 30 runs each feature survived selection."""
    table = pd.read_csv(s.TABLES / "selected_features.csv")
    table = table[table["variant"] == "main"]                  # main design
    counts = table.groupby(["feature", "test_year"])["survived"].sum().unstack("test_year")
    counts["all_30_runs"] = counts.sum(axis=1)                 # 6 years x 5 seeds
    counts["passed_filter"] = table.groupby("feature")["passed_filter"].sum()
    return counts.sort_values("all_30_runs", ascending=False, kind="stable").reset_index()


def make_real_vs_placebo(per_year, survivors):
    """The real BNM indicators against 100 sets of random numbers."""
    without = yearly(load_predictions("price_only"))           # no BNM indicators
    fakes = pd.read_csv(s.TABLES / "placebo_groups.csv")       # 100 fake sets
    is_indicator = survivors["feature"].map(family_of).isin(s.INDICATORS)
    runs = len(s.TEST_YEARS) * len(s.SEEDS)                    # 30 runs
    rows = []                                                  # collects results
    for model in MODELS:
        real = per_year[per_year["method"] == model]["balanced_accuracy"].mean()
        tries = (100 * fakes[fakes["model"] == model]
                 .groupby("number")["balanced_accuracy"].mean())      # 1 per set
        rows.append({
            "model": model,
            "without_indicators": without[without["method"] == model]["balanced_accuracy"].mean(),
            "real": real, "fake_median": tries.median(),
            "fake_low": tries.quantile(0.025), "fake_high": tries.quantile(0.975),
            # What share of the fake sets did at least as well as the real one?
            "fakes_as_good_pct": 100 * (tries >= real).mean(),
            # How many of the 6 chosen features were indicators, on average?
            "real_chosen": survivors[is_indicator]["all_30_runs"].sum() / runs,
            "fakes_chosen": fakes["fakes_chosen"].mean()})
    return pd.DataFrame(rows)


def make_verdicts():
    """Did adding each indicator alone help, beyond what luck would do?"""
    tests = pd.read_csv(s.TABLES / "indicator_tests.csv")
    tests["balanced_accuracy"] *= 100                          # now in %
    wide = tests.pivot_table(index=["added", "model", "number"], columns="test_year",
                             values="balanced_accuracy")
    rows = []                                                  # collects results
    for added in s.INDICATORS:
        for model in MODELS:
            # Change compared with using no indicator at all, in points.
            change = wide.loc[(added, model)] - wide.loc[("nothing", model, 0)]
            real, fake = change.loc[0], change.loc[1:]         # number 0 is real
            as_good = 100 * (fake.mean(axis=1) >= real.mean()).mean()
            helped = int((real > 0).sum())
            rows.append({"indicator": added, "model": model,
                         **{f"change_{year}": real[year] for year in s.TEST_YEARS},
                         "change_mean": real.mean(), "years_helped": helped,
                         # The score itself, with the indicator added.
                         **{f"score_{year}": wide.loc[(added, model, 0), year]
                            for year in s.TEST_YEARS},
                         "score_mean": wide.loc[(added, model, 0)].mean(),
                         "fakes_as_good_pct": as_good,
                         "real_signal": bool(helped >= s.YEARS_NEEDED
                                             and as_good <= s.PLACEBO_LIMIT)})
    return pd.DataFrame(rows)


def make_later_checks(table, per_year, verdicts):
    """Two checks that were added AFTER seeing the first results."""
    # Check 1: the best simple method was momentum. Is it better than 50%, or
    # could that be luck too? "Most common class" always scores exactly 50%.
    edge = compare(table, per_year, "Momentum", "Most common class")
    # Check 2: with 18 indicator tests, some may pass by luck. How many? Treat
    # every fake series as if it were real, and count how often it passes.
    tests = pd.read_csv(s.TABLES / "indicator_tests.csv")
    wide = tests.pivot_table(index=["added", "model", "number"], columns="test_year",
                             values="balanced_accuracy")
    passes = []                                                # one True/False per fake
    for added in s.INDICATORS:
        for model in MODELS:
            change = (wide.loc[(added, model)] - wide.loc[("nothing", model, 0)]).loc[1:]
            average = change.mean(axis=1)
            for number in change.index:
                others = average.drop(number)                  # the other 99 fakes
                as_good = 100 * (others >= average[number]).mean()
                passes.append((change.loc[number] > 0).sum() >= s.YEARS_NEEDED
                              and as_good <= s.PLACEBO_LIMIT)
    return pd.DataFrame([
        {"check": "momentum_gain_over_50", "value": edge["gain_points"]},
        {"check": "momentum_gain_low", "value": edge["gain_low"]},
        {"check": "momentum_gain_high", "value": edge["gain_high"]},
        {"check": "momentum_years_above_50", "value": edge["years_better"]},
        {"check": "fake_pass_rate_pct", "value": 100 * np.mean(passes)},
        {"check": "lucky_passes_expected", "value": np.mean(passes) * len(verdicts)},
        {"check": "real_passes", "value": verdicts["real_signal"].sum()}])


def make_up_calls(table):
    """How often did each method answer "up"? In %, for every year."""
    calls = (table["score"] > 0.5).groupby([table["method"], table["year"]]).mean()
    return (100 * calls).unstack("year").loc[METHODS].reset_index()


def make_split_sizes():
    """Count the training and test days of every test year."""
    daily = load_daily()
    X, y = make_features(daily, s.FAMILIES), make_target(daily)
    rows = []                                                  # collects results
    for year in s.TEST_YEARS:
        X_train, _, X_test, _ = split(X, y, year)
        rows.append({"test_year": year, "training_days": len(X_train),
                     "first_training_day": X_train.index[0].date(),
                     "last_training_day": X_train.index[-1].date(), "test_days": len(X_test)})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------- 5. CHARTS
# Each chart has one message, written in its title.
def tidy(axis, title):
    """Give every chart the same plain look."""
    axis.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
    for side in ("top", "right", "left"):
        axis.spines[side].set_visible(False)                   # remove the box
    axis.spines["bottom"].set_color(GRID)
    axis.tick_params(colors=INK, labelsize=10, length=0)
    axis.set_axisbelow(True)                                   # grid behind data


def finish(figure, title, note, file_name):
    """Add the title and the note, then save the picture."""
    figure.suptitle(title, x=0.01, ha="left", fontsize=14, color=INK, fontweight="bold")
    figure.text(0.01, 0.01, note, fontsize=9, color=GREY)
    figure.savefig(s.CHARTS / file_name, dpi=150)
    plt.close(figure)


def chart_accuracy(summary):
    """One small panel per method: balanced accuracy in every test year."""
    figure, axes = plt.subplots(2, 4, figsize=(13, 6.4), sharex=True, sharey=True)
    axes = axes.flatten()
    places = [0, 1, 2, 4, 5, 6, 7]                             # place 3 holds the key
    for place, method in zip(places, [*MODELS, *BASELINES]):
        axis = axes[place]
        row = summary.set_index("method").loc[method]
        values = [row[f"ba_{year}"] for year in s.TEST_YEARS]
        colour = GREEN if method in MODELS else BRASS
        axis.axhline(50, color=INK, linewidth=1.2, linestyle="--")   # a coin flip
        axis.plot(s.TEST_YEARS, values, color=colour, linewidth=2.2, marker="o", markersize=6)
        for year, value in zip(s.TEST_YEARS, values):          # write each value
            axis.annotate(f"{value:.0f}", (year, value), xytext=(0, 8 if value >= 50 else -15),
                          textcoords="offset points", ha="center", fontsize=9, color=INK)
        tidy(axis, f"{method}: {row['balanced_accuracy']:.1f}%")
        axis.set_ylim(38, 66)
        axis.set_xticks(s.TEST_YEARS)
        axis.grid(axis="y", color=GRID, linewidth=0.8)
        axis.tick_params(labelbottom=True)
    for axis in (axes[0], axes[4]):
        axis.set_ylabel("Balanced accuracy (%)", color=GREY, fontsize=10)
    axes[3].axis("off")                                        # the key, in words
    axes[3].text(0, 0.95, "Green = machine learning\nBrass = simple methods\n"
                 "Dashed line = 50%, a coin flip\n\nA useful model would stay\n"
                 "above the dashed line\nin every year.\n\nThe % in each title is the\nsix-year average.", va="top", fontsize=11, color=INK,
                 linespacing=1.5, transform=axes[3].transAxes)
    figure.tight_layout(rect=(0, 0.04, 1, 0.94))
    finish(figure, "No machine learning model beat a coin flip in every year",
           "Balanced accuracy = the average of the share of up days and the share of other days "
           "answered correctly. The vertical axis does not start at zero.",
           "balanced_accuracy.png")


def chart_placebo(versus):
    """For each model: 100 sets of random numbers against the real indicators."""
    fakes = pd.read_csv(s.TABLES / "placebo_groups.csv")
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharex=True, sharey=True)
    for axis, row in zip(axes, versus.itertuples()):
        tries = (100 * fakes[fakes["model"] == row.model]
                 .groupby("number")["balanced_accuracy"].mean())
        axis.hist(tries, bins=np.arange(43, 59), color=LIGHT_GREY, edgecolor="white")
        axis.axvline(row.real, color=PINE, linewidth=3)
        axis.annotate(f"Real: {row.real:.1f}%", (row.real, 1), xycoords=("data", "axes fraction"),
                      xytext=(6, -12), textcoords="offset points", fontsize=10,
                      color=PINE, fontweight="bold")
        tidy(axis, f"{row.model}: {row.fakes_as_good_pct:.0f} of 100\nrandom sets did as well or better")
        axis.set_xlabel("Balanced accuracy (%)", color=GREY, fontsize=10)
    axes[0].set_ylim(0, 27)                                    # room for the labels
    axes[0].set_ylabel("Number of random sets", color=GREY, fontsize=10)
    figure.tight_layout(rect=(0, 0.05, 1, 0.92))
    finish(figure, "Random numbers often did as well as the real BNM indicators",
           "Grey bars = 100 sets of random numbers. Green line = the real indicators. "
           "Averages over 2019-2024. The horizontal axis does not start at zero.", "real_vs_placebo.png")


def chart_shap(shares, best):
    """What the best model paid attention to, as shares that add up to 100%."""
    rows = shares[shares["model"] == best].sort_values("average", ascending=False)
    figure, axis = plt.subplots(figsize=(9, 4.4))
    position = np.arange(len(rows))                            # one row per bar
    axis.barh(position, rows["average"], color=GREEN, height=0.65)
    for place, value in enumerate(rows["average"]):
        axis.text(value + 0.5, place, f"{value:.0f}%", va="center", fontsize=10, color=INK)
    axis.set_yticks(position, rows["input"])
    axis.invert_yaxis()                                        # first bar on top
    axis.set_xticks([])                                        # the words are enough
    tidy(axis, "Share of SHAP importance, average of six test years")
    figure.tight_layout(rect=(0, 0.06, 1, 0.92))
    finish(figure, f"What the {best} relied on",
           "It shows what the model used, not what moves the ringgit.", "shap_best_model.png")


def main():
    """Run step 7 from start to finish."""
    table = load_predictions()                                 # every prediction
    per_year = yearly(table)                                   # yearly scores
    best_baseline = find_best_baseline(per_year)
    shap_table = pd.read_csv(s.TABLES / "shap_importance.csv")     # from step 6
    stability = shap_stability(shap_table)
    summary = make_summary(table, per_year, best_baseline, shap_table, stability)
    survivors = make_survivors()
    shares = make_shap_shares(shap_table)
    versus = make_real_vs_placebo(per_year, survivors)
    verdicts = make_verdicts()

    # Save every table. 5 decimals are kept, so that a number is only rounded
    # once more, when it is shown to a reader.
    summary.round(5).to_csv(s.TABLES / "summary.csv", index=False)
    (per_year.groupby(["method", "year"])[SCORES].agg(["mean", "std"]).fillna(0)
     .pipe(lambda t: t.set_axis([f"{a}_{b}" for a, b in t.columns], axis=1))
     .round(5).to_csv(s.TABLES / "by_year.csv"))
    make_versus(table, per_year).round(5).to_csv(s.TABLES / "versus_baselines.csv", index=False)
    survivors.to_csv(s.TABLES / "surviving_features.csv", index=False)
    versus.round(5).to_csv(s.TABLES / "real_vs_placebo.csv", index=False)
    verdicts.round(5).to_csv(s.TABLES / "indicator_verdicts.csv", index=False)
    shares.round(5).to_csv(s.TABLES / "shap_shares.csv", index=False)
    stability.round(5).to_csv(s.TABLES / "shap_stability.csv", index=False)

    checks = make_later_checks(table, per_year, verdicts)
    checks.round(5).to_csv(s.TABLES / "later_checks.csv", index=False)
    make_split_sizes().to_csv(s.TABLES / "split_sizes.csv", index=False)
    make_up_calls(table).round(1).to_csv(s.TABLES / "up_calls.csv", index=False)

    # The "best" ML model has the highest average balanced accuracy.
    best = summary[summary["method"].isin(MODELS)].set_index("method")["balanced_accuracy"].idxmax()
    # Stop if a new run changes a conclusion that is written in a chart title.
    years = summary.set_index("method").loc[MODELS, [f"ba_{y}" for y in s.TEST_YEARS]]
    assert (years.min(axis=1) < 50).all()
    assert (versus["fakes_as_good_pct"] > s.PLACEBO_LIMIT).all()
    chart_accuracy(summary)                                    # draw the charts
    chart_placebo(versus)
    chart_shap(shares, best)

    print(summary.round(2).T.to_string())                      # show the result
    print(f"\nBest baseline: {best_baseline}. Best ML model: {best}")


if __name__ == "__main__":     # true only when this file is run directly
    main()
