"""
build_page.py  -  STEP 11: put the results on one web page.

Run from the 02-electricity-forecast folder with:   python src/build_page.py
(every other step must be run first)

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
from report import METHODS, PLAIN_NAMES, load_errors, make_indicator_verdicts

PAGE = s.ROOT / "src" / "page"                  # the three page files
TEXTURE = s.ROOT.parent / "framework" / "page"   # the shared background texture
FONTS = s.ROOT / "assets" / "fonts"             # the page font
BEST = "Random Forest"                          # the ML model drawn in detail
GROWTH = "Naive + latest growth"                # the best simple method
NAIVE = "Seasonal naive"                        # the main baseline
CATALOGUE = "https://open.dosm.gov.my/data-catalogue/"   # DOSM dataset pages

# Short names for the criteria of the ranking.
CRITERIA_NAMES = {
    "accuracy": "Accuracy", "seed_stability": "Stability across random starts",
    "year_stability": "Stability across years",
    "explanation_stability": "Same top features every year",
    "top_feature_usefulness": "Usefulness of the top features",
}

# Every source, in number order: authors, title, details and link.
REFERENCES = [
    ("N. A. Mohd Noor, M. F. Sulaima, M. K. Rahmat, N. Mohamad and H. Mokhlis (2026)",
     "Assessing the Impact of Economic Variables on the Energy Demand in Malaysia: A Regression "
     "Approach", "Engineering, Technology & Applied Science Research, 16(1), 31939-31946",
     "https://doi.org/10.48084/etasr.15272"),
    ("D. H. Husaini and H. H. Lean (2015)",
     "Does electricity drive the development of manufacturing sector in Malaysia?",
     "Frontiers in Energy Research, 3:18", "https://doi.org/10.3389/fenrg.2015.00018"),
    ("V. G. R. Chandran, S. Sharma and K. Madhavan (2010)",
     "Electricity consumption-growth nexus: The case of Malaysia",
     "Energy Policy, 38(1), 606-612. Only the abstract was read",
     "https://econpapers.repec.org/RePEc:eee:enepol:v:38:y:2010:i:1:p:606-612"),
    # The DOSM files: title, what it was used for, and the dataset ID.
    *[("Department of Statistics Malaysia (DOSM)", title, use, CATALOGUE + dataset)
      for title, use, dataset in [
          ("Monthly Electricity Consumption", "The three series being forecast",
           "electricity_consumption"),
          ("Industrial Production Index by section", "Manufacturing output", "ipi_1d"),
          ("Headline Consumer Price Index", "Consumer prices", "cpi_headline"),
          ("Monthly external trade", "Exports and imports", "trade_headline"),
          ("Monthly labour force statistics", "Unemployment rate", "lfs_month"),
          ("Monthly Electricity Supply", "Used in project 1, for the 2023 recording change",
           "electricity_supply"),
          ("Quarterly real GDP", "Not used, because it is quarterly", "gdp_qtr_real"),
          ("Population by state", "Weights for the five cities", "population_state")]],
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
     "Advances in Neural Information Processing Systems, 32", "https://arxiv.org/abs/1806.10758"),
    ("F. X. Diebold and R. S. Mariano (1995)", "Comparing Predictive Accuracy",
     "Journal of Business & Economic Statistics, 13(3), 253-263",
     "https://doi.org/10.1080/07350015.1995.10524599"),
    ("D. Harvey, S. Leybourne and P. Newbold (1997)",
     "Testing the equality of prediction mean squared errors",
     "International Journal of Forecasting, 13(2), 281-291",
     "https://doi.org/10.1016/S0169-2070(96)00719-4"),
    ("P. Zippenfenig (2023)", "Open-Meteo.com Weather API", "Zenodo. Temperature data",
     "https://doi.org/10.5281/ZENODO.7970649"),
    ("H. Hersbach et al. (2023)", "ERA5 hourly data on single levels from 1940 to present",
     "Copernicus Climate Change Service (C3S). Temperature data",
     "https://doi.org/10.24381/cds.adbb2d47"),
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


def plain(name):
    """Drop the abbreviation in brackets: 'Consumer prices (CPI)' is shorter without."""
    return name.replace(" (IPI)", "").replace(" (CPI)", "")


def sector_menu(chart):
    """One chart's own Sector menu. autocomplete=off: a reload starts fresh."""
    options = "".join(f'<option value="{key}">{name}</option>' for key, name in s.TARGETS.items())
    return (f'<label>Sector <select class="sector-menu" id="sector-{chart}" '
            f'autocomplete="off">{options}</select></label>')


def reference_list():
    """The numbered references, each with its link."""
    return "".join(f'<li id="ref-{number}">{html.escape(author)}. <em>{html.escape(title)}</em>{"" if title.endswith("?") else "."} '
                   f'{html.escape(detail)}. <a href="{link}">{link}</a></li>'
                   for number, (author, title, detail, link) in enumerate(REFERENCES, start=1))


def per_sector(make):
    """Build one table for each sector. The Sector menu shows one at a time."""
    return "".join(f'<div data-sector="{target}">{make(target)}</div>' for target in s.TARGETS)


def forecast_data(errors):
    """Every month's actual value and forecasts, averaged over the seeds."""
    errors = errors[errors["variant"].isin(["baseline", "main"])]   # main design
    result = {}                                        # one entry per sector
    for target in s.TARGETS:
        rows = errors[errors["target"] == target]
        wide = rows.pivot_table(index="date", columns="method", values="forecast")
        actual = rows.groupby("date")["actual"].first()      # the true values
        lines = {"Actual": actual, **{m: wide[m] for m in METHODS}}
        result[target] = {"dates": [d.strftime("%Y-%m-%d") for d in wide.index],
                          "lines": {name: values.round(1).tolist()
                                    for name, values in lines.items()}}
    return result


def error_data(summary):
    """The average miss of each method, for each year and overall."""
    return {target: [{"method": r.method, "average": r.mape_pct,
                      **{str(y): getattr(r, f"mape_{y}") for y in s.TEST_YEARS}}
                     for r in summary[summary["target"] == target].itertuples()]
            for target in s.TARGETS}


def economy_data():
    """The miss without economic data, with it, and with random numbers."""
    rows = pd.read_csv(s.TABLES / "real_vs_random.csv").set_index(["target", "model"])
    return {target: {model: rows.loc[(target, model)].to_dict() for model in MODELS}
            for target in s.TARGETS}


def shap_data():
    """How the Random Forest shared its attention between the inputs, in %."""
    rows = pd.read_csv(s.TABLES / "shap_shares.csv")
    return {target: rows[rows["target"] == target].drop(columns="target").to_dict("records")
            for target in s.TARGETS}


def ranking_data():
    """Ranks, scores, opinions and how far each rank moves, for both tables."""
    ranks = pd.read_csv(s.TABLES / "ranking.csv")            # the main setting
    every = pd.read_csv(s.TABLES / "ranking_sensitivity.csv")    # every setting
    opinions = pd.read_csv(s.TABLES / "ranking_opinions.csv")
    opinions = opinions[opinions["bands"] == "main"]
    result = {}                                              # one entry per table
    for group in s.RANKING_TABLES:
        result[group] = {}
        for target in s.TARGETS:
            def pick(source, method):
                """The rows of one method, in this table and sector."""
                return source[(source["table"] == group) & (source["target"] == target)
                              & (source["method"] == method)]
            rows = []                                        # one row per method
            here = ranks[(ranks["table"] == group) & (ranks["target"] == target)]
            for r in here.itertuples():
                mine, words = pick(every, r.method), pick(opinions, r.method)
                by_weight = mine[mine["bands"] == "main"]["rank"]       # weights change
                by_band = mine[mine["weights"] == "equal"]["rank"]      # bands change
                rows.append({"method": r.method, "rank": r.rank, "score": r.score,
                             "opinions": [f"{CRITERIA_NAMES[w.criterion]}: {w.opinion.lower()}"
                                          for w in words.itertuples()],
                             "weights": [int(by_weight.min()), int(by_weight.max())],
                             "bands": [int(by_band.min()), int(by_band.max())],
                             "both": [int(mine["rank"].min()), int(mine["rank"].max())]})
            result[group][target] = rows
    return result


def horizon_data():
    """The average miss 1, 3 and 12 months ahead."""
    rows = pd.read_csv(s.TABLES / "horizons.csv")
    wide = rows.pivot_table(index=["target", "method"], columns="horizon", values="mape_pct")
    return {target: [{"method": m, **{str(h): wide.loc[(target, m), h] for h in s.HORIZONS}}
                     for m in METHODS] for target in s.TARGETS}


def removal_data():
    """The miss with all features, without the top ones and without random ones."""
    rows = pd.read_csv(s.TABLES / "removal.csv").set_index(["target", "model"])
    full = pd.read_csv(s.TABLES / "removal_runs.csv").groupby(["target", "model"])["mape_full"].mean()
    return {target: {m: {"all": full[(target, m)],
                         "top": full[(target, m)] + rows.loc[(target, m), "harm_top"],
                         "random": full[(target, m)] + rows.loc[(target, m), "harm_random"]}
                     for m in MODELS} for target in s.TARGETS}


def headlines(summary):
    """The three big numbers at the top of the page."""
    total = summary[summary["target"] == "total"].set_index("method")["mape_pct"]
    ranks = pd.read_csv(s.TABLES / "ranking_summary.csv")
    formula = ranks[(ranks["table"] == "all_methods") & (ranks["method"] == GROWTH)]
    assert (formula["times_first"] == formula["settings"]).all()     # first everywhere
    items = [("Best simple method: average miss, total use", f"{total[GROWTH]:.1f}%",
              "same month last year, adjusted for the latest yearly growth"),
             ("Best ML model: average miss, total use", f"{total[BEST]:.1f}%",
              f"{BEST}, against {total[NAIVE]:.1f}% for repeating last year"),
             ("Simple formula ranked first", f"{formula['settings'].iloc[0]} of "
              f"{formula['settings'].iloc[0]}", "ranking settings, in every sector")]
    return "".join(f"<div class='stat'><p>{a}</p><strong>{b}</strong><span>{c}</span></div>"
                   for a, b, c in items)


def findings(summary, monthly):
    """Eight questions and answers. The numbers are read from the tables."""
    mape = summary.set_index(["target", "method"])["mape_pct"]       # quick look-up
    value = economics_lookup()                               # effect of economic data
    variants = pd.read_csv(s.TABLES / "variants.csv")        # every design
    tests = pd.read_csv(s.TABLES / "diebold_mariano.csv")    # is it luck?
    ranks = pd.read_csv(s.TABLES / "ranking_summary.csv")    # over all settings
    ahead = pd.read_csv(s.TABLES / "horizons.csv").set_index(["target", "horizon", "method"])
    drivers = pd.read_csv(s.TABLES / "driver_verdicts.csv")  # one driver at a time
    removal = pd.read_csv(s.TABLES / "removal.csv").set_index(["target", "model"])
    yearly = monthly["total"].groupby(monthly.index.year).sum().pct_change() * 100
    # How many months of 2024 were higher than every earlier month?
    records = (monthly.loc["2024", "total"] > monthly.loc[:"2023", "total"].max()).sum()

    # Stop if a future run changes a conclusion that is written in words below.
    ml_tests = tests[tests["method"].isin(MODELS)]
    now = ml_tests[(ml_tests["horizon"] == 1) & (ml_tests["against"] == GROWTH)]
    assert (now[now["target"] != "domestic"]["verdict"] == "significantly worse").all()
    assert not (ml_tests["verdict"] == "significantly better").any()
    assert (variants["saving_vs_growth_pct"] < 0).all()
    assert (removal["harm_top"].drop("domestic") < 0).all()
    assert (removal["harm_top"].loc["domestic"] > 0).all()
    forest_first = ranks[(ranks["table"] == "ml_models") & (ranks["method"] == BEST)]
    temperature = drivers[drivers["added"] == "temperature"]
    others = drivers[drivers["added"] != "temperature"]
    assert not others["genuine_help"].any()
    boost = value.loc[("commercial", "AdaBoost")]

    items = [
        ("Does ML beat a simple formula?",
         f"No. For total use, {BEST} missed by {mape['total', BEST]:.1f}% on average. The same "
         f"month last year, adjusted for the latest yearly growth, missed by "
         f"{mape['total', GROWTH]:.1f}%. For total and commercial use, that gap is very unlikely "
         "to be luck."),
        ("Does judging on more criteria change that?",
         "No. Ranking on accuracy and stability together gives the same winner in every sector. "
         f"Among the ML models, {BEST} came first in {forest_first['times_first'].sum()} of "
         f"{forest_first['settings'].sum()} settings."),
        ("What about forecasting further ahead?",
         "A simple method is still best, but not the same one. For total use 12 months ahead, the "
         f"formula misses by {ahead.loc[('total', 12, GROWTH), 'mape_pct']:.1f}% and repeating "
         f"last year misses by {ahead.loc[('total', 12, NAIVE), 'mape_pct']:.1f}%."),
        ("Which economic indicators helped?",
         "None that we can trust. Five indicators together cut one model's miss by "
         f"{boost.saving_from_economics_pct:.0f}%, but five series of random numbers did at least "
         f"as well {boost.fake_groups_as_good_pct:.0f}% of the time."),
        ("Does temperature help?",
         f"There is weak evidence. It passed {temperature['genuine_help'].sum()} of "
         f"{len(temperature)} tests. That fits what we expect, because homes use more cooling in "
         "hot months, but it is not strong proof. Working days and Ramadan passed none."),
        ("Do the models rely on useful things?",
         "Not for total and commercial use. Taking away the features they relied on most made "
         "their forecasts better, which suggests they learned patterns that did not last. "
         "Domestic use is the exception."),
        ("How stable were the results?",
         "Unstable from year to year. Linear Regression missed total use by "
         f"{summary.set_index(['target', 'method']).loc[('total', 'Linear Regression'), 'mape_2024']:.1f}% "
         "in 2024 but "
         f"{summary.set_index(['target', 'method']).loc[('total', 'Linear Regression'), 'mape_2023']:.1f}% "
         "in 2023."),
        ("Why did ML struggle?",
         f"Probably growth and little data. Total use grew {yearly[2022]:.1f}%, "
         f"{yearly[2023]:.1f}% and {yearly[2024]:.1f}% in the three test years. Tree models such "
         f"as {BEST} cannot forecast above what they have seen, and {records} months of 2024 set "
         "new records."),
    ]
    return "".join(f"<li><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></li>" for q, a in items)


def economics_lookup():
    """The effect of all five indicators together, in the 'change' design."""
    rows = pd.read_csv(s.TABLES / "economics_value.csv")
    return rows[rows["design"] == "change"].set_index(["target", "model"])


def result_tables(summary):
    """The main results table for each sector."""
    def verdict(value):
        """Turn True, False or blank into words."""
        return "The baseline" if pd.isna(value) else ("Yes" if value else "No")

    def make(target):
        """The rows for one sector."""
        rows = [[PLAIN_NAMES[r.method], f"{r.mae_mkwh:,.0f}", f"{r.mape_pct:.1f}%",
                 *[f"{getattr(r, f'mape_{y}'):.1f}%" for y in s.TEST_YEARS],
                 f"{r.mape_sd_seeds:.2f}" if r.method in MODELS else "none",
                 verdict(r.meaningfully_beats_naive)]
                for r in summary[summary["target"] == target].itertuples()]
        return table(["Method", "MAE (MKWh)", "MAPE", *map(str, s.TEST_YEARS),
                      "Seed spread", "Clearly beats same month last year?"], rows, words=(7,))
    return per_sector(make)


def ranking_tables():
    """Every value and opinion behind the ranking of the six methods."""
    rows = pd.read_csv(s.TABLES / "ranking_opinions.csv")
    rows = rows[rows["bands"] == "main"]                     # the main bands
    def make(target):
        """Both tables of one sector, one opinion per line."""
        part = rows[rows["target"] == target]
        words = {"all_methods": "Six methods", "ml_models": "ML models only"}
        return table(["Method", "Table", "Criterion", "Value", "Distance from ideal", "Opinion"],
                     [[PLAIN_NAMES[r.method], words[r.table], CRITERIA_NAMES[r.criterion],
                       f"{r.value:.2f}", "none above 0" if r.distance_pct == float("inf")
                       else f"{r.distance_pct:.1f}%", r.opinion] for r in part.itertuples()],
                     words=(1, 2, 5))
    return per_sector(make)


def steady_tables(data):
    """The range of ranks of each method, for both tables."""
    words = {"all_methods": "Six methods", "ml_models": "ML models only"}
    def make(target):
        """One row per method and table."""
        def span(pair):
            """Write a range, or one number if the rank never changes."""
            return str(pair[0]) if pair[0] == pair[1] else f"{pair[0]} to {pair[1]}"
        return table(["Method", "Table", "Main rank", "Other weights", "Other bands", "Both"],
                     [[PLAIN_NAMES[r["method"]], words[group], r["rank"], span(r["weights"]),
                       span(r["bands"]), span(r["both"])]
                      for group in data for r in data[group][target]], words=(1,))
    return per_sector(make)


def horizon_tables(data):
    """The numbers behind the horizon chart, with the luck test."""
    tests = pd.read_csv(s.TABLES / "diebold_mariano.csv")
    tests = tests[tests["against"] == GROWTH].set_index(["target", "horizon", "method"])["p_holm"]
    def chance(target, horizon, method):
        """The strict p-value against the simple formula."""
        if method == GROWTH:
            return "-"
        p = tests[target, horizon, method]
        return "below 0.001" if p < 0.001 else f"{p:.3f}"
    return per_sector(lambda target: table(
        ["Method", *[f"{h} month{'s' * (h > 1)} ahead" for h in s.HORIZONS],
         *[f"p-value, {h} month{'s' * (h > 1)}" for h in s.HORIZONS]],
        [[PLAIN_NAMES[r["method"]], *[f"{r[str(h)]:.1f}%" for h in s.HORIZONS],
          *[chance(target, h, r["method"]) for h in s.HORIZONS]] for r in data[target]]))


def removal_tables(data):
    """The numbers behind the removal chart."""
    return per_sector(lambda target: table(
        ["Model", "All 8 features", "Without its top features", "Without random features"],
        [[m, *[f"{r[k]:.2f}%" for k in ("all", "top", "random")]] for m, r in data[target].items()]))


def forecast_tables(data):
    """Every monthly number behind the first chart."""
    def make(target):
        """One row per month."""
        lines = data[target]["lines"]
        rows = [[pd.Timestamp(day).strftime("%b %Y"), *[f"{lines[n][i]:,.0f}" for n in lines]]
                for i, day in enumerate(data[target]["dates"])]
        return table(["Month", *[PLAIN_NAMES.get(n, n) for n in lines]], rows)
    return per_sector(make)


def indicator_tables(real):
    """Every real indicator test behind the third chart."""
    words = {"level": "amount", "change": "yearly change"}   # plain names
    def make(target):
        """One row per test."""
        rows = [[plain(s.INDICATORS[r.added]), r.model, words[r.design],
                 *[f"{getattr(r, f'change_{y}'):+.1f}%" for y in s.TEST_YEARS],
                 f"{r.change_mean:+.1f}%", f"{r.placebos_as_good_pct:.0f}%"]
                for r in real[real["target"] == target].itertuples()]
        return table(["Indicator", "Model", "Forecasting the", *map(str, s.TEST_YEARS),
                      "Average change in error (%)", "Random series that did as well"],
                     rows, words=(1, 2))
    return per_sector(make)


def economy_tables(data):
    """The numbers behind the third chart, for all three models."""
    return per_sector(lambda target: table(
        ["Model", "No economic data (MKWh)", "Real economic data (MKWh)", "Random numbers (MKWh)"],
        [[model, *[f"{row[k]:,.0f}" for k in ("without", "real", "random")]]
         for model, row in data[target].items()]))


def indicator_summary(real):
    """One row per indicator: how many of its tests went well."""
    rows = []                                                # collects the rows
    for name, words in s.INDICATORS.items():
        tests = real[real["added"] == name]                  # all its tests
        rows.append([plain(words), len(tests), (tests["years_helped"] == 3).sum(),
                     tests["genuine_help"].sum()])
    return table(["Indicator", "Tests", "Reduced the miss in all three years",
                  "Also beat 95% of random series"], rows)


def shap_tables(data):
    """The numbers behind the fourth chart."""
    return per_sector(lambda target: table(
        ["Input", "2022-2024", *map(str, s.TEST_YEARS)],
        [[r["input"], *[f"{r[k]:.0f}%" for k in ("average", *map(str, s.TEST_YEARS))]]
         for r in sorted(data[target], key=lambda r: -r["average"])]))


def font_css():
    """Store the font inside the page, so it works without internet."""
    # Public Sans is one variable font file that holds every weight, from thin to black
    data = base64.b64encode((FONTS / "public-sans.woff2").read_bytes()).decode()
    return ("@font-face { font-family: 'Public Sans'; font-display: swap; "
            "font-weight: 100 900; "
            f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}")


def main():
    """Run step 11 from start to finish."""
    monthly = pd.read_csv(s.CLEAN / "monthly.csv", index_col="date", parse_dates=True)
    summary = pd.read_csv(s.TABLES / "summary.csv")          # the main results
    real, _ = make_indicator_verdicts()                      # indicator tests
    forecasts, economy, shap = forecast_data(load_errors()), economy_data(), shap_data()
    data = {"forecast": forecasts, "errors": error_data(summary), "shap": shap,
            "economy": economy, "names": PLAIN_NAMES, "ranking": ranking_data(),
            "horizons": horizon_data(), "removal": removal_data()}

    parts = {                                                # placeholder -> content
        "FONTS": font_css(),
        "STYLE": (PAGE / "style.css").read_text(encoding="utf-8"),
        # The topographic background texture, shared by all three projects
        "TEXTURE_CSS": (TEXTURE / "texture.css").read_text(encoding="utf-8"),
        "TEXTURE_JS": (TEXTURE / "texture.js").read_text(encoding="utf-8").replace("</", "<\\/"),
        "SCRIPT": (PAGE / "script.js").read_text(encoding="utf-8"),
        "HEADLINES": headlines(summary),
        "FINDINGS": findings(summary, monthly),
        # One Sector menu for each chart, and one for the results table.
        **{f"MENU_{c.upper()}": sector_menu(c)
           for c in ("forecast", "errors", "economy", "shap", "results", "ranking", "steady",
                     "horizons", "removal")},
        "TESTS": str(len(real)),                             # how many tests were run
        "REFERENCES": reference_list(),
        "FORECAST_TABLES": forecast_tables(forecasts),
        "ECONOMY_TABLES": economy_tables(economy),
        "INDICATOR_SUMMARY": indicator_summary(real),
        "INDICATOR_TABLES": indicator_tables(real),
        "SHAP_TABLES": shap_tables(shap),
        "RESULT_TABLES": result_tables(summary),
        "RANKING_TABLES": ranking_tables(),
        "STEADY_TABLES": steady_tables(data["ranking"]),
        "HORIZON_TABLES": horizon_tables(data["horizons"]),
        "REMOVAL_TABLES": removal_tables(data["removal"]),
        # "<\\/" stops the browser from thinking the script has ended early.
        "DATA": json.dumps(data, allow_nan=False).replace("</", "<\\/"),
        "PLOTLY": get_plotlyjs(),                            # last: it is huge
    }
    page = (PAGE / "template.html").read_text(encoding="utf-8")
    for name, content in parts.items():                      # fill every gap
        assert page.count(f"@@{name}@@") == 1, f"placeholder {name} is missing"
        page = page.replace(f"@@{name}@@", content)
    path = s.ROOT / "output" / "forecast.html"               # where it is saved
    path.write_text(page, encoding="utf-8", newline="\n")
    print(f"Saved {path} ({path.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":     # true only when this file is run directly
    main()
