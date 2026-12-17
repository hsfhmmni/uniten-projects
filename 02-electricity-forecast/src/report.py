"""
report.py  -  STEP 8: turn the raw results into tables and charts.

Run from the 02-electricity-forecast folder with:   python src/report.py
(walk_forward.py and explain.py must be run first)

It makes, in output/tables:
    summary.csv           the main result: every method on every axis
    by_year.csv           the error of every method in every test year
    variants.csv          does the answer change if the design changes?
    economics_value.csv   the same model with and without economic data
    surviving_features.csv   how often each feature survived selection
    indicator_verdicts.csv   which economic indicators really helped
    shap_stability.csv    do the top features stay the same?
    shap_shares.csv       how much each family of inputs mattered, in %
    real_vs_random.csv    real economic data against random numbers
and four charts in output/charts.

Words used in this file
  MAE  = Mean Absolute Error: the average size of the miss, in MKWh
  MAPE = Mean Absolute Percentage Error: the average miss as a % of the truth
  SD   = Standard Deviation: how spread out some numbers are (0 = identical)
"""

from itertools import combinations  # makes every possible pair from a list

import matplotlib                   # the drawing library

matplotlib.use("Agg")               # draw straight to files, open no windows
import matplotlib.pyplot as plt     # the usual short name for its tools
import numpy as np                  # fast maths on lists of numbers
import pandas as pd                 # the main library for working with tables

import settings as s                # our own choices, from settings.py
from models import BASELINES, MODELS

NAIVE = "Seasonal naive"            # the baseline every method is compared with
GROWTH = "Naive + latest growth"    # the best simple method
METHODS = [*BASELINES, *MODELS]     # all six methods, simple ones first

# Colours, checked for colour-blind readers. Text stays black or grey.
INK, GREY, GRID, LIGHT_GREY = "#1c2421", "#55605a", "#e2e5e0", "#8a938e"
BRASS, GREEN, PINE, RED = "#b8821b", "#2a8c74", "#1f6f5f", "#b4452f"


# ----------------------------------------------------------------- 1. ERRORS
def load_errors():
    """Read every forecast and work out how far off it was."""
    table = pd.read_csv(s.TABLES / "forecasts.csv", parse_dates=["date"])
    table["year"] = table["date"].dt.year                      # the test year
    table["miss"] = (table["forecast"] - table["actual"]).abs()      # in MKWh
    table["miss_pct"] = 100 * table["miss"] / table["actual"]        # in %
    return table


def yearly(table):
    """MAE and MAPE for every variant, target, method, seed and test year."""
    keys = ["variant", "target", "method", "seed", "year"]
    return (table.groupby(keys)[["miss", "miss_pct"]].mean()   # average 12 months
            .rename(columns={"miss": "mae", "miss_pct": "mape"}).reset_index())


def saving_interval(naive_miss, model_miss):
    """95% range for the MAE saving, found by re-drawing the 36 test months.

    This is the "block bootstrap". We ask: if history had dealt us a slightly
    different set of months, would the saving still be there? If the range
    includes zero, the saving could be luck.
    """
    saving = np.asarray(naive_miss) - np.asarray(model_miss)   # + means better
    n = len(saving)                                            # 36 months
    generator = np.random.default_rng(s.BOOTSTRAP_SEED)        # repeatable
    blocks = int(np.ceil(n / s.BLOCK_MONTHS))                  # runs per re-draw
    starts = generator.integers(0, n, size=(s.BOOTSTRAP_ROUNDS, blocks))
    # Turn each start into 6 months in a row. "% n" wraps round at the end.
    months = (starts[:, :, None] + np.arange(s.BLOCK_MONTHS)) % n
    averages = saving[months.reshape(s.BOOTSTRAP_ROUNDS, -1)[:, :n]].mean(axis=1)
    return np.percentile(averages, [2.5, 97.5])                # the middle 95%


def compare(table, target, method, reference):
    """Compare one method with one simple method, using our rule."""
    def monthly_miss(name):
        """Average miss for each month (averaged over the five seeds)."""
        rows = table[(table["target"] == target) & (table["method"] == name)]
        return rows.groupby("date")["miss"].mean()
    ours, theirs = monthly_miss(method), monthly_miss(reference)
    low, high = saving_interval(theirs, ours)
    # In how many of the three years was our average miss smaller?
    by_year = theirs.groupby(theirs.index.year).mean() > ours.groupby(ours.index.year).mean()
    return {"saving_pct": 100 * (1 - ours.mean() / theirs.mean()),
            "years_better": int(by_year.sum()), "low": low, "high": high,
            "meaningful": bool(by_year.all() and low > 0)}


# ------------------------------------------------------- 2. SHAP STABILITY
def shap_stability(ending=""):
    """Measure whether the top three features stay the same."""
    table = pd.read_csv(s.TABLES / f"shap_importance{ending}.csv")   # from step 6

    def top3(target, model, year, seed):
        """The three most important features of one trained model."""
        rows = table[(table["target"] == target) & (table["model"] == model)
                     & (table["test_year"] == year) & (table["seed"] == seed)]
        return set(rows.nlargest(3, "importance")["feature"])

    def shared(groups):
        """Average number of features (0 to 3) shared by every pair of groups."""
        return np.mean([len(a & b) for a, b in combinations(groups, 2)])

    rows = []                                                  # collects results
    for model in MODELS:
        for target in s.TARGETS:
            rows.append({
                "target": target, "method": model,
                # Same seed, different test years.
                "top3_shared_across_years": np.mean([shared(
                    [top3(target, model, y, seed) for y in s.TEST_YEARS]) for seed in s.SEEDS]),
                # Same test year, different seeds.
                "top3_shared_across_seeds": np.mean([shared(
                    [top3(target, model, y, seed) for seed in s.SEEDS]) for y in s.TEST_YEARS]),
                # Same year and seed: commercial compared with domestic.
                "top3_shared_across_sectors": np.mean([
                    len(top3("commercial", model, y, seed) & top3("domestic", model, y, seed))
                    for y in s.TEST_YEARS for seed in s.SEEDS])})
    return pd.DataFrame(rows), table


def average_importance(table):
    """Average SHAP importance. A feature that was not selected counts as 0."""
    runs = len(s.TEST_YEARS) * len(s.SEEDS)                    # 15 runs
    total = table.groupby(["target", "model", "feature"])["importance"].sum()
    return (total / runs).rename("importance").reset_index()


# ----------------------------------------------------------- 3. MAIN SUMMARY
def make_summary(errors, per_year, stability, importance, design="main"):
    """One row per target and method, with all three axes side by side."""
    main = per_year[per_year["variant"].isin(["baseline", design])]
    main_errors = errors[errors["variant"].isin(["baseline", design])]
    rows = []                                                  # collects results
    for target in s.TARGETS:
        for method in METHODS:
            part = main[(main["target"] == target) & (main["method"] == method)]
            by_seed = part.groupby("seed")[["mae", "mape"]].mean()   # 1 row per seed
            by_year = part.groupby("year")["mape"].mean()            # 1 row per year
            row = {"target": target, "method": method,
                   # Axis 1: accuracy.
                   "mae_mkwh": by_seed["mae"].mean(), "mape_pct": by_seed["mape"].mean(),
                   **{f"mape_{year}": by_year[year] for year in s.TEST_YEARS},
                   # Axis 2: stability.
                   "mape_sd_seeds": by_seed["mape"].std() if len(by_seed) > 1 else 0.0,
                   "mape_range_years": by_year.max() - by_year.min()}
            # Is it meaningfully better than each simple method?
            for reference, short in zip(BASELINES, ["naive", "trend", "growth"]):
                if method == reference:                        # itself? skip it
                    continue
                result = compare(main_errors, target, method, reference)
                if reference == NAIVE:                         # full detail here
                    row.update({"saving_vs_naive_pct": result["saving_pct"],
                                "saving_low_mkwh": result["low"],
                                "saving_high_mkwh": result["high"],
                                "years_better_than_naive": result["years_better"]})
                row[f"meaningfully_beats_{short}"] = result["meaningful"]
            # Axis 3: explainability (ML models only).
            if method in MODELS:
                top = importance[(importance["target"] == target)
                                 & (importance["model"] == method)]
                row["top3_features"] = ", ".join(top.nlargest(3, "importance")["feature"])
                same = stability[(stability["target"] == target)
                                 & (stability["method"] == method)].iloc[0]
                row.update({k: same[k] for k in stability.columns if k.startswith("top3_")})
            rows.append(row)
    return pd.DataFrame(rows)


def make_variants(errors, per_year):
    """Every variant of every model, judged by the same rule as the main one."""
    rows = []                                                  # collects results
    for variant in s.VARIANTS:
        # Put this variant's forecasts next to the simple methods.
        table = errors[errors["variant"].isin(["baseline", variant])]
        part = per_year[per_year["variant"] == variant]
        for target in s.TARGETS:
            for model in MODELS:
                mine = part[(part["target"] == target) & (part["method"] == model)]
                by_year = mine.groupby("year")["mape"].mean()
                naive = compare(table, target, model, NAIVE)
                growth = compare(table, target, model, "Naive + latest growth")
                rows.append({"variant": variant, "target": target, "method": model,
                             "mape_pct": by_year.mean(),
                             **{f"mape_{y}": by_year[y] for y in s.TEST_YEARS},
                             "saving_vs_naive_pct": naive["saving_pct"],
                             "saving_low_mkwh": naive["low"],
                             "saving_high_mkwh": naive["high"],
                             "years_better_than_naive": naive["years_better"],
                             "meaningfully_beats_naive": naive["meaningful"],
                             "saving_vs_growth_pct": growth["saving_pct"],
                             "meaningfully_beats_growth": growth["meaningful"]})
    return pd.DataFrame(rows)


def make_economics_value(errors):
    """Compare each model WITH economic data to the same model WITHOUT it."""
    # The designs from before the new drivers, so that only the economy differs.
    pairs = {"level": ("original", "original_no_economics"),
             "change": ("original_predict_change", "original_predict_change_no_economics")}
    groups = pd.read_csv(s.TABLES / "placebo_groups.csv")      # five fakes together
    rows = []                                                  # collects results
    for design, (with_it, without_it) in pairs.items():
        for target in s.TARGETS:
            for model in MODELS:
                # Label the two versions as two "methods", then reuse compare().
                part = errors[(errors["target"] == target) & (errors["method"] == model)
                              & errors["variant"].isin([with_it, without_it])]
                part = part.assign(method=part["variant"])
                result = compare(part, target, with_it, without_it)
                # How many of the 20 fake groups did at least as well as the
                # real indicators? (Only run for the "change" design.)
                as_good = np.nan
                if design == "change":
                    fakes = groups[(groups["target"] == target) & (groups["model"] == model)]
                    real_mae = part[part["variant"] == with_it]["miss"].mean()
                    as_good = 100 * (fakes.groupby("group")["mae"].mean() <= real_mae).mean()
                rows.append({"design": design, "target": target, "model": model,
                             "saving_from_economics_pct": result["saving_pct"],
                             "saving_low_mkwh": result["low"],
                             "saving_high_mkwh": result["high"],
                             "years_better": result["years_better"],
                             "meaningful": result["meaningful"],
                             "fake_groups_as_good_pct": as_good})
    return pd.DataFrame(rows)


# ------------------------------------------------------ 4. FEATURES THAT LAST
def make_survivors():
    """Count in how many of the 15 runs each feature survived selection."""
    table = pd.read_csv(s.TABLES / "selected_features.csv")
    table = table[table["variant"] == "main"]                  # main experiment
    counts = (table.groupby(["target", "feature", "test_year"])["survived"].sum()
              .unstack("test_year"))                           # one column per year
    counts["all_15_runs"] = counts.sum(axis=1)                 # 3 years x 5 seeds
    counts["passed_filter"] = table.groupby(["target", "feature"])["passed_filter"].sum()
    return (counts.reset_index()
            .sort_values(["target", "all_15_runs"], ascending=[True, False]))


def make_indicator_verdicts():
    """Did adding each indicator reduce the error, beyond what luck would do?"""
    tests = pd.read_csv(s.TABLES / "indicator_tests.csv")
    wide = tests.pivot_table(index=["design", "target", "model", "added"],
                             columns="test_year", values="mae")
    without = wide.xs("nothing", level="added")                # error without it
    rows = []                                                  # collects results
    for (design, target, model, added), error in wide.iterrows():
        if added == "nothing":                                 # the start point
            continue
        # Percentage change in the error. Below zero = the indicator helped.
        change = 100 * (error / without.loc[(design, target, model)] - 1)
        rows.append({"design": design, "target": target, "model": model, "added": added,
                     **{f"change_{year}": change[year] for year in s.TEST_YEARS},
                     "change_mean": change.mean(),
                     "years_helped": int((change < 0).sum())})
    table = pd.DataFrame(rows)
    fake = table["added"].str.startswith("placebo")            # which are fake
    real = table[~fake].copy()
    # For each real indicator: what share of the 20 fake ones did at least as
    # well, for the same design, target and model? Small = "not just luck".
    real["placebos_as_good_pct"] = [
        100 * (table[fake & (table["design"] == r.design) & (table["target"] == r.target)
                     & (table["model"] == r.model)]["change_mean"]
               <= r.change_mean).mean() for r in real.itertuples()]
    # Our rule: it helped in all three years AND at most 5% of fakes matched it.
    real["genuine_help"] = (real["years_helped"] == 3) & (real["placebos_as_good_pct"] <= 5)
    return real, table[fake]


# ------------------------------------------- 5. NUMBERS FOR THE SIMPLE CHARTS
# Plain names for readers who do not know the technical ones.
PLAIN_NAMES = {
    "Seasonal naive": "Same month last year",
    "Trend + month": "Straight-line trend",
    "Naive + latest growth": "Last year + latest growth",
    **{model: model for model in MODELS},                      # models keep theirs
}

# Many features are versions of the same thing, such as CPI 1 and 3 months ago.
# This gives each family of features one plain name.
INPUT_GROUPS = {
    "consumption": "Past electricity use",
    "month": "Time of year",
    "ipi_manufacturing": "Manufacturing output",
    "cpi": "Consumer prices",
    "exports": "Exports",
    "imports": "Imports",
    "unemployment": "Unemployment rate",
    "temperature": "Temperature",
    "working_days": "Working days",
    "ramadan_share": "Ramadan",
}


def make_shap_shares(shap_table, model):
    """Share of the total SHAP importance for each family of inputs, in %."""
    rows = shap_table[shap_table["model"] == model].copy()
    # Cut off the ending: cpi_lag3 -> cpi, and month_02 -> month.
    family = rows["feature"].str.replace(r"(_lag\d+|_\d\d)$", "", regex=True)
    rows["input"] = family.map(INPUT_GROUPS)
    by_year = (rows.groupby(["target", "input", "test_year"])["importance"].sum()
               .unstack("test_year").fillna(0))                # one column per year
    by_year["average"] = by_year.sum(axis=1)                   # all years together
    # Divide by each sector's total, so that every column adds up to 100%.
    shares = 100 * by_year / by_year.groupby("target").transform("sum")
    return shares.reset_index()


def make_real_vs_random(errors):
    """The miss with no economic data, with real data, and with random numbers.

    This uses the "yearly change" design, the only one where economic data
    seemed to help. For random numbers we take the middle one of 20 tries.
    """
    groups = pd.read_csv(s.TABLES / "placebo_groups.csv")      # random series
    miss = errors.groupby(["variant", "target", "method"])["miss"].mean()
    rows = []                                                  # collects results
    for target in s.TARGETS:
        for model in MODELS:
            tries = groups[(groups["target"] == target) & (groups["model"] == model)]
            each_try = tries.groupby("group")["mae"].mean()    # one miss per try
            real = miss["original_predict_change", target, model]
            rows.append({"target": target, "model": model,
                         "without": miss["original_predict_change_no_economics", target, model],
                         "real": real, "random": each_try.median(),
                         # In how many of the 20 tries was random at least as good?
                         "tries_as_good": (each_try <= real).sum()})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------- 6. CHARTS
# Each chart has one message, written in its title.
def tidy(axis, title):
    """Give every chart the same plain look."""
    axis.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
    for side in ("top", "right", "left"):
        axis.spines[side].set_visible(False)                   # remove the box
    axis.spines["bottom"].set_color(GRID)
    axis.tick_params(colors=INK, labelsize=10, length=0)
    axis.set_axisbelow(True)                                   # grid behind data


def draw_bars(axis, names, values, colours, words):
    """Sideways bars, first one on top, with the value written beside each."""
    position = np.arange(len(values))                          # one row per bar
    axis.barh(position, values, color=colours, height=0.65)
    for row, (value, word) in enumerate(zip(values, words)):
        axis.text(value + 0.02 * max(values), row, word, va="center", fontsize=10, color=INK)
    axis.set_yticks(position, names)
    axis.invert_yaxis()                                        # first bar on top
    axis.set_xlim(0, 1.25 * max(values))                       # room for the words
    axis.set_xticks([])                                        # the words are enough


def finish(figure, title, note, file_name):
    """Add the title and the note, then save the picture."""
    figure.suptitle(title, x=0.01, ha="left", fontsize=14, color=INK, fontweight="bold")
    figure.text(0.01, 0.01, note, fontsize=9, color=GREY)
    figure.savefig(s.CHARTS / file_name, dpi=150)
    plt.close(figure)


def chart_forecasts(errors, best):
    """2024: the real line, the simple formula and the best ML model."""
    figure, axes = plt.subplots(3, 1, figsize=(9, 10.5), sharex=True)
    lines = [(GROWTH, BRASS, "baseline"), (best, GREEN, "main")]
    for axis, (target, name) in zip(axes, s.TARGETS.items()):
        for method, colour, variant in lines:
            rows = errors[(errors["target"] == target) & (errors["method"] == method)
                          & (errors["variant"] == variant) & (errors["year"] == 2024)]
            values = rows.groupby("date")["forecast"].mean()   # average of seeds
            axis.plot(values.index, values, color=colour, linewidth=2.2,
                      label=f"Forecast: {PLAIN_NAMES[method]}")
        actual = rows.groupby("date")["actual"].first()        # the real numbers
        axis.plot(actual.index, actual, color=INK, linewidth=2.6, marker="o",
                  markersize=5, label="Actual")
        tidy(axis, name)
        axis.grid(axis="y", color=GRID, linewidth=0.8)
        axis.set_ylabel("MKWh", color=GREY, fontsize=10)
        axis.yaxis.set_major_formatter(lambda value, _: f"{value:,.0f}")
    axes[-1].set_xticks(actual.index, [d.strftime("%b") for d in actual.index])
    handles, names = axes[0].get_legend_handles_labels()
    figure.legend(handles, names, loc="upper left", bbox_to_anchor=(0.0, 0.965),
                  ncols=3, frameon=False, fontsize=10)
    figure.tight_layout(rect=(0, 0.03, 1, 0.94))
    finish(figure, "2024: the simple formula follows the real line more closely",
           "MKWh = millions of kilowatt-hours. The vertical axes do not start at zero.",
           "forecast_2024.png")


def chart_average_miss(summary):
    """One bar per method, from the smallest miss to the largest."""
    figure, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for axis, (target, name) in zip(axes, s.TARGETS.items()):
        rows = summary[summary["target"] == target].sort_values("mape_pct")
        draw_bars(axis, [PLAIN_NAMES[m] for m in rows["method"]], rows["mape_pct"].tolist(),
                  [GREEN if m in MODELS else BRASS for m in rows["method"]],
                  [f"{value:.1f}%" for value in rows["mape_pct"]])
        tidy(axis, name)
    figure.tight_layout(rect=(0, 0.06, 1, 0.93))
    finish(figure, "Average miss, 2022-2024: the simple formula has the shortest bar",
           "Brass = simple methods. Green = machine learning. Shorter is better.",
           "average_miss.png")


def chart_real_vs_random(table, best):
    """Three bars per sector: no economic data, real data, random numbers."""
    figure, axes = plt.subplots(1, 3, figsize=(14, 3.2))
    for axis, (target, name) in zip(axes, s.TARGETS.items()):
        row = table[(table["target"] == target) & (table["model"] == best)].iloc[0]
        values = [row["without"], row["real"], row["random"]]
        draw_bars(axis, ["No economic data", "Real economic data", "Random numbers"], values,
                  [LIGHT_GREY, PINE, RED], [f"{value:,.0f} MKWh" for value in values])
        tidy(axis, name)
    figure.tight_layout(rect=(0, 0.08, 1, 0.9))
    finish(figure, "Random numbers helped about as much as real economic data",
           f"Average miss of the {best} when it forecasts the yearly change. Shorter is better.",
           "real_vs_random.png")


def chart_shap(shares, best):
    """What the best model paid attention to, as shares that add up to 100%."""
    figure, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for axis, (target, name) in zip(axes, s.TARGETS.items()):
        rows = shares[shares["target"] == target].sort_values("average", ascending=False)
        draw_bars(axis, rows["input"].tolist(), rows["average"].tolist(), GREEN,
                  [f"{value:.0f}%" for value in rows["average"]])
        tidy(axis, name)
    figure.tight_layout(rect=(0, 0.06, 1, 0.93))
    finish(figure, f"What the {best} relied on (share of SHAP importance)",
           "Average of three test years and five seeds. It shows what the model used, not what "
           "causes electricity use.", "shap_best_model.png")


# -------------------------------------------------------------------- 7. RUN
def main():
    """Run step 8 from start to finish."""
    errors = load_errors()                                     # every miss
    per_year = yearly(errors)                                  # yearly averages
    stability, shap_table = shap_stability()
    importance = average_importance(shap_table)
    summary = make_summary(errors, per_year, stability, importance)
    # The same table for the design without the new drivers, as a check.
    ending = s.RANKED_DESIGNS[s.RANKING_CHECK_DESIGN]
    check, check_shap = shap_stability(ending)
    make_summary(errors, per_year, check, average_importance(check_shap),
                 s.RANKING_CHECK_DESIGN).round(5).to_csv(
        s.TABLES / f"summary{ending}.csv", index=False)
    survivors = make_survivors()
    real, fake = make_indicator_verdicts()

    # The "best" ML model has the lowest MAPE, averaged over the three targets.
    ranking = summary[summary["method"].isin(MODELS)].groupby("method")["mape_pct"].mean()
    best = ranking.idxmin()

    # Save every table, rounded so that it is easy to read.
    # The main table keeps 5 decimals, so that it is only rounded once for reading.
    summary.round(5).to_csv(s.TABLES / "summary.csv", index=False)
    per_year.round(3).to_csv(s.TABLES / "by_year.csv", index=False)
    variants = make_variants(errors, per_year)
    variants.round(3).to_csv(s.TABLES / "variants.csv", index=False)
    economics = make_economics_value(errors)
    economics.round(3).to_csv(s.TABLES / "economics_value.csv", index=False)
    survivors.to_csv(s.TABLES / "surviving_features.csv", index=False)
    real.round(3).to_csv(s.TABLES / "indicator_verdicts.csv", index=False)
    stability.round(3).to_csv(s.TABLES / "shap_stability.csv", index=False)

    shares = make_shap_shares(shap_table, best)                # numbers for the charts
    shares.round(3).to_csv(s.TABLES / "shap_shares.csv", index=False)
    versus = make_real_vs_random(errors)
    versus.round(3).to_csv(s.TABLES / "real_vs_random.csv", index=False)

    chart_forecasts(errors, best)                              # draw the charts
    chart_average_miss(summary)
    chart_real_vs_random(versus, best)
    chart_shap(shares, best)

    print(summary.round(2).to_string(index=False))             # show the result
    print(f"\nBest ML model on average: {best}")
    print(f"Fake series that 'helped' in all three years: "
          f"{100 * (fake['years_helped'] == 3).mean():.0f}% of tests")


if __name__ == "__main__":     # true only when this file is run directly
    main()
