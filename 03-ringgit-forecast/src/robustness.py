"""
robustness.py  -  STEP 11: how robust are the models, and their explanations,
to errors in the data?

Run from the 03-ringgit-forecast folder with:   python src/robustness.py
(run_all.py must have been run first. This takes about two hours.)

Every rule is in section 11 of settings.py, committed before this file was run.

What happens, in order
  0. A clean run, which must give exactly the published results.
  1. Real errors: BNM's two impossible reference rates are put back in.
  2. Simulated errors: shifted days, noise and fake weekend rows, 20 times each.
  3. The shifted days and weekend rows again, with the validation checks on.
  4. A white-box stress test: small worst-case nudges to the test features.
  5. A separate robustness ranking of the three ML models.

The errors are made in memory, on a copy of the reference rate, before the
features and answers are built. data/raw is never written to, and the code
checks this at the end.

It makes, in output/tables:
    robustness_runs.csv           every method in every run
    robustness_top3.csv           the top 3 SHAP features of every trained model
    robustness_real.csv           step 1: the change from the clean results
    robustness_contamination.csv  step 1: which rows each bad day changed
    robustness_summary.csv        steps 2 and 3: average and spread of 20 repeats
    robustness_checks.csv         step 3: days caught and missed, change prevented
    robustness_noise_flags.csv    how many noisy days the checks would flag
    robustness_attack.csv         step 4: the stress test
    robustness_ranking.csv        step 5, and its _opinions, _sensitivity and
                                  _summary files
    robustness_raw_check.csv      proof that data/raw did not change
    robustness_noise_context.csv  added after the results: noise compared with
                                  a normal day's move
    robustness_real_in_context.csv  added after the results: the real errors'
                                  changes, against the simulated ones
                                  (python src/robustness.py --report remakes
                                  both, and the chart)
and output/charts/robustness.png, the robustness chart.

Words used in this file
  BNM     = Bank Negara Malaysia, the central bank
  SHAP    = SHapley Additive exPlanations: how much each feature mattered
  Clean   = the data exactly as used in the published results
  Run     = one full test (6 years x 5 seeds x every method) on one version
            of the data
  Repeat  = the same kind of error made again with a different random seed
"""

import hashlib                     # makes a fingerprint of a file
import pickle                      # saves Python results to a file and back
import sys                         # lets us point Python at the framework folder
from functools import lru_cache    # remembers an answer so it is worked out once
from itertools import product      # makes every combination of a few choices

import numpy as np                 # fast maths on lists of numbers
import pandas as pd                # the main library for working with tables
import shap                        # the SHAP library
from joblib import Parallel, delayed   # uses every processor core, to save time

import settings as s               # our own choices, from settings.py
from explain import BACKGROUND     # the same 100 "normal" days as explain.py
from features import load_daily, make_features, make_target, split
from load_clean import add_policy_rate, line_up, load_series, read
from models import BASELINES, MODELS, choose_features, new_model, up_score
from ranking import criteria_values
from report import compare, find_best_baseline, yearly
from walk_forward import balanced_accuracy

# The shared tools live at the top of the repository, for every project to use.
sys.path.insert(0, str(s.ROOT.parent / "framework"))
import fuzzy_ranking as fr

NAMES = [name for name, _, _ in s.OPINIONS]                    # the five phrases
GRADES = {name: (good, bad) for name, good, bad in s.OPINIONS}   # and their grades

# SHAP's parts must add up to the prediction. Rounding inside the SHAP library
# can leave a tiny gap. We allow at most 0.0001 (0.01 percentage points) and
# save the largest gap of every model, so it can be checked.
SHAP_TOLERANCE = 1e-4

# Finished runs are saved here while the experiment works, so that a crash does
# not lose them. The folder is deleted when everything has finished.
WORK = s.ROOT / "output" / "robustness_work"

# Every simulated setting, in a fixed order. Its place in this list is part of
# its random seed, so the same setting always gets the same errors.
SETTINGS = ([("shift", k) for k in s.SHIFT_DAYS] + [("noise", size) for size in s.NOISE_SIZES]
            + [("weekend", k) for k in s.WEEKEND_ROWS])


# ------------------------------------------------------------- 1. THE DATA
@lru_cache(maxsize=None)                       # read the raw files only once
def raw_series():
    """Every raw series, as load_clean.py reads it."""
    return load_series()


def raw_rate():
    """The reference rate as BNM published it, including the two bad days."""
    return raw_series()["usd"].loc[s.FIRST_DAY:s.LAST_DAY].astype(float)


def clean_rate():
    """The reference rate of the published results: the two bad days left out."""
    return raw_rate().drop(pd.to_datetime(list(s.EXCLUDED_DAYS)))


@lru_cache(maxsize=None)
def traded_range():
    """BNM's highest and lowest traded USD/MYR rate of each day."""
    return read("usd_intraday_range")[["highest_rate", "lowest_rate"]]


def build_daily(rate):
    """Make the daily table from a reference rate, exactly as load_clean.py does.

    The rate decides which days are trading days. Every other series is lined
    up on those days, filling gaps from earlier days only.
    """
    columns = {}                                       # one column per series
    for name, values in raw_series().items():
        columns[name] = rate if name == "usd" else line_up(values, rate.index)[0]
    daily = pd.DataFrame(columns).rename_axis("date")
    add_policy_rate(daily)                             # the OPR columns
    return daily


@lru_cache(maxsize=None)
def clean_answers():
    """The clean answers: was the clean rate higher 5 trading days later?"""
    return make_target(load_daily())                   # from data/clean/daily.csv


# ------------------------------------------------------- 2. MAKING ERRORS
def corrupt(rate, kind, size, rng):
    """Return a corrupted copy of the rate, and the dates that were changed.

    The original is never changed: .copy() makes a new series in memory.
    """
    out = rate.copy()
    if kind == "shift":                                # move k days by 5%
        places = rng.choice(len(out), size=size, replace=False)    # k different days
        signs = rng.choice([-1, 1], size=size)         # up or down, at random
        out.iloc[places] = out.iloc[places] * (1 + signs * s.SHIFT_SIZE)
        return out, out.index[np.sort(places)]
    if kind == "noise":                                # a little noise on every day
        out = out * (1 + rng.normal(0, size, len(out)))
        return out, out.index
    if kind == "weekend":                              # insert fake weekend rows
        # Every Saturday and Sunday that falls between a Friday and the Monday
        # straight after it can be used.
        days = out.index
        fridays = [i for i in range(len(days) - 1)
                   if days[i].day_of_week == 4 and (days[i + 1] - days[i]).days == 3]
        spots = [(days[i] + pd.Timedelta(days=add), i) for i in fridays for add in (1, 2)]
        picked = rng.choice(len(spots), size=size, replace=False)
        new = {}                                       # date -> value
        for number in picked:
            date, i = spots[number]
            # A plausible value: the average of the Friday and the Monday.
            new[date] = (out.iloc[i] + out.iloc[i + 1]) / 2
        out = pd.concat([out, pd.Series(new)]).sort_index()
        return out, pd.DatetimeIndex(sorted(new))
    raise ValueError(f"Unknown kind of error: {kind}")  # catches a typing mistake


def flag_days(rate):
    """The validation checks: which days look impossible, and why.

    A day is flagged if it is a Saturday or Sunday, or if it lies outside that
    day's traded range. Days without a published range cannot be range-checked.
    """
    reason = pd.Series("", index=rate.index)           # "" means not flagged
    traded = traded_range().reindex(rate.index)
    outside = ((rate > traded["highest_rate"] + s.RANGE_TOLERANCE)
               | (rate < traded["lowest_rate"] - s.RANGE_TOLERANCE))
    reason[outside] = "outside the traded range"
    reason[rate.index.day_of_week >= 5] = "weekend"    # 5 = Saturday, 6 = Sunday
    return reason[reason != ""]


def version_of_data(step, kind, size, repeat, checks):
    """Make one version of the reference rate, and describe what was done to it."""
    note = {"step": step, "kind": kind, "size": size, "repeat": repeat,
            "checks": "on" if checks else "off"}
    if step == "clean":
        rate, changed = clean_rate(), pd.DatetimeIndex([])
    elif step == "real":
        rate = raw_rate()
        changed = pd.to_datetime(s.REAL_ERRORS)
    else:
        number = SETTINGS.index((kind, size))          # the setting's fixed number
        rng = np.random.default_rng([s.CORRUPTION_SEED, number, repeat])
        rate, changed = corrupt(clean_rate(), kind, size, rng)
    flagged = flag_days(rate)
    note.update({"days_changed": len(changed), "days_flagged": len(flagged),
                 "caught": int(changed.isin(flagged.index).sum())})
    # A missed day without a traded range could never have been range-checked.
    missed = changed[~changed.isin(flagged.index)]
    no_range = traded_range()["highest_rate"].reindex(missed).isna()
    note.update({"missed": len(missed), "missed_without_range": int(no_range.sum())})
    if checks:                                         # drop every flagged day
        rate = rate.drop(flagged.index)
    note["rows_dropped"] = len(flagged) if checks else 0
    return rate, note


# ------------------------------------------------------- 3. ONE TEST YEAR
def importance(model, X_train, X_test):
    """SHAP importance of each feature, exactly as in explain.py, and the
    largest gap between the parts and the prediction."""
    names = list(X_train.columns)

    def predict(table):
        """Give SHAP's plain number grid its column names back."""
        return model.predict_proba(pd.DataFrame(table, columns=names))[:, 1]

    rows = np.linspace(0, len(X_train) - 1, BACKGROUND).astype(int)
    masker = shap.maskers.Independent(X_train.iloc[rows], max_samples=BACKGROUND)
    parts = shap.Explainer(predict, masker, algorithm="exact")(X_test, silent=True)
    rebuilt = parts.base_values + parts.values.sum(axis=1)
    gap = float(np.abs(rebuilt - up_score(model, X_test).to_numpy()).max())
    assert gap <= SHAP_TOLERANCE, f"SHAP parts do not add up: gap {gap}"
    values = 100 * np.abs(parts.values).mean(axis=0)   # percentage points
    # Round to 5 decimals, exactly as explain.py saves them. A model that uses
    # only two features has a tie at zero for third place. After rounding, the
    # tie is broken the same way as in the published tables (table order).
    return pd.Series(values, index=names).round(5), gap


def top3(values):
    """The three most important features, as report.py chooses them."""
    return set(values.nlargest(3).index)


def one_year(rate, year, seed):
    """Select, train, predict and explain for one test year and one seed.

    rate: the reference rate as it arrived, perhaps with errors in it.
    """
    daily = build_daily(rate)                          # every feature from this rate
    X = make_features(daily, s.VARIANTS[s.ROBUSTNESS_DESIGN])
    y = make_target(daily)                             # answers made from this rate
    X_train, y_train, _, _ = split(X, y, year)         # the past only, with the gap
    # The test days: this year's dates that have a clean answer to mark against.
    marked = clean_answers().dropna().index
    test_days = X.index[(X.index.year == year) & X.index.isin(marked)]
    _, chosen = choose_features(X_train, y_train, seed)
    rows, tops = [], []                                # predictions, SHAP top 3
    for name in MODELS:
        model = new_model(name, seed).fit(X_train[chosen], y_train)
        score = up_score(model, X.loc[test_days, chosen])
        rows.append(pd.DataFrame({"method": name, "seed": seed, "date": test_days,
                                  "score": score.to_numpy()}))
        values, gap = importance(model, X_train[chosen], X.loc[test_days, chosen])
        tops.append({"model": name, "test_year": year, "seed": seed,
                     "top3": " ".join(sorted(top3(values))), "shap_gap": gap})
    # The simple methods. Only the random guess uses the seed, as in step 5.
    for name, method in BASELINES.items():
        if seed == s.SEEDS[0] or name == "Random guess":
            score = method(daily["usd"], y_train, test_days, seed)
            rows.append(pd.DataFrame({"method": name, "seed": seed, "date": test_days,
                                      "score": score.to_numpy()}))
    table = pd.concat(rows)
    table["actual"] = clean_answers().loc[table["date"]].astype(int).to_numpy()
    return table, tops


def one_job(step, kind, size, repeat, checks, year, seed):
    """One version of the data, one test year, one seed."""
    rate, note = version_of_data(step, kind, size, repeat, checks)
    table, tops = one_year(rate, year, seed)
    key = {k: note[k] for k in ("step", "kind", "size", "repeat", "checks")}
    return key, note, table.assign(**key), [{**key, **t} for t in tops]


# ------------------------------------------------------- 4. THE MEASURES
def measures(table):
    """Balanced accuracy and verdict of every method, for one run."""
    table = table.assign(year=table["date"].dt.year,
                         hit=(table["score"] > 0.5) == (table["actual"] == 1))
    per_year = yearly(table)                           # per method, seed and year
    best = find_best_baseline(per_year)                # chosen again for this run
    out = {}
    for method, part in per_year.groupby("method"):
        ba = part["balanced_accuracy"].mean()
        verdict = (compare(table, per_year, method, best)["meaningful"]
                   if method in MODELS else np.nan)    # the rule is for the models
        out[method] = {"balanced_accuracy": ba, "edge_over_chance": ba - s.CHANCE,
                       "meaningful": verdict, "best_baseline": best}
    return out


def summarise_runs(jobs):
    """Turn the finished jobs into one row per run and method."""
    keys = ["step", "kind", "size", "repeat", "checks"]
    tables = pd.concat([table for _, _, table, _ in jobs])
    tops = pd.DataFrame([t for _, _, _, rows in jobs for t in rows])
    notes = pd.DataFrame([note for _, note, _, _ in jobs]).drop_duplicates(keys)
    rows = []                                          # one row per run and method
    for run, table in tables.groupby(keys, sort=False, dropna=False):
        for method, values in measures(table).items():
            rows.append({**dict(zip(keys, run)), "method": method, **values})
    runs = pd.DataFrame(rows).merge(notes, on=keys, how="left")
    return runs, tops


def compare_with_clean(runs, tops):
    """Add the change from the clean run: accuracy, verdict and SHAP overlap."""
    clean = runs[runs["step"] == "clean"].set_index("method")
    runs = runs.assign(
        delta_balanced_accuracy=runs["balanced_accuracy"]
        - runs["method"].map(clean["balanced_accuracy"]),
        verdict_changed=(runs["meaningful"] != runs["method"].map(clean["meaningful"]))
        .where(runs["method"].isin(MODELS)))
    # SHAP overlap: compare each trained model with the clean model of the same
    # test year and seed.
    base = tops[tops["step"] == "clean"].set_index(["model", "test_year", "seed"])["top3"]
    tops = tops.assign(overlap=[len(set(t.split()) & set(base.loc[(m, y, sd)].split()))
                                for t, m, y, sd in tops[["top3", "model", "test_year",
                                                         "seed"]].itertuples(index=False)])
    keys = ["step", "kind", "size", "repeat", "checks"]
    overlap = (tops.groupby(keys + ["model"], dropna=False)["overlap"].mean()
               .rename_axis(keys + ["method"]).rename("shap_overlap").reset_index())
    return runs.merge(overlap, on=keys + ["method"], how="left"), tops


# --------------------------------------------- 5. STEP 1: WHERE ERRORS SPREAD
def contamination():
    """For each real bad day: which feature rows and which answers it changed."""
    clean_daily = build_daily(clean_rate())
    families = s.VARIANTS[s.ROBUSTNESS_DESIGN]
    X_clean, y_clean = make_features(clean_daily, families), make_target(clean_daily)
    rows = []                                          # one row per bad day
    for day in pd.to_datetime(s.REAL_ERRORS):
        rate = pd.concat([clean_rate(), raw_rate().loc[[day]]]).sort_index()
        daily = build_daily(rate)                      # only this one day put back
        X, y = make_features(daily, families), make_target(daily)
        shared = X.index.intersection(X_clean.index)   # dates in both versions
        # A real change, not rounding: running averages can differ by about
        # 1e-16 after a row is inserted, so smaller differences are ignored.
        # (Correction made after the first results: the first version compared
        # exactly and counted 1,755 rows for 2017-10-15 instead of 69.)
        gaps = (X.loc[shared] - X_clean.loc[shared]).abs() > s.CHANGE_TOLERANCE
        changed = shared[gaps.any(axis=1)]
        per_feature = gaps.sum()[gaps.sum() > 0]       # rows changed, per feature
        # An answer compares a day with the day 5 rows later. Count the answers
        # whose "5 rows later" is now a different date, and those that flipped.
        both = y.index.intersection(y_clean.index)     # answers in both versions
        moved = [d for d in both if five_later(daily.index, d) != five_later(clean_daily.index, d)]
        flips = both[(y.loc[both] != y_clean.loc[both]) & y.loc[both].notna()
                     & y_clean.loc[both].notna()]
        rows.append({"day": day.date(), "value": raw_rate().loc[day],
                     "becomes_a_row": day in X.index,
                     "feature_rows_changed": len(changed),
                     "first_changed": changed.min().date() if len(changed) else None,
                     "last_changed": changed.max().date() if len(changed) else None,
                     "feature_rows_in_test_years": int(changed.year.isin(s.TEST_YEARS).sum()),
                     "answers_using_a_different_day": len(moved),
                     "answers_flipped": len(flips),
                     "flipped_dates": " ".join(flips.strftime("%Y-%m-%d")),
                     "rows_per_feature": " ".join(f"{k}={v}" for k, v in per_feature.items())})
    return pd.DataFrame(rows)


def five_later(days, day):
    """The date 5 trading days after this one, or None near the end of the data."""
    place = days.get_loc(day) + s.HORIZON
    return days[place] if place < len(days) else None


# ------------------------------------------------ 6. STEP 4: THE STRESS TEST
def worst_nudge(model, X_test, actual, spread, budget, movable):
    """For every test day, the nudge that gives the true answer the lowest chance.

    Each movable feature goes down by budget x spread, up by the same, or stays.
    Every combination is tried. The first combination is "no change", and
    argmin keeps the first of several equal choices, so a day is only nudged
    if the nudge really makes things worse for the model.
    """
    steps = sorted(product([-1, 0, 1], repeat=len(movable)),
                   key=lambda c: sum(map(abs, c)))     # "no change" comes first
    steps = np.array(steps, dtype=float)               # combinations x features
    shift = np.zeros((len(steps), X_test.shape[1]))    # one row per combination
    where = [X_test.columns.get_loc(c) for c in movable]
    shift[:, where] = steps * budget * spread[movable].to_numpy()
    # Every test day with every combination: days x combinations rows.
    grid = X_test.to_numpy()[:, None, :] + shift[None, :, :]
    flat = pd.DataFrame(grid.reshape(-1, X_test.shape[1]), columns=X_test.columns)
    up = model.predict_proba(flat)[:, 1].reshape(len(X_test), len(steps))
    truth = np.where(actual.to_numpy()[:, None] == 1, up, 1 - up)   # chance of the truth
    best = truth.argmin(axis=1)                        # the worst case for the model
    return pd.DataFrame(grid[np.arange(len(X_test)), best], index=X_test.index,
                        columns=X_test.columns)


def attack_one(year, seed, clean_tops):
    """The stress test for the three clean models of one test year and seed."""
    daily = load_daily()
    X = make_features(daily, s.VARIANTS[s.ROBUSTNESS_DESIGN])
    y = make_target(daily)
    X_train, y_train, X_test, y_test = split(X, y, year)
    _, chosen = choose_features(X_train, y_train, seed)
    movable = [c for c in chosen if c not in s.NOT_ATTACKED]
    spread = X_train[chosen].std()                     # measured on training days only
    rows = []                                          # one row per model and budget
    for name in MODELS:
        model = new_model(name, seed).fit(X_train[chosen], y_train)
        clean_score = up_score(model, X_test[chosen])
        for budget in s.ATTACK_BUDGETS:
            nudged = worst_nudge(model, X_test[chosen], y_test, spread, budget, movable)
            score = up_score(model, nudged)
            values, gap = importance(model, X_train[chosen], nudged)
            tops = top3(values)
            clean_top = set(clean_tops.loc[(name, year, seed)].split())
            rows.append({"model": name, "budget": budget, "test_year": year, "seed": seed,
                         "clean_ba": 100 * balanced(y_test, clean_score),
                         "attacked_ba": 100 * balanced(y_test, score),
                         "answers_flipped": int(((score > 0.5) != (clean_score > 0.5)).sum()),
                         "test_days": len(y_test), "shap_overlap": len(tops & clean_top),
                         "shap_gap": gap})
    return rows


def balanced(actual, score):
    """Balanced accuracy, as a share from 0 to 1 (the same rule as step 5)."""
    return balanced_accuracy(actual, score)


# --------------------------------------------------- 7. STEP 5: THE RANKING
def robustness_ranking(summary, attack):
    """Rank the three ML models on the five criteria of section 11."""
    ml = summary[summary["method"].isin(MODELS)]
    # Accuracy and explanation robustness, one value per setting first.
    sizes, overlaps = [], []                           # one table per setting
    for kind in ["shift", "noise"]:
        part = ml[(ml["kind"] == kind) & (ml["checks"] == "off")]
        sizes.append(part.set_index(["size", "method"])["mean_abs_delta"])
        overlaps.append(part.set_index(["size", "method"])["shap_overlap_mean"])
    by_model = attack.assign(change=(attack["attacked_ba"] - attack["clean_ba"]).abs())
    sizes.append(by_model.groupby(["budget", "model"])["change"].mean()
                 .rename_axis(["size", "method"]))
    overlaps.append(by_model.groupby(["budget", "model"])["shap_overlap"].mean()
                    .rename_axis(["size", "method"]))
    committed = criteria_values(s.ROBUSTNESS_DESIGN).loc[MODELS]   # sections 7 and 9
    values = pd.DataFrame({
        "edge_over_chance": committed["edge_over_chance"],
        "accuracy_robustness": pd.concat(sizes).groupby("method").mean(),
        "explanation_robustness": pd.concat(overlaps).groupby("method").mean(),
        "seed_stability": committed["seed_stability"],
        "year_stability": committed["year_stability"],
    }).loc[MODELS]
    names = list(s.ROBUSTNESS_CRITERIA)
    weights = dict(s.ROBUSTNESS_WEIGHTS)               # the three named settings
    if s.DOUBLE_ONE_CRITERION:                         # then each criterion doubled
        for name, w in zip(names, fr.double_one(len(names))):
            weights[f"double_{name}"] = w
    flag = {m: s.NO_SKILL_FLAG if e <= 0 else "" for m, e in values["edge_over_chance"].items()}
    opinions, rankings = [], []                        # collect the results
    for bands, scale in s.BAND_SCALES.items():         # three band widths
        far, phrases = fr.rule_based_opinions(values, s.ROBUSTNESS_CRITERIA, s.BAND_LIMITS,
                                              NAMES, s.CHANCE, scale)
        for method in values.index:
            for name in names:
                opinions.append({"bands": bands, "method": method, "criterion": name,
                                 "value": values.loc[method, name],
                                 "distance_pct": 100 * far.loc[method, name],
                                 "opinion": phrases.loc[method, name],
                                 "source": s.OPINION_LABEL})
        for setting, w in weights.items():
            result = fr.rank([phrases], w, GRADES, s.TOP_GRADE)
            rankings.append(result.reset_index().assign(bands=bands, weights=setting))
    everything = pd.concat(rankings)
    everything["flag"] = everything["method"].map(flag)
    everything = everything[["bands", "weights", "method", "good", "bad", "score", "rank",
                             "flag"]]
    main_one = everything[(everything["bands"] == "main") & (everything["weights"] == "equal")]
    summary_table = (everything.groupby("method", sort=False)["rank"]
                     .agg(settings="count", times_first=lambda r: (r == 1).sum(),
                          best_rank="min", worst_rank="max").reset_index())
    return (main_one.drop(columns=["bands", "weights"]), pd.DataFrame(opinions),
            everything, summary_table)


# -------------------------------------------------------- 8. THE SUMMARIES
def summarise_repeats(runs):
    """Average and spread over the 20 repeats of every simulated setting."""
    simulated = runs[runs["step"] == "simulated"]
    groups = simulated.groupby(["kind", "size", "checks", "method"], sort=False)
    return pd.DataFrame({
        "repeats": groups.size(),
        "delta_mean": groups["delta_balanced_accuracy"].mean(),
        "delta_sd": groups["delta_balanced_accuracy"].std(),
        "mean_abs_delta": groups["delta_balanced_accuracy"].apply(lambda d: d.abs().mean()),
        "verdict_changed_pct": 100 * groups["verdict_changed"].mean(),
        "shap_overlap_mean": groups["shap_overlap"].mean(),
        "shap_overlap_sd": groups["shap_overlap"].std(),
        "days_changed_mean": groups["days_changed"].mean(),
        "caught_mean": groups["caught"].mean(),
        "missed_mean": groups["missed"].mean(),
    }).reset_index()


def summarise_checks(summary, runs):
    """Step 3: what the checks caught, and how much change they prevented."""
    rows = []                                          # one row per setting and method
    for (kind, size, method), part in summary.groupby(["kind", "size", "method"], sort=False):
        if kind not in s.CHECKED_STEPS:
            continue
        off = part[part["checks"] == "off"].iloc[0]
        on = part[part["checks"] == "on"].iloc[0]
        notes = runs[(runs["kind"] == kind) & (runs["size"] == size)
                     & (runs["checks"] == "on") & (runs["method"] == method)]

        def prevented(before, after):
            """The share of a change that the checks stopped, in %."""
            return 100 * (1 - after / before) if before > 0 else np.nan
        rows.append({"kind": kind, "size": size, "method": method,
                     "days_changed": on["days_changed_mean"],
                     "caught_mean": on["caught_mean"], "missed_mean": on["missed_mean"],
                     "missed_without_range": notes["missed_without_range"].mean(),
                     "rows_dropped_mean": notes["rows_dropped"].mean(),
                     "abs_delta_off": off["mean_abs_delta"], "abs_delta_on": on["mean_abs_delta"],
                     "accuracy_change_prevented_pct": prevented(off["mean_abs_delta"],
                                                                on["mean_abs_delta"]),
                     "verdict_changed_off_pct": off["verdict_changed_pct"],
                     "verdict_changed_on_pct": on["verdict_changed_pct"],
                     "overlap_lost_off": 3 - off["shap_overlap_mean"],
                     "overlap_lost_on": 3 - on["shap_overlap_mean"],
                     "shap_change_prevented_pct": prevented(3 - off["shap_overlap_mean"],
                                                            3 - on["shap_overlap_mean"])})
    return pd.DataFrame(rows)


def noise_flags():
    """How many days of the noisy data the checks would flag (step 2b)."""
    rows = []                                          # one row per noise size
    for size in s.NOISE_SIZES:
        shares = []
        for repeat in range(s.CORRUPTION_REPEATS):
            rate, note = version_of_data("simulated", "noise", size, repeat, False)
            shares.append(100 * note["days_flagged"] / len(rate))
        rows.append({"size": size, "days_flagged_pct_mean": np.mean(shares),
                     "days_flagged_pct_min": np.min(shares),
                     "days_flagged_pct_max": np.max(shares)})
    return pd.DataFrame(rows)


def fingerprint():
    """A fingerprint of every file in data/raw, to prove that none was changed."""
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(s.RAW.glob("*")) if p.is_file()}


# ------------------------------------------- 9. AFTER THE RESULTS: CONTEXT
def noise_context():
    """How big is the noise, compared with a normal day's move of the rate?

    ADDED AFTER THE RESULTS, as context only. It changes no result. A normal
    day's move is the size of the change from one trading day to the next in
    the clean reference rate, 2016 to 2024, ignoring up or down.
    """
    moves = 100 * clean_rate().pct_change().abs().dropna()    # in %
    rows = []                                          # one row per noise level
    for size in s.NOISE_SIZES:
        rows.append({"noise_sd_pct": 100 * size,
                     "typical_move_mean_pct": moves.mean(),
                     "typical_move_median_pct": moves.median(),
                     "noise_as_multiple_of_mean": 100 * size / moves.mean(),
                     "noise_as_multiple_of_median": 100 * size / moves.median()})
    return pd.DataFrame(rows)


def real_in_context():
    """Were the real errors' changes unusual, compared with the simulated runs?

    ADDED AFTER THE RESULTS, as context only. For each ML model: the change
    caused by the two real errors, the range of changes over every simulated
    repeat with the checks off, and the share of "small error" repeats (1 or 5
    shifted days or weekend rows) whose change was at least as large.
    """
    runs = pd.read_csv(s.TABLES / "robustness_runs.csv")
    real = pd.read_csv(s.TABLES / "robustness_real.csv").set_index("method")
    simulated = runs[(runs["step"] == "simulated") & (runs["checks"] == "off")]
    small = simulated[simulated["kind"].isin(["shift", "weekend"]) & (simulated["size"] <= 5)]
    rows = []                                          # one row per ML model
    for model in MODELS:
        mine, few = simulated[simulated["method"] == model], small[small["method"] == model]
        change, overlap = real.loc[model, "delta_balanced_accuracy"], real.loc[model, "shap_overlap_real"]
        rows.append({"model": model, "real_delta": change, "real_overlap": overlap,
                     "simulated_delta_min": mine["delta_balanced_accuracy"].min(),
                     "simulated_delta_max": mine["delta_balanced_accuracy"].max(),
                     "small_repeats": len(few),
                     "small_repeats_change_as_large_pct":
                         100 * (few["delta_balanced_accuracy"].abs() >= abs(change)).mean(),
                     "small_repeats_overlap_as_low_pct": 100 * (few["shap_overlap"] <= overlap).mean()})
    return pd.DataFrame(rows)


def chart_robustness():
    """Change in balanced accuracy and SHAP overlap, against the size of the error.

    One column per kind of error (checks off), and one for the stress test.
    """
    import matplotlib                                  # the drawing library
    matplotlib.use("Agg")                              # draw to a file, open no window
    import matplotlib.pyplot as plt
    from report import GREY, GRID, INK, finish, tidy   # the project's chart style
    summary = pd.read_csv(s.TABLES / "robustness_summary.csv")
    attack = pd.read_csv(s.TABLES / "robustness_attack.csv")
    off = summary[(summary["checks"] == "off") & summary["method"].isin(MODELS)]
    # Each model keeps one colour and one line style in every panel.
    looks = {"Random Forest": ("#1f6f5f", "-", "o"), "Logistic Regression": ("#2a8c74", "--", "s"),
             "AdaBoost": ("#8a6a1b", ":", "^")}
    columns = [("shift", "Shifted days (5%)", "days changed", "{:.0f}"),
               ("weekend", "Fake weekend rows", "rows added", "{:.0f}"),
               ("noise", "Noise on every day", "noise, % of the rate", "{:.1%}"),
               ("attack", "White-box stress test", "budget, share of a standard deviation", "{:.1%}")]
    figure, axes = plt.subplots(2, 4, figsize=(15, 7.2), sharey="row")
    for col, (kind, title, label, fmt) in enumerate(columns):
        for model, (colour, style, marker) in looks.items():
            if kind == "attack":
                part = attack[attack["model"] == model]
                x, delta, overlap = part["budget"], part["delta_mean"], part["shap_overlap_mean"]
            else:
                part = off[(off["kind"] == kind) & (off["method"] == model)]
                x, delta, overlap = part["size"], part["delta_mean"], part["shap_overlap_mean"]
            places = range(len(x))                     # equal spacing for every size
            for row, values in enumerate([delta, overlap]):
                axes[row, col].plot(places, values, color=colour, linestyle=style, marker=marker,
                                    linewidth=2.2, markersize=7, label=model)
                axes[row, col].set_xticks(list(places), [fmt.format(v) for v in x])
        axes[0, col].axhline(0, color=INK, linewidth=1)   # no change in accuracy
        axes[1, col].axhline(3, color=INK, linewidth=1)   # all 3 features the same
        tidy(axes[0, col], title)
        tidy(axes[1, col], "")
        axes[1, col].set_xlabel(label, color=GREY, fontsize=10)
        for row in (0, 1):
            axes[row, col].grid(axis="y", color=GRID, linewidth=0.8)
    axes[0, 0].set_ylabel("Change in balanced accuracy\n(percentage points)", color=GREY)
    axes[1, 0].set_ylabel("Top-3 SHAP features\nstill the same (of 3)", color=GREY)
    axes[1, 0].set_ylim(0, 3.2)                        # starts at zero: none the same
    handles, names = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, names, loc="upper left", bbox_to_anchor=(0.0, 0.94), ncols=3,
                  frameon=False, fontsize=10)
    figure.tight_layout(rect=(0, 0.04, 1, 0.88))
    finish(figure, "Data errors changed the explanations more than the accuracy; the stress test did the opposite",
           "Averages of 20 repeats, checks off. Stress test: averages of 30 trained models. The upper "
           "axes do not start at zero.", "robustness.png")


def report():
    """Remake the context table and the chart from the saved tables."""
    save(noise_context(), "noise_context")
    save(real_in_context(), "real_in_context")
    chart_robustness()


# -------------------------------------------------------------------- 10. RUN
def all_jobs():
    """Every run of steps 0 to 3, split into one job per test year and seed."""
    runs = [("clean", "none", 0, 0, False), ("real", "real", 0, 0, False)]
    for kind, size in SETTINGS:                        # step 2: checks off
        runs += [("simulated", kind, size, r, False) for r in range(s.CORRUPTION_REPEATS)]
    for kind, size in SETTINGS:                        # step 3: checks on
        if kind in s.CHECKED_STEPS:
            runs += [("simulated", kind, size, r, True) for r in range(s.CORRUPTION_REPEATS)]
    return [(*run, year, seed) for run in runs for year in s.TEST_YEARS for seed in s.SEEDS]


def run_with_checkpoints(jobs):
    """Do every job, saving each finished run (30 jobs) to WORK straight away.

    A run that was saved earlier is loaded instead of being done again.
    """
    WORK.mkdir(parents=True, exist_ok=True)
    size = len(s.TEST_YEARS) * len(s.SEEDS)            # jobs in one run
    runs = [jobs[i:i + size] for i in range(0, len(jobs), size)]

    def path(run):
        """The file name of one run, made from its description."""
        step, kind, size_, repeat, checks = run[0][:5]
        return WORK / f"{step}_{kind}_{size_}_{repeat}_{'on' if checks else 'off'}.pkl"

    to_do = [run for run in runs if not path(run).exists()]
    print(f"{len(runs) - len(to_do)} runs were already saved; {len(to_do)} to do", flush=True)
    pending = [job for run in to_do for job in run]
    finished, count = [], 0                            # the results of the current run
    # "generator" hands back results in order as soon as they are ready.
    for result in Parallel(n_jobs=-1, verbose=5, return_as="generator")(
            delayed(one_job)(*job) for job in pending):
        finished.append(result)
        if len(finished) == size:                      # a whole run is done: save it
            path(to_do[count]).write_bytes(pickle.dumps(finished))
            finished, count = [], count + 1
    done = []                                          # every run, in order
    for run in runs:
        done += pickle.loads(path(run).read_bytes())
    return done


def check_clean(runs, tops):
    """The clean run must give exactly the published predictions and SHAP."""
    saved = pd.read_csv(s.TABLES / "predictions.csv", parse_dates=["date"])
    saved = saved[saved["variant"].isin(["baseline", s.ROBUSTNESS_DESIGN])]
    published = saved.set_index(["method", "seed", "date"])["score"].sort_index()
    mine = runs.set_index(["method", "seed", "date"])["score"].sort_index()
    assert mine.index.equals(published.index), "the clean run has different days"
    assert np.allclose(mine, published, atol=1e-6), "the clean run gives other predictions"
    shap_saved = pd.read_csv(s.TABLES / "shap_importance.csv")
    for (model, year, seed), part in shap_saved.groupby(["model", "test_year", "seed"]):
        want = set(part.set_index("feature")["importance"].nlargest(3).index)
        got = tops[(tops["model"] == model) & (tops["test_year"] == year)
                   & (tops["seed"] == seed)]["top3"].iloc[0]
        assert set(got.split()) == want, f"other SHAP top 3: {model} {year} {seed}"


def save(table, name):
    """Save one result table in output/tables, rounded for reading."""
    table.round(5).to_csv(s.TABLES / f"robustness_{name}.csv", index=False)


def redo_contamination():
    """Remake only the contamination table (used for the correction above)."""
    save(contamination(), "contamination")


def main():
    """Run step 11 from start to finish."""
    before = fingerprint()                             # data/raw at the start
    jobs = all_jobs()
    print(f"{len(jobs)} jobs: every test year and seed of every version of the data",
          flush=True)
    done = run_with_checkpoints(jobs)
    clean_table = pd.concat([table for key, _, table, _ in done if key["step"] == "clean"])
    clean_tops = pd.DataFrame([t for key, _, _, rows in done if key["step"] == "clean"
                               for t in rows])
    check_clean(clean_table, clean_tops)               # stop if it is not identical
    print("The clean run gives exactly the published results.", flush=True)
    runs, tops = summarise_runs(done)
    runs, tops = compare_with_clean(runs, tops)
    save(runs, "runs")
    save(tops, "top3")
    real = runs[runs["step"].isin(["clean", "real"])].pivot_table(
        index="method", columns="step", values=["balanced_accuracy", "edge_over_chance",
                                                "meaningful", "shap_overlap"],
        aggfunc="first")
    real.columns = [f"{a}_{b}" for a, b in real.columns]
    real["delta_balanced_accuracy"] = real["balanced_accuracy_real"] - real["balanced_accuracy_clean"]
    save(real.reset_index(), "real")
    save(contamination(), "contamination")
    summary = summarise_repeats(runs)
    save(summary, "summary")
    save(summarise_checks(summary, runs), "checks")
    save(noise_flags(), "noise_flags")

    print("Step 4: the stress test", flush=True)
    base = clean_tops.set_index(["model", "test_year", "seed"])["top3"]
    attack = Parallel(n_jobs=-1)(delayed(attack_one)(year, seed, base)
                                 for year in s.TEST_YEARS for seed in s.SEEDS)
    attack = pd.DataFrame([row for rows in attack for row in rows])
    save(attack, "attack_runs")
    grouped = attack.groupby(["model", "budget"], sort=False)
    save(pd.DataFrame({
        "clean_ba": grouped["clean_ba"].mean(), "attacked_ba": grouped["attacked_ba"].mean(),
        "delta_mean": (grouped["attacked_ba"].mean() - grouped["clean_ba"].mean()),
        "mean_abs_delta": grouped.apply(lambda g: (g["attacked_ba"] - g["clean_ba"]).abs().mean()),
        "answers_flipped_pct": 100 * grouped["answers_flipped"].sum() / grouped["test_days"].sum(),
        "shap_overlap_mean": grouped["shap_overlap"].mean(),
        "shap_overlap_sd": grouped["shap_overlap"].std()}).reset_index(), "attack")

    print("Step 5: the robustness ranking", flush=True)
    for table, name in zip(robustness_ranking(summary, attack),
                           ["ranking", "ranking_opinions", "ranking_sensitivity",
                            "ranking_summary"]):
        save(table, name)

    after = fingerprint()                              # data/raw at the end
    save(pd.DataFrame([{"file": f, "unchanged": before[f] == after.get(f)} for f in before]),
         "raw_check")
    assert before == after, "a file in data/raw changed"
    for saved in WORK.glob("*.pkl"):                   # the checkpoints are no longer needed
        saved.unlink()
    WORK.rmdir()
    print("data/raw is unchanged. Done.", flush=True)


if __name__ == "__main__":     # true only when this file is run directly
    # Start through the module's own name. The helper processes that share the
    # work look functions up by name, and they cannot find them under
    # "__main__", the name Python gives a file that is run directly.
    import robustness
    if "--report" in sys.argv:                         # only the context and the chart
        robustness.report()
    else:
        robustness.main()
        robustness.report()
