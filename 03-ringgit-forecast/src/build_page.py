"""
build_page.py  -  STEP 10: put the results on one web page.

Run from the 03-ringgit-forecast folder with:   python src/build_page.py
(report.py must be run first)

It makes   output/forecast.html   a page that works without internet

The page is built from three files in src/page:
    template.html   the words and the layout (HTML: the structure of a web page)
    style.css       the look (CSS, Cascading Style Sheets)
    script.js       the charts and menus (JS, JavaScript)
Words such as @@DATA@@ in the template are placeholders. This file swaps them
for real content, so every result comes from the saved tables.
"""

import base64                       # turns a font file into text
import html                         # makes characters such as & safe on a page
import json                         # writes data in a form JavaScript can read

import pandas as pd                 # the main library for working with tables
from plotly.offline import get_plotlyjs   # the charting library, as text

import settings as s                # our own choices, from settings.py
from models import MODELS           # the names of the three ML models

PAGE = s.ROOT / "src" / "page"                  # the three page files
TEXTURE = s.ROOT.parent / "framework" / "page"   # the shared background texture
FONTS = s.ROOT / "assets" / "fonts"             # the page font
BEST = "Random Forest"                          # the best ML model
RULE = "Momentum"                               # the best simple method
YEARS = [str(year) for year in s.TEST_YEARS]    # "2019" to "2024"

# The two designs, with the name shown to readers.
DESIGNS = {s.RANKING_DESIGN: "With BNM's indicators", s.RANKING_CHECK_DESIGN: "Without them"}
# The two ranking tables, with the name shown to readers.
GROUPS = {"all_methods": "Five methods", "ml_models": "ML models only"}
# Short names for the criteria of the ranking.
CRITERIA_NAMES = {
    "edge_over_chance": "Edge over a coin flip",
    "seed_stability": "Stability across random starts",
    "year_stability": "Stability across years",
    "explanation_stability": "Same top features every year",
    "top_feature_usefulness": "Usefulness of the top features",
}

# Every source, in number order: author, title, details and link.
REFERENCES = [
    # The BNM datasets: title, what it was used for, and the page name.
    *[("Bank Negara Malaysia", title, use, f"{s.CATALOGUE}/{page}") for title, use, page in [
        ("Daily USDMYR Reference Rate (1530)", "The rate being predicted",
         "usd_reference_rate_daily"),
        ("Daily Interbank Money Market Rates", "Conventional and Islamic overnight rates",
         "interbank_rates_daily"),
        ("Daily Foreign Exchange Market Turnover", "FX turnover", "fx_turnover_daily"),
        ("Daily Interbank Swap Volume", "Swap volume", "interbank_swap_daily"),
        ("Daily Kijang Emas Prices", "Gold price", "kijang_emas_daily"),
        ("Overnight Policy Rate (OPR) Decisions", "Policy rate decisions", "opr_decisions"),
        ("Daily USDMYR Interbank Intraday Rate", "Only used to check the reference rate",
         "usd_interbank_intraday_daily")]],
    ("Bank Negara Malaysia (2022)", "Press Release on Ringgit", "23 September 2022",
     "https://www.bnm.gov.my/-/bnm-ringgit-en"),
    ("E. F. Fama (1970)", "Efficient Capital Markets: A Review of Theory and Empirical Work",
     "The Journal of Finance, 25(2), 383", "https://doi.org/10.2307/2325486"),
    ("R. A. Meese and K. Rogoff (1983)", "Empirical exchange rate models of the seventies",
     "Journal of International Economics, 14(1-2), 3-24",
     "https://doi.org/10.1016/0022-1996(83)90017-X"),
    ("B. Rossi (2013)", "Exchange Rate Predictability",
     "Journal of Economic Literature, 51(4), 1063-1119. Only the abstract was read",
     "https://doi.org/10.1257/jel.51.4.1063"),
    ("I. Guyon, J. Weston, S. Barnhill and V. Vapnik (2002)",
     "Gene Selection for Cancer Classification using Support Vector Machines",
     "Machine Learning, 46, 389-422. The source of recursive feature elimination",
     "https://doi.org/10.1023/A:1012487302797"),
    ("S. M. Lundberg and S.-I. Lee (2017)",
     "A Unified Approach to Interpreting Model Predictions", "The source of SHAP",
     "https://arxiv.org/abs/1705.07874"),
    ("G. G. Shayea, M. H. M. Zabil et al. (2024)",
     "Fuzzy Evaluation and Benchmarking Framework for Robust Machine Learning Model in Real-Time "
     "Autism Triage Applications", "International Journal of Computational Intelligence Systems, "
     "17:151. The ranking method", "https://doi.org/10.1007/s44196-024-00543-3"),
    ("G. G. Shayea, M. H. M. Zabil et al. (2025)",
     "Validation Framework for Robust and Explainable Machine Learning Models in Autism Spectrum "
     "Disorder Triage", "Mesopotamian Journal of Big Data, 2025, 448-475. The weight check",
     "https://doi.org/10.58496/MJBD/2025/027"),
    ("S. Hooker, D. Erhan, P.-J. Kindermans and B. Kim (2019)",
     "A Benchmark for Interpretability Methods in Deep Neural Networks",
     "Advances in Neural Information Processing Systems, 32. The source of the removal test",
     "https://arxiv.org/abs/1806.10758"),
    ("I. J. Goodfellow, J. Shlens and C. Szegedy (2015)",
     "Explaining and Harnessing Adversarial Examples",
     "The source of FGSM, whose budget the robustness stress test borrows",
     "https://arxiv.org/abs/1412.6572"),
]


def table(headings, rows, words=()):
    """Build an HTML table. words = the column numbers that hold text."""
    def cell(number, value):
        """One ordinary cell, lined up left for text and right for numbers."""
        kind = ' class="words"' if number in words else ""
        return f"<td{kind}>{html.escape(str(value))}</td>"
    head = "".join(f'<th scope="col"{" class=words" if i in words else ""}>{html.escape(h)}</th>'
                   for i, h in enumerate(headings))
    body = "".join(f'<tr><th scope="row">{html.escape(str(row[0]))}</th>'
                   + "".join(cell(i, v) for i, v in enumerate(row[1:], start=1)) + "</tr>"
                   for row in rows)
    # tabindex="0" lets keyboard users scroll the table with the arrow keys.
    return (f'<div class="scroll" tabindex="0" role="region" aria-label="Table of numbers">'
            f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>")


def reference_list():
    """The numbered references, each with its link."""
    return "".join(f'<li id="ref-{number}">{html.escape(author)}. <em>{html.escape(title)}</em>. '
                   f'{html.escape(detail)}. <a href="{link}">{link}</a></li>'
                   for number, (author, title, detail, link) in enumerate(REFERENCES, start=1))


def ranking_data():
    """Ranks, scores, opinions and how far each rank moves, for both designs."""
    result = {}                                                # one entry per design
    for design in DESIGNS:
        ending = s.ending(design)                              # for the file names
        ranks = pd.read_csv(s.TABLES / f"ranking{ending}.csv").fillna("")
        every = pd.read_csv(s.TABLES / f"ranking_sensitivity{ending}.csv")
        opinions = pd.read_csv(s.TABLES / f"ranking_opinions{ending}.csv")
        opinions = opinions[opinions["bands"] == "main"]       # the main bands
        result[design] = {}
        for group in GROUPS:
            rows = []                                          # one row per method
            for r in ranks[ranks["table"] == group].itertuples():
                mine = every[(every["table"] == group) & (every["method"] == r.method)]
                words = opinions[(opinions["table"] == group) & (opinions["method"] == r.method)]
                by_weight = mine[mine["bands"] == "main"]["rank"]       # weights change
                by_band = mine[mine["weights"] == "equal"]["rank"]      # bands change
                rows.append({"method": r.method, "rank": r.rank, "score": r.score, "flag": r.flag,
                             "opinions": [f"{CRITERIA_NAMES[w.criterion]}: {w.opinion.lower()}"
                                          for w in words.itertuples()],
                             "weights": [int(by_weight.min()), int(by_weight.max())],
                             "bands": [int(by_band.min()), int(by_band.max())],
                             "both": [int(mine["rank"].min()), int(mine["rank"].max())]})
            result[design][group] = rows
    return result


def removal_data():
    """The score with all features, without the top ones and without random ones."""
    result = {}                                                # one entry per design
    for design in DESIGNS:
        rows = pd.read_csv(s.TABLES / f"removal{s.ending(design)}.csv").set_index("model")
        full = (pd.read_csv(s.TABLES / f"removal_runs{s.ending(design)}.csv")
                .groupby("model")["score_full"].mean())
        # "Harm" is how far the score falls, so take it away from the full score.
        result[design] = {m: {"all": full[m], "top": full[m] - rows.loc[m, "harm_top"],
                              "random": full[m] - rows.loc[m, "harm_random"]} for m in MODELS}
    return result


def opinion_table():
    """Every value and opinion behind the ranking, for both designs."""
    rows = []                                                  # collects the rows
    for design, words in DESIGNS.items():
        part = pd.read_csv(s.TABLES / f"ranking_opinions{s.ending(design)}.csv")
        for r in part[part["bands"] == "main"].itertuples():
            far = "none above 0" if r.distance_pct == float("inf") else f"{r.distance_pct:.1f}%"
            rows.append([r.method, words, GROUPS[r.table], CRITERIA_NAMES[r.criterion],
                         f"{r.value:+.2f}", far, r.opinion])
    return table(["Method", "Design", "Table", "Criterion", "Value", "Distance from ideal",
                  "Opinion"], rows, words=(1, 2, 3, 6))


def steady_table(data):
    """The range of ranks of each method, with its warning."""
    def span(pair):
        """Write a range, or one number if the rank never changes."""
        return str(pair[0]) if pair[0] == pair[1] else f"{pair[0]} to {pair[1]}"
    return table(["Method", "Warning", "Design", "Table", "Main rank", "Other weights",
                  "Other bands", "Both"],
                 [[r["method"], r["flag"] or "-", DESIGNS[design], GROUPS[group], r["rank"],
                   span(r["weights"]), span(r["bands"]), span(r["both"])]
                  for design in data for group in data[design] for r in data[design][group]],
                 words=(1, 2, 3))


def removal_table(data):
    """The numbers behind the removal chart."""
    return table(["Model", "Design", "All 6 features", "Without its top features",
                  "Without random features"],
                 [[m, DESIGNS[design], *[f"{r[k]:.1f}%" for k in ("all", "top", "random")]]
                  for design in data for m, r in data[design].items()], words=(1,))


def robust_data():
    """The numbers behind the robustness chart (checks off, and the stress test)."""
    summary = pd.read_csv(s.TABLES / "robustness_summary.csv")
    attack = pd.read_csv(s.TABLES / "robustness_attack.csv")
    off = summary[summary["checks"] == "off"]
    labels = {"shift": "Days moved by 5%", "weekend": "Fake weekend rows added",
              "noise": "Noise (% of the rate)", "attack": "Budget (share of a standard deviation)"}
    data = {}                                                  # one entry per kind of error
    for kind, label in labels.items():
        if kind == "attack":
            part = attack.rename(columns={"model": "method", "budget": "size"})
        else:
            part = off[(off["kind"] == kind) & off["method"].isin(MODELS)]
        sizes = sorted(part["size"].unique())
        text = [f"{v:.1%}" if kind in ("noise", "attack") else f"{v:g}" for v in sizes]
        short = {"shift": "Days moved", "weekend": "Rows added", "noise": "Noise",
                 "attack": "Budget"}[kind]                   # for narrow screens
        data[kind] = {"label": label, "short": short, "sizes": text, "models": {
            m: {"delta": part[part["method"] == m].set_index("size").loc[sizes, "delta_mean"].round(3).tolist(),
                "overlap": part[part["method"] == m].set_index("size").loc[sizes, "shap_overlap_mean"]
                .round(3).tolist()} for m in MODELS}}
    return data


def robust_ranking():
    """The robustness ranking table."""
    rank = pd.read_csv(s.TABLES / "robustness_ranking.csv").sort_values("rank")
    first = pd.read_csv(s.TABLES / "robustness_ranking_summary.csv").set_index("method")
    return table(["Rank", "Model", "Score", "First in", "Warning"],
                 [[r.rank, r.method, f"{r.score:.3f}",
                   f"{first.loc[r.method, 'times_first']} of {first.loc[r.method, 'settings']} settings",
                   r.flag if isinstance(r.flag, str) else "-"] for r in rank.itertuples()], words=(1, 4))


def robust_table(data):
    """Every number in the robustness chart."""
    rows = []                                                  # one row per error and model
    for kind in data.values():
        for model in MODELS:
            for size, d, o in zip(kind["sizes"], kind["models"][model]["delta"],
                                  kind["models"][model]["overlap"]):
                rows.append([kind["label"], size, model, f"{d:+.2f}", f"{o:.2f}"])
    return table(["Error", "Size", "Model", "Change in balanced accuracy (points)",
                  "Top 3 SHAP features the same (of 3)"], rows, words=(1, 2))


def page_data(summary, versus, shares):
    """All the numbers that the seven charts need."""
    fakes = pd.read_csv(s.TABLES / "placebo_groups.csv")       # 100 random sets
    placebo = {}                                               # one entry per model
    for row in versus.itertuples():
        tries = fakes[fakes["model"] == row.model].groupby("number")["balanced_accuracy"].mean()
        placebo[row.model] = {"real": row.real, "as_good": row.fakes_as_good_pct,
                              "tries": (100 * tries).round(3).tolist()}
    return {"years": YEARS,
            "scores": [{"method": r.method, "average": r.balanced_accuracy,
                        **{y: getattr(r, f"ba_{y}") for y in YEARS}}
                       for r in summary.itertuples()],
            "placebo": placebo, "ranking": ranking_data(), "removal": removal_data(),
            "robust": robust_data(),
            "shap": {model: shares[shares["model"] == model].drop(columns="model")
                     .to_dict("records") for model in MODELS}}


def headlines(scores):
    """The three big numbers at the top of the page."""
    beaten = int(scores.loc[MODELS, "meaningfully_beats"].astype(bool).sum())
    items = [("Best ML model: balanced accuracy", f"{scores.loc[BEST, 'balanced_accuracy']:.1f}%",
              f"{BEST}, the best of three models"),
             ("Best simple rule: balanced accuracy", f"{scores.loc[RULE, 'balanced_accuracy']:.1f}%",
              "momentum: the last five-day direction continues"),
             ("Models that clearly beat the simple rule", f"{beaten} of {len(MODELS)}",
              "by a test fixed before any result was seen")]
    return "".join(f"<div class='stat'><p>{a}</p><strong>{b}</strong><span>{c}</span></div>"
                   for a, b, c in items)


def findings(scores, versus, verdicts, stability, checks, calls):
    """Eight questions and answers. The numbers are read from the tables."""
    best, rule = scores.loc[BEST], scores.loc[RULE]
    as_good = versus.set_index("model")["fakes_as_good_pct"]
    by_year = {y: best[f"ba_{y}"] for y in YEARS}             # the best model's years
    top_year, low_year = max(by_year, key=by_year.get), min(by_year, key=by_year.get)
    passed = verdicts[verdicts["real_signal"]]                # indicators that passed

    # The ranking: how often was each method first, with and without the indicators?
    def firsts(design):
        """Times first and number of settings, for each table and method."""
        table = pd.read_csv(s.TABLES / f"ranking_summary{s.ending(design)}.csv")
        return table.set_index(["table", "method"])
    with_bnm, without = firsts(s.RANKING_DESIGN), firsts(s.RANKING_CHECK_DESIGN)
    top_rule = with_bnm.loc[("all_methods", RULE)]
    forest = with_bnm.loc[("ml_models", BEST)]
    other = without.loc[("ml_models", "Logistic Regression")]

    # Stop if a future run changes a conclusion that is written in words below.
    assert top_rule["times_first"] > 0.9 * top_rule["settings"]
    assert forest["times_first"] < forest["settings"] and other["times_first"] == other["settings"]
    assert without.loc[("ml_models", BEST), "flag"] == s.NO_SKILL_FLAG
    assert not scores.loc[MODELS, "meaningfully_beats"].astype(bool).any()
    others = scores.loc[[m for m in MODELS if m != BEST], "balanced_accuracy"]
    assert others.max() < 50 < best["balanced_accuracy"] < rule["balanced_accuracy"]
    assert (top_year, low_year) == ("2020", "2022")
    assert passed[["indicator", "model"]].values.tolist() == [["islamic", "AdaBoost"]]
    assert checks["momentum_gain_low"] < 0 < checks["momentum_gain_high"]
    assert calls.loc[BEST, "2021"] < 1 and calls.loc["Logistic Regression", "2021"] < 1
    assert (as_good > s.PLACEBO_LIMIT).all()
    # In how many years did the indicator that passed score exactly 50%?
    flat = sum(abs(passed.iloc[0][f"score_{y}"] - 50) < 0.05 for y in YEARS)

    items = [
        ("Did ML beat the best simple rule?",
         f"No. The best model, {BEST}, averaged {best['balanced_accuracy']:.1f}%. Momentum, "
         f"which needs no learning at all, averaged {rule['balanced_accuracy']:.1f}%. The other two "
         "models scored below 50%."),
        ("Does momentum work, then?",
         f"Not proven. The 95% range for its gain over a coin flip runs from "
         f"{checks['momentum_gain_low']:.1f} to +{checks['momentum_gain_high']:.1f} percentage "
         "points, so it could be luck too. This check was added after the first results."),
        ("Does judging on more criteria change that?",
         f"No. Ranking on skill and stability together, {RULE.lower()} came first in "
         f"{top_rule['times_first']} of {top_rule['settings']} settings. But steadier is not better, because "
         "two models that cannot beat a coin flip still ranked above Random Forest."),
        ("Is there a best ML model?",
         f"There is no clear winner. With BNM's indicators, {BEST} came first in {forest['times_first']} of "
         f"{forest['settings']} settings. Without them, Logistic Regression came first in all "
         f"{other['settings']}, and {BEST} fell below a coin flip."),
        ("Do BNM's indicators carry a real signal?",
         f"None that we can trust. Out of 100 sets of random numbers, {as_good[BEST]:.0f} did as "
         f"well as the real indicators for {BEST}, {as_good['Logistic Regression']:.0f} for "
         f"Logistic Regression and {as_good['AdaBoost']:.0f} for AdaBoost."),
        ("Did any single indicator pass?",
         f"One of {len(verdicts)} tests passed, the Islamic interbank rate (what banks charge "
         "each other overnight in the Islamic market) with AdaBoost. But that model scored "
         f"exactly 50% in {flat} of 6 years, no better than a coin flip. About "
         f"{checks['lucky_passes_expected']:.1f} passes would be expected from luck alone."),
        ("Was it stable over time?",
         f"No. {BEST} scored {by_year[top_year]:.1f}% in {top_year} and {by_year[low_year]:.1f}% in "
         f"{low_year}. Between two test years, its top 3 inputs had "
         f"{stability.loc[BEST, 'top3_shared_across_years']:.1f} of 3 in common on average."),
        ("When did the models break down?",
         f"In 2021, {BEST} and Logistic Regression almost never answered up. A possible reason is that "
         "interest rates were far below most of what they had learned from. In 2022, "
         f"{BEST} had its worst year. A possible reason is the sharp rise in US interest rates, "
         "which the models could not see. Neither is proven."),
    ]
    return "".join(f"<li><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></li>" for q, a in items)


def result_table(scores):
    """The main results table."""
    def verdict(method, value):
        """Turn True, False or blank into words."""
        if method == RULE:
            return "The one to beat"
        return "Simple method" if pd.isna(value) else ("Yes" if value else "No")
    rows = [[method, f"{r['balanced_accuracy']:.1f}%", *[f"{r[f'ba_{y}']:.1f}%" for y in YEARS],
             f"{r['f1']:.1f}%", f"{r['auc']:.1f}%",
             f"{r['sd_seeds']:.2f}" if r["sd_seeds"] > 0 else "none",
             verdict(method, r["meaningfully_beats"])] for method, r in scores.iterrows()]
    return table(["Method", "Balanced accuracy", *YEARS, "F1", "AUC", "Seed spread",
                  "Clearly beats momentum?"], rows, words=(11,))


def placebo_table(versus):
    """The numbers behind the third chart."""
    return table(["Model", "No indicators", "Real indicators", "Random numbers (middle result)",
                  "Random sets that did as well"],
                 [[r.model, f"{r.without_indicators:.1f}%", f"{r.real:.1f}%", f"{r.fake_median:.1f}%",
                   f"{r.fakes_as_good_pct:.0f} of 100"] for r in versus.itertuples()])


def indicator_summary(verdicts):
    """One row per indicator: how many of its tests went well."""
    rows = []                                                # collects the rows
    for name, words in s.INDICATORS.items():
        tests = verdicts[verdicts["indicator"] == name]      # one per model
        rows.append([words, len(tests), (tests["years_helped"] >= s.YEARS_NEEDED).sum(),
                     tests["real_signal"].sum()])
    return table(["Indicator", "Tests", "Raised the score in 5 or 6 years",
                  "Also beat 95 of 100 random versions"], rows)


def indicator_table(verdicts):
    """Every single indicator test."""
    rows = [[s.INDICATORS[r.indicator], r.model,
             *[f"{getattr(r, f'change_{y}'):+.1f}" for y in YEARS], f"{r.change_mean:+.1f}",
             f"{r.score_mean:.1f}%", f"{r.fakes_as_good_pct:.0f} of 100"]
            for r in verdicts.itertuples()]
    return table(["Indicator", "Model", *YEARS, "Average change (points)", "Score with it",
                  "Random versions that did as well"], rows, words=(1,))


def shap_table(shares):
    """The numbers behind the fourth chart, for the best model."""
    rows = shares[shares["model"] == BEST].sort_values("average", ascending=False)
    return table(["Input", "2019-2024", *YEARS],
                 [[r["input"], *[f"{r[k]:.0f}%" for k in ("average", *YEARS)]]
                  for r in rows.to_dict("records")])


def font_css():
    """Store the font inside the page, so it works without internet."""
    # Public Sans is one variable font file that holds every weight, from thin to black
    data = base64.b64encode((FONTS / "public-sans.woff2").read_bytes()).decode()
    return ("@font-face { font-family: 'Public Sans'; font-display: swap; "
            "font-weight: 100 900; "
            f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}")


def main():
    """Run step 10 from start to finish."""
    def read(name):
        """Read one saved result table."""
        return pd.read_csv(s.TABLES / f"{name}.csv")
    summary, versus, verdicts = read("summary"), read("real_vs_placebo"), read("indicator_verdicts")
    shares, stability = read("shap_shares"), read("shap_stability").set_index("method")
    checks = read("later_checks").set_index("check")["value"]
    calls = read("up_calls").set_index("method")
    scores = summary.set_index("method")                     # quick look-up

    passes = int(verdicts["real_signal"].sum())
    parts = {                                                # placeholder -> content
        "FONTS": font_css(),
        "STYLE": (PAGE / "style.css").read_text(encoding="utf-8"),
        # The topographic background texture, shared by all three projects
        "TEXTURE_CSS": (TEXTURE / "texture.css").read_text(encoding="utf-8"),
        "TEXTURE_JS": (TEXTURE / "texture.js").read_text(encoding="utf-8").replace("</", "<\\/"),
        "SCRIPT": (PAGE / "script.js").read_text(encoding="utf-8"),
        "HEADLINES": headlines(scores),
        "FINDINGS": findings(scores, versus, verdicts, stability, checks, calls),
        "PASSES": f"{passes} of {len(verdicts)} tests passed, and about "
                  f"{checks['lucky_passes_expected']:.1f} would be expected to pass by luck.",
        "PLACEBO_TABLE": placebo_table(versus),
        "INDICATOR_SUMMARY": indicator_summary(verdicts),
        "INDICATOR_TABLE": indicator_table(verdicts),
        "SHAP_TABLE": shap_table(shares),
        "RESULT_TABLE": result_table(scores),
        "REFERENCES": reference_list(),
        "OPINION_TABLE": opinion_table(),
        "STEADY_TABLE": steady_table(ranking_data()),
        "REMOVAL_TABLE": removal_table(removal_data()),
        "ROBUST_RANKING": robust_ranking(),
        "ROBUST_TABLE": robust_table(robust_data()),
        "ROBUST_AXIS": "For the change in accuracy, the vertical axis runs from -4 to +3 points, not from zero.",
        "TESTS": str(len(verdicts)),                         # how many tests were run
        # "<\\/" stops the browser from thinking the script has ended early.
        "DATA": json.dumps(page_data(summary, versus, shares),
                           allow_nan=False).replace("</", "<\\/"),
        "PLOTLY": get_plotlyjs(),                            # last: it is huge
    }
    page = (PAGE / "template.html").read_text(encoding="utf-8")
    for name, content in parts.items():                      # fill every gap
        assert f"@@{name}@@" in page, f"placeholder {name} is missing"
        page = page.replace(f"@@{name}@@", content)
    path = s.ROOT / "output" / "forecast.html"               # where it is saved
    path.write_text(page, encoding="utf-8", newline="\n")
    print(f"Saved {path} ({path.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":     # true only when this file is run directly
    main()
