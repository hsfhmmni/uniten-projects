"""
build_page.py  -  STEP 7: put the results on one web page.

Run from the 02-electricity-forecast folder with:   python src/build_page.py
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
from report import METHODS, average_importance, label, load_errors, make_indicator_verdicts

PAGE = s.ROOT / "src" / "page"                  # the three page files
FONTS = s.ROOT / "assets" / "fonts"             # the page font
BEST = "Random Forest"                          # the ML model drawn in detail
GROWTH = "Naive + latest growth"                # the best simple method
NAIVE = "Seasonal naive"                        # the main baseline
CATALOGUE = "https://open.dosm.gov.my/data-catalogue/"   # DOSM dataset pages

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
          ("Quarterly real GDP", "Not used, because it is quarterly", "gdp_qtr_real")]],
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


def indicator_data(real, fake):
    """The change in error from adding each real, or random, series."""
    def changes(source, target, design, model):
        """The list of changes for one sector, one design and one model."""
        match = ((source["target"] == target) & (source["design"] == design)
                 & (source["model"] == model))
        return source[match].set_index("added")["change_mean"].round(2)
    return {target: {design: {model: {
                "real": changes(real, target, design, model)[list(s.INDICATORS)].tolist(),
                "random": changes(fake, target, design, model).tolist()}
            for model in MODELS} for design in ("level", "change")} for target in s.TARGETS}


def shap_data():
    """The eight most important features of the Random Forest."""
    shap = pd.read_csv(s.TABLES / "shap_importance.csv")     # from step 5
    average = average_importance(shap)                       # over all 15 runs
    result = {}                                              # one entry per sector
    for target in s.TARGETS:
        top = average[(average["target"] == target) & (average["model"] == BEST)]
        rows = shap[(shap["target"] == target) & (shap["model"] == BEST)]
        # One column per year. Not selected in a run counts as zero, so we add
        # up the runs and divide by the number of seeds.
        years = (rows.pivot_table(index="feature", columns="test_year",
                                  values="importance", aggfunc="sum").fillna(0) / len(s.SEEDS))
        result[target] = [{"feature": plain(label(r.feature)), "average": round(r.importance, 1),
                           **{str(y): round(years.loc[r.feature, y], 1) for y in s.TEST_YEARS}}
                          for r in top.nlargest(8, "importance").itertuples()]
    return result


def headlines(summary, real):
    """The three big numbers at the top of the page."""
    total = summary[summary["target"] == "total"].set_index("method")["mape_pct"]
    items = [("Best simple method: average miss, total use", f"{total[GROWTH]:.1f}%",
              "same month last year times the latest yearly growth"),
             ("Best ML model: average miss, total use", f"{total[BEST]:.1f}%",
              f"{BEST}, against {total[NAIVE]:.1f}% for repeating last year"),
             ("Indicators with a proven benefit",
              f"{real[real['genuine_help']]['added'].nunique()} of {len(s.INDICATORS)}",
              f"after {len(real)} tests across sectors and models")]
    return "".join(f"<div class='stat'><p>{a}</p><strong>{b}</strong><span>{c}</span></div>"
                   for a, b, c in items)


def findings(summary, monthly):
    """Six questions and answers. The numbers are read from the tables."""
    mape = summary.set_index(["target", "method"])           # quick look-up
    value = economics_lookup()                               # effect of economic data
    stable = pd.read_csv(s.TABLES / "shap_stability.csv").set_index(["target", "method"])
    shared = stable["top3_shared_across_years"].xs(BEST, level="method")
    variants = pd.read_csv(s.TABLES / "variants.csv")        # all seven designs
    yearly = monthly["total"].groupby(monthly.index.year).sum().pct_change() * 100
    # How many months of 2024 were higher than every earlier month?
    records = (monthly.loc["2024", "total"] > monthly.loc[:"2023", "total"].max()).sum()
    ml = summary[summary["method"].isin(MODELS)]             # only the ML rows

    # Stop if a future run changes a conclusion that is written in words below.
    assert not (ml["meaningfully_beats_naive"] == True).any()        # noqa: E712
    assert (variants["saving_vs_growth_pct"] < 0).all()
    for target in s.TARGETS:                                 # the formula must win
        best_ml = ml[ml["target"] == target]["mape_pct"].min()
        assert best_ml > mape.loc[(target, GROWTH), "mape_pct"]

    forest, boost = value.loc[("total", BEST)], value.loc[("commercial", "AdaBoost")]
    linear = mape.loc[("total", "Linear Regression")]
    items = [
        ("Does ML beat repeating last year?",
         f"Not convincingly. For total consumption, {BEST} missed by "
         f"{mape.loc[('total', BEST), 'mape_pct']:.1f}% on average, against "
         f"{mape.loc[('total', NAIVE), 'mape_pct']:.1f}% for repeating the same month last year. "
         "None of the nine model and sector combinations passed our rule for a clear win."),
        ("What worked best?",
         "A one-line formula: the same month last year, times the latest yearly growth. It missed "
         + ", ".join(f"{name} by {mape.loc[(t, GROWTH), 'mape_pct']:.1f}%" for t, name in
                     [("total", "total"), ("commercial", "commercial")])
         + f" and domestic by {mape.loc[('domestic', GROWTH), 'mape_pct']:.1f}%. No ML model had a "
         f"lower average miss, in any of the {variants['variant'].nunique()} designs we tried."),
        ("Which economic indicators helped?",
         "None that we can trust, in any sector. Consumer prices were often picked by the models, "
         "but mostly because prices and electricity use both rise over time. Being picked is not "
         "the same as helping."),
        ("Could an apparent gain be luck?",
         f"Yes. In one design, the five indicators together cut the error by "
         f"{forest.saving_from_economics_pct:.0f}% in one case and "
         f"{boost.saving_from_economics_pct:.0f}% in another. But groups of five random series "
         f"did at least as well {forest.fake_groups_as_good_pct:.0f}% and "
         f"{boost.fake_groups_as_good_pct:.0f}% of the time."),
        ("How stable were the results?",
         f"Unstable from year to year. Linear Regression missed total consumption by "
         f"{linear.mape_2024:.1f}% in 2024 but {linear.mape_2023:.1f}% in 2023. The {BEST}'s three "
         f"main inputs also changed: two different years shared only {shared['total']:.1f} of 3 "
         f"for total, but {shared['domestic']:.0f} of 3 for homes."),
        ("Why did ML struggle?",
         f"Probably growth and little data. Total consumption grew {yearly[2022]:.1f}%, "
         f"{yearly[2023]:.1f}% and {yearly[2024]:.1f}% in the three test years. Tree models such as "
         f"{BEST} cannot forecast above what they have seen, and {records} months of 2024 set new "
         "records. The first models had only 36 months to learn from."),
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
        rows = [[r.method, f"{r.mae_mkwh:,.0f}", f"{r.mape_pct:.1f}%",
                 *[f"{getattr(r, f'mape_{y}'):.1f}%" for y in s.TEST_YEARS],
                 f"{r.mape_sd_seeds:.2f}" if r.method in MODELS else "none",
                 verdict(r.meaningfully_beats_naive)]
                for r in summary[summary["target"] == target].itertuples()]
        return table(["Method", "MAE (MKWh)", "MAPE", *map(str, s.TEST_YEARS),
                      "Seed spread", "Clearly beats seasonal naive?"], rows, words=(7,))
    return per_sector(make)


def forecast_tables(data):
    """Every monthly number behind the first chart."""
    def make(target):
        """One row per month."""
        lines = data[target]["lines"]
        rows = [[pd.Timestamp(day).strftime("%b %Y"), *[f"{lines[n][i]:,.0f}" for n in lines]]
                for i, day in enumerate(data[target]["dates"])]
        return table(["Month", *lines], rows)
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


def shap_tables(data):
    """The numbers behind the fourth chart, in MKWh."""
    return per_sector(lambda target: table(
        ["Input", "Average (MKWh)", *map(str, s.TEST_YEARS)],
        [[r["feature"], f"{r['average']:,.0f}", *[f"{r[str(y)]:,.0f}" for y in s.TEST_YEARS]]
         for r in data[target]]))


def font_css():
    """Store the font inside the page, so it works without internet."""
    rules = []                                               # one rule per weight
    for weight in (400, 600):                                # normal and bold
        data = base64.b64encode((FONTS / f"fira-sans-{weight}.woff2").read_bytes()).decode()
        rules.append("@font-face { font-family: 'Fira Sans'; font-display: swap; "
                     f"font-weight: {weight}; "
                     f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}")
    return "\n".join(rules)


def main():
    """Run step 7 from start to finish."""
    monthly = pd.read_csv(s.CLEAN / "monthly.csv", index_col="date", parse_dates=True)
    summary = pd.read_csv(s.TABLES / "summary.csv")          # the main results
    real, fake = make_indicator_verdicts()                   # indicator tests
    forecasts, shap = forecast_data(load_errors()), shap_data()
    data = {"forecast": forecasts, "errors": error_data(summary), "shap": shap,
            "indicators": indicator_data(real, fake),
            "indicator_names": [plain(name) for name in s.INDICATORS.values()],
            # One scale for all sectors: a little more than the largest error.
            "error_limit": 1.05 * summary[[f"mape_{y}" for y in s.TEST_YEARS]].max().max()}

    parts = {                                                # placeholder -> content
        "FONTS": font_css(),
        "STYLE": (PAGE / "style.css").read_text(encoding="utf-8"),
        "SCRIPT": (PAGE / "script.js").read_text(encoding="utf-8"),
        "HEADLINES": headlines(summary, real),
        "FINDINGS": findings(summary, monthly),
        # One Sector menu for each chart, and one for the results table.
        **{f"MENU_{c.upper()}": sector_menu(c)
           for c in ("forecast", "errors", "indicators", "shap", "results")},
        "TESTS": str(len(real)),                             # how many tests were run
        "REFERENCES": reference_list(),
        "FORECAST_TABLES": forecast_tables(forecasts),
        "INDICATOR_TABLES": indicator_tables(real),
        "SHAP_TABLES": shap_tables(shap),
        "RESULT_TABLES": result_tables(summary),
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
