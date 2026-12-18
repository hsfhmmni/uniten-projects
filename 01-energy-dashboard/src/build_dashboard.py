"""
build_dashboard.py  -  STEP 3 of 4: turn the tidy CSVs into one HTML page.

Run from the 01-energy-dashboard folder with:   python src/build_dashboard.py
(Run load_clean.py and disagreements.py first.)

Words used in this file
  HTML   = HyperText Markup Language (the content of a web page)
  CSS    = Cascading Style Sheets (how the page looks)
  JS     = JavaScript (what makes the filters work in the browser)
  JSON   = JavaScript Object Notation (a text format JS can read)
  CSV    = Comma-Separated Values (a plain-text table)
  Plotly = the chart library; "trace" is its word for one line or set of bars
  MCO    = Movement Control Order, CMCO = Conditional MCO (COVID-19 rules)

How the page works
  Python calculates every number, builds each chart, and writes them into the
  page as JSON. In the browser, a little JS hides or shows points when a
  filter changes. All findings text is calculated here, in Python.
"""

# ---------------------------------------------------------------- 1. IMPORTS
import base64                          # turns the font files into text
import calendar                        # gives month names
import html                            # makes text safe to place in a page
import json                            # writes JSON
import sys                             # lets us stop with a message
from pathlib import Path               # handles folder paths

import pandas as pd                    # tables
import plotly.graph_objects as go      # chart building blocks
from plotly.offline import get_plotlyjs  # Plotly's own JS, for offline use

# --------------------------------------------------------------- 2. SETTINGS
ROOT = Path(__file__).resolve().parent.parent      # 01-energy-dashboard folder
CLEAN = ROOT / "data" / "clean"                    # input: tidy CSVs
OUTPUT = ROOT / "output" / "dashboard.html"        # output: the page
TEXTURE = ROOT.parent / "framework" / "page"       # the shared background texture
FONTS = ROOT / "assets" / "fonts"                  # the two font files
TABLES = ROOT / "output" / "tables"                # tables from steps 1 and 2
FIRST, LAST = 2018, 2024                           # first and last year
YEARS = list(range(FIRST, LAST + 1))               # [2018, ..., 2024]
MONTHS = list(calendar.month_abbr)[1:]             # ["Jan", ..., "Dec"]

# DOSM's electricity data has only TWO using sectors. Its "commercial" label
# also includes industry and mining, so we name it honestly here.
# Each entry: DOSM label -> (name on the page, colour).
ELEC = {
    "local_commercial": ("Commercial, industry & mining", "#1f6f5f"),
    "local_domestic": ("Domestic & public lighting", "#b8821b"),
}

# The annual energy data has more sectors. Homes keep the same brass,
# and the two business sectors stay in the same green family.
# Every chart colour has at least 3:1 contrast against white, so it still
# shows on a weak projector. Each entry: name -> (labels added, colour).
ENERGY_SECTORS = {
    "Residential (homes)": (["residential"], "#b8821b"),
    "Transport": (["transport"], "#8a3154"),
    "Non-energy use": (["non_energy"], "#b0857b"),
    "Commercial": (["commercial"], "#1f7a69"),
    "Agriculture & fishery": (["agriculture", "fishery"], "#96900f"),
    "Industrial": (["industrial"], "#123f38"),
}

# Twelve fuels are too many colours to tell apart, so oil products are grouped
# (the Energy Commission's own dashboard uses these same five groups).
FUELS = {
    "Petroleum products": (["petrol", "diesel", "fuel_oil", "lpg", "kerosene",
                            "jet_fuel", "refinery_gas", "non_energy"],
                           "#5d3f2d"),
    "Natural gas": (["natural_gas"], "#4f93aa"),
    "Electricity": (["electricity"], "#b4452f"),
    "Biodiesel": (["biodiesel"], "#8a9018"),
    "Coal & coke": (["coal_coke"], "#34424a"),
}

# Regions are not sectors, so they get greys plus different line patterns.
# Each entry: region -> (colour, line pattern, marker shape).
REGIONS = {
    "Peninsular Malaysia": ("#1c2421", "solid", "circle"),
    "Sabah": ("#56605b", "dash", "square"),
    "Sarawak": ("#8a938e", "dot", "diamond"),
}
INK, GREY = "#1c2421", "#8a938e"                   # neutral dark and mid grey

DOSM = "Source: Department of Statistics Malaysia (DOSM), OpenDOSM"
ST = "Source: Suruhanjaya Tenaga (ST, Energy Commission), MyEnergyStats"

# Every source used on the page. The order here sets the reference numbers.
# Each entry: short key -> (author, title, where to look, web address).
REFERENCES = {
    "use": ("Department of Statistics Malaysia (DOSM)",
        "Monthly Electricity Consumption",
        "OpenDOSM data catalogue",
        "https://open.dosm.gov.my/data-catalogue/electricity_consumption"),
    "mco": ("Bernama",
        "Chronology of MCO phases in the country",
        "news article; source of the MCO and Conditional MCO dates",
        "https://www.bernama.com/en/general/news.php?id=1920867"),
    "supply": ("Department of Statistics Malaysia (DOSM)",
        "Monthly Electricity Supply",
        "OpenDOSM data catalogue",
        "https://open.dosm.gov.my/data-catalogue/electricity_supply"),
    "fuel": ("Department of Statistics Malaysia (DOSM)",
        "Annual Final Energy Consumption by Commodity",
        "OpenDOSM data catalogue",
        "https://open.dosm.gov.my/data-catalogue/energy_consumption_commodity"),
    "sector": ("Department of Statistics Malaysia (DOSM)",
        "Annual Final Energy Consumption by Sector",
        "OpenDOSM data catalogue",
        "https://open.dosm.gov.my/data-catalogue/energy_consumption_sector"),
    "neb2018": ("Suruhanjaya Tenaga (Energy Commission)",
        "National Energy Balance 2018",
        "Table 16, PDF page 56; reserve margin formula, PDF page 81",
        "https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_20181.pdf"),
    "neb2019": ("Suruhanjaya Tenaga (Energy Commission)",
        "National Energy Balance 2019",
        "Table 16, PDF page 55",
        "https://www.st.gov.my/sites/default/files/2026-02/NEB_2019.pdf"),
    "neb2020": ("Suruhanjaya Tenaga (Energy Commission)",
        "National Energy Balance 2020",
        "Table 16, PDF page 55",
        "https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2020.pdf"),
    "neb2021": ("Suruhanjaya Tenaga (Energy Commission)",
        "National Energy Balance 2021",
        "Table 17, PDF page 57",
        "https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2021.pdf"),
    "neb2022": ("Suruhanjaya Tenaga (Energy Commission)",
        "National Energy Balance 2022",
        "Table 17, PDF page 57; written text, PDF page 11; non-energy use definition, PDF page 85",
        "https://www.st.gov.my/sites/default/files/2026-02/National_Energy_Balance_2022.pdf"),
    "dash2023": ("Suruhanjaya Tenaga (Energy Commission)",
        "MyEnergyStats Energy Dashboard, figures for 2023",
        "copy archived 10 February 2025",
        "https://web.archive.org/web/20250210231731/https://myenergystats.st.gov.my/dashboard"),
    "dash2024": ("Suruhanjaya Tenaga (Energy Commission)",
        "MyEnergyStats Energy Dashboard, figures for 2024",
        "copy archived 14 July 2025",
        "https://web.archive.org/web/20250714190220/https://myenergystats.st.gov.my/dashboard"),
    "tnb": ("Tenaga Nasional Berhad (TNB)",
        "Analyst Briefing, 4th Quarter FY2024",
        "PDF pages 6 and 28; confirms the 2024 Peninsular peak",
        "https://www.tnb.com.my/assets/quarterly_results/Analyst_Briefing_4QFY2024_Deck.pdf"),
    "ar2018": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2018",
        "PDF page 5",
        "https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_2018.pdf"),
    "ar2019": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2019",
        "PDF page 35",
        "https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_20191.pdf"),
    "ar2020": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2020",
        "PDF page 12",
        "https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan_ST_2020.pdf"),
    "ar2021": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2021",
        "PDF pages 16 and 17",
        "https://www.st.gov.my/sites/default/files/2026-02/ST_Annual_Report_2021_Compressed1.pdf"),
    "ar2022": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2022",
        "PDF pages 18 and 26",
        "https://www.st.gov.my/sites/default/files/2026-02/Laporan_Tahunan-ST_2022.pdf"),
    "ar2023": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2023",
        "PDF pages 24, 84 and 105",
        "https://www.st.gov.my/sites/default/files/2026-02/LaporanTahunan2023_0.pdf"),
    "ar2024": ("Suruhanjaya Tenaga (Energy Commission)",
        "Annual Report 2024",
        "PDF pages 14 and 27",
        "https://www.st.gov.my/sites/default/files/2026-09/Annual-Report-2024.pdf"),
    "database": ("Suruhanjaya Tenaga (Energy Commission)",
        "MyEnergyStats, Database tab",
        "choose Electricity, Maximum Demand, Utility; still showed 24,873 MW on 17 December 2026",
        "https://myenergystats.st.gov.my/dashboard"),
}
ACCESSED = "16 December 2026"                      # the day they were checked
NEB = [f"neb{y}" for y in range(2018, 2023)]       # five yearly reports
ANNUAL_REPORTS = [f"ar{y}" for y in range(2018, 2025)]  # seven reports


def cite(*keys):
    """Small clickable numbers, such as [1][3], that jump to the references."""
    order = list(REFERENCES)                       # position gives the number
    return " " + "".join(f'<a class="cite" href="#ref-{key}">'
                         f"[{order.index(key) + 1}]</a>" for key in keys)


# -------------------------------------------------------------- 3. LOAD DATA
def load(file_name):
    """Read one tidy CSV, with a helpful message if it is not there yet."""
    path = CLEAN / f"{file_name}.csv"
    if not path.exists():
        sys.exit(f"{path} is missing. Run: python src/load_clean.py")
    # Read the file into a table.
    return pd.read_csv(path)


def widen(df, time_col):
    """One row per period, one column per category: easier to calculate with."""
    # Pivot = turn the category names into columns.
    wide = df.pivot(index=time_col, columns="category", values="value")
    if time_col == "date":
        wide.index = pd.to_datetime(wide.index)    # text back into dates
    return wide


use = widen(load("electricity_consumption"), "date")      # monthly use
supply = widen(load("electricity_supply"), "date")        # monthly supply
by_sector = widen(load("energy_consumption_sector"), "year")   # annual
by_fuel = widen(load("energy_consumption_commodity"), "year")  # annual
regional = load("st_regional").dropna(subset=["value"])   # drop blank cells
reports = load("st_annual_report_margins")         # ST annual report margins

# --------------------------------------------------- 4. CALCULATE THE NUMBERS
# "Total consumption" here means DOSM's "local" row: electricity used inside
# Malaysia. DOSM's own "total" row also contains exports and losses.
annual = use.groupby(use.index.year).sum()         # add 12 months per year
# Do the same for supply: group the months by year, then add them up.
annual_supply = supply["total"].groupby(supply.index.year).sum()


def pct(new, old):
    """Percentage change from old to new."""
    return (new / old - 1) * 100


def change(value):
    """Describe a change in words, for example 'rose 3.2%' or 'fell 1.0%'."""
    return f"{'rose' if value >= 0 else 'fell'} {abs(value):.1f}%"


def join(items):
    """Join words in English: 'a', 'a and b', or 'a, b and c'."""
    items = list(items)                        # make sure it is a list we can count
    if len(items) == 1:
        return items[0]                        # one item needs no commas
    # [:-1] means all but the last item; [-1] means the last one.
    return ", ".join(items[:-1]) + " and " + items[-1]


total_last, total_first = annual.loc[LAST, "local"], annual.loc[FIRST, "local"]
growth = pct(total_last, total_first)              # growth, 2018 to 2024
supply_growth = pct(annual_supply[LAST], annual_supply[FIRST])
shares = annual[list(ELEC)].div(annual["local"], axis=0) * 100  # % per year
top = shares.loc[LAST].idxmax()                    # biggest sector, last year

# MCO drop: April 2020 is the only whole month inside the strict MCO, so we
# compare it with April 2019. Same month = same season, so it is a fair test.
apr20, apr19 = use.loc["2020-04-01"], use.loc["2019-04-01"]
mco = {key: pct(apr20[key], apr19[key]) for key in ["local", *ELEC]}
worst = min(ELEC, key=lambda key: mco[key])        # sector that fell the most
other = next(key for key in ELEC if key != worst)  # the remaining sector
year_drop = pct(annual.loc[2020, "local"], annual.loc[2019, "local"])

# Seasonality: average each calendar month over the seven years.
month_avg = use["local"].groupby(use.index.month).mean()
per_day = use["local"] / use.index.days_in_month   # adjust for month length
day_avg = per_day.groupby(per_day.index.month).mean()
normal = use.loc[~use.index.year.isin([2020, 2021]), "local"]  # no lockdowns
normal_avg = normal.groupby(normal.index.month).mean()

# How many different months were the highest, looking at each year alone?
peak_dates = use["local"].groupby(use.index.year).idxmax()
peak_months = peak_dates.dt.month.nunique()        # count of distinct months


def top_months(series, n=3):
    """Names of the n highest months, highest first."""
    return join(calendar.month_name[m] for m in series.nlargest(n).index)


# Gap between supply and use inside Malaysia, as a share of supply.
gap = (annual_supply - annual["local"]) / annual_supply * 100
loss = annual["losses"] / annual_supply * 100
# Safety check: stop if the gap is not exactly exports plus losses.
left_over = annual_supply - annual["local"] - annual["exports"] - annual["losses"]
if left_over.abs().max() > 1:
    sys.exit("The supply gap no longer equals exports plus losses.")


# ----------------------------------------------------- 5. WRITE THE FINDINGS
def margin_ranking(df):
    """Latest year with every region, as (year, margins from low to high)."""
    # Keep only the reserve margin rows, then give each region a column.
    margins = df[df["category"] == "reserve_margin_pct"]
    table = margins.pivot(index="year", columns="region", values="value")
    full = table.dropna()                          # years with every region
    if len(table.columns) < 2 or full.empty:
        return None                                # nothing fair to compare
    year = full.index.max()                        # latest complete year
    # Sorted from low to high, so the first region is the thinnest.
    return year, full.loc[year].sort_values()


def region_finding():
    """Answer question 5, but only if reserve margins have been typed in."""
    main = margin_ranking(regional)            # the main source
    if main is None:
        return ("Not answered yet, because no single year has reserve margins for two "
                "or more regions in data/raw/st_regional.csv.")
    year, row = main                           # separate the two results
    # Write the list as "Sarawak 26%, Sabah 27% and ...". ".0f" = no decimals.
    listed = join(f"{r} {v:.0f}%" for r, v in row.items())
    text = (f"On the Energy Commission's dashboard figures, {row.index[0]} was "
            f"thinnest in {year}, with {listed}.")
    second = margin_ranking(reports)               # the annual reports
    if second is not None:
        year2, row2 = second                   # latest year in the annual reports
        low, value = row2.index[0], row2.iloc[0]   # thinnest region there
        text += (f" The Commission's annual reports give {low} "
                 f"{value:.0f}% in {year2}")
        # Find the main source's figure for that same region and year.
        same = regional[(regional["region"] == low)
                        & (regional["year"] == year2)
                        & (regional["category"] == "reserve_margin_pct")]
        if not same.empty:
            text += f", against {same['value'].iloc[0]:.0f}% on the dashboard"
        # Say clearly what these figures cannot prove.
        text += (". The sources use different capacity definitions. The annual "
                 "reports lack a comparable figure for Sarawak, so these margins "
                 "cannot establish which region faces the greatest risk of outages.")
    return text


def lower_name(key):
    """Page name of an electricity sector, in lower case for sentences."""
    return ELEC[key][0].lower()


FINDINGS = [                                       # (question, answer, sources)
    ("How much did total consumption grow from 2018 to 2024?",
     f"Electricity used inside Malaysia {change(growth)}, from "
     f"{total_first:,.0f} to {total_last:,.0f} MKWh. Total supply "
     f"{change(supply_growth)}; consumption grew faster because recorded "
     f"losses shrank from {loss[FIRST]:.1f}% to {loss[LAST]:.1f}% of supply "
     f"and exports also fell, and part of that (a step down in early "
     f"2023) may be a recording change.", ["use", "supply"]),
    ("How big was the 2020 Movement Control Order (MCO) drop, and which sector "
     "fell most?",
     f"In April 2020, the only full month under the strict MCO, consumption "
     f"{change(mco['local'])} compared with April 2019. {lower_name(worst).capitalize()} "
     f"{change(mco[worst])} while {lower_name(other)} {change(mco[other])}. "
     f"Over the whole of 2020, consumption {change(year_drop)}.",
     ["use", "mco"]),
    ("Which months have the highest electricity use?",
     f"On average {top_months(month_avg)} have the highest consumption, but "
     f"the pattern is weak, as {peak_months} different months were the highest "
     f"across the {len(YEARS)} years. Without the 2020 and 2021 lockdown "
     f"years the top three are {top_months(normal_avg)}. Adjusting for month "
     f"length across all years puts {top_months(day_avg)} first. These figures measure "
     f"electricity consumption, not peak load in megawatts (MW).", ["use"]),

    ("How has each sector's share changed?",
     " ".join(f"{ELEC[k][0]} went from {shares.loc[FIRST, k]:.2f}% in {FIRST} "
              f"to {shares.loc[LAST, k]:.2f}% in {LAST} "
              f"({shares.loc[LAST, k] - shares.loc[FIRST, k]:+.2f} percentage "
              f"points)." for k in ELEC), ["use"]),
    ("Which region has the thinnest reserve margin?", region_finding(),
     ["dash2023", "dash2024", "ar2023"]),
]


# ----------------------------------------------------------- 6. BUILD CHARTS
def style(fig, y_title, axis, x_title, height=380):
    """Give every chart the same clean look. 'axis' tells the JS its x type."""
    # Layout = everything except the data: size, font, legend and so on.
    fig.update_layout(
        template="plotly_white", height=height,
        font=dict(family="Public Sans, system-ui, sans-serif",
                  size=13, color=INK),
        margin=dict(l=10, r=10, t=10, b=10),       # small outer margins
        # The legend starts at the top left corner of the chart box. The JS
        # below measures it and leaves exactly enough room underneath.
        legend=dict(orientation="h", xref="container", yref="container",
                    x=0, y=1, xanchor="left", yanchor="top",
                    traceorder="normal"),
        hovermode="x unified",                     # one box for all lines
        meta=dict(axis=axis),                      # a note for the JS below
        dragmode=False,                            # easier scrolling on phones
    )
    # automargin makes room so axis labels are never cut off.
    fig.update_xaxes(title=x_title, automargin=True, showgrid=False,
                     tickangle=0,                  # never tilt the labels
                     # Short invisible ticks push the labels down a little,
                     # so the first year does not touch the 0 beside it.
                     ticks="outside", ticklen=8, tickcolor="rgba(0,0,0,0)")
    # Start the axis at zero, so differences are not exaggerated. The tick
    # format puts commas in large numbers.
    fig.update_yaxes(title=y_title, automargin=True, rangemode="tozero",
                     gridcolor="#e2e5e0", tickformat=",")
    return fig


def text_dates(index):
    """Dates as text such as 2018-01-01, which JS can read easily."""
    return [f"{d:%Y-%m-%d}" for d in index]


def shade_mco(fig):
    """Shade the strict MCO, and more lightly the CMCO that followed."""
    # vrect = a vertical band. This one is the strict MCO.
    fig.add_vrect(x0="2020-03-18", x1="2020-05-03", fillcolor=GREY,
                  opacity=0.30, line_width=0, layer="below")
    # The Conditional MCO gets a paler band (lower opacity).
    fig.add_vrect(x0="2020-05-04", x1="2020-06-09", fillcolor=GREY,
                  opacity=0.13, line_width=0, layer="below")
    # A small label beside the band. yref="paper" means "the top of the chart".
    fig.add_annotation(x="2020-03-10", y=1, yref="paper", text="MCO",
                       showarrow=False, xanchor="right", yanchor="top")


figs = {}                                          # every chart, by name

# Chart 1: monthly consumption by sector (lines).
fig = go.Figure()                              # an empty chart to add lines to
for key, (label, colour) in ELEC.items():
    fig.add_scatter(x=text_dates(use.index), y=use[key].tolist(),
                    name=label, mode="lines", line=dict(color=colour, width=2),
                    meta=dict(sector=key),         # used by the sector filter
                    hovertemplate="%{y:,.0f} MKWh")
shade_mco(fig)
fig.update_xaxes(hoverformat="%b %Y")              # shows "Apr 2020" on hover
figs["monthly"] = style(fig, "Consumption (MKWh per month)", "date", "Month")

# Chart 2: average by calendar month (stacked bars). The raw monthly numbers
# go along in "meta" so the JS can redo the average for the chosen years.
fig = go.Figure()
for key, (label, colour) in ELEC.items():
    # Average of all Januaries, all Februaries, and so on.
    average = use[key].groupby(use.index.month).mean()
    fig.add_bar(x=MONTHS, y=average.round(1).tolist(), name=label,
                marker=dict(color=colour, line=dict(color="white", width=1)),
                # rawX = the dates, rawY = the values, rawDays = days in each month.
                # The page needs rawDays for its monthly or daily use choice.
                meta=dict(sector=key, rawX=text_dates(use.index),
                          rawY=use[key].tolist(), rawDays=use.index.days_in_month.tolist()),
                hovertemplate="%{y:,.0f} MKWh")
fig.update_layout(barmode="stack", bargap=0.25)  # put the bars on top of each other
figs["season"] = style(fig, "Average consumption (MKWh)", "month",
                       "Calendar month", 340)
# Twelve month names need more room on a phone, so let these labels turn.
figs["season"].layout.xaxis.tickangle = None
figs["season"].layout.xaxis.dtick = 1              # but show all twelve

# Chart 3: each sector's share of the year (stacked to 100%).
fig = go.Figure()
for key, (label, colour) in ELEC.items():
    fig.add_bar(x=YEARS, y=shares[key].round(2).tolist(), name=label,
                marker=dict(color=colour, line=dict(color="white", width=2)),
                text=[f"{v:.0f}%" for v in shares[key]],  # label on the bar
                textposition="inside", insidetextanchor="middle", textangle=0,
                constraintext="none",              # never shrink the labels
                insidetextfont=dict(
                    color="white" if key == "local_commercial" else INK),
                meta=dict(sector=key), hovertemplate="%{y:.1f}%")
fig.update_layout(barmode="stack", bargap=0.3)
# Taller than usual, to match the card beside it, which has more text.
figs["share"] = style(fig, "Share of consumption (%)", "year", "Year", 540)

# Chart 4: supply against consumption, with the gap lightly filled.
fig = go.Figure()
fig.add_scatter(x=text_dates(use.index), y=use["local"].tolist(),
                name="Consumption inside Malaysia", mode="lines",
                line=dict(color=GREY, width=2), hovertemplate="%{y:,.0f} MKWh")
fig.add_scatter(x=text_dates(supply.index),
                y=supply["total"].tolist(),
                name="Total supply", mode="lines",
                line=dict(color=INK, width=2),
                # "tonexty" colours the space down to the line drawn before this one.
                fill="tonexty", fillcolor="rgba(138,147,142,0.18)",
                hovertemplate="%{y:,.0f} MKWh")
fig.update_xaxes(hoverformat="%b %Y")
figs["supply"] = style(fig, "Electricity (MKWh per month)", "date", "Month")

# Chart 5: annual energy by fuel (stacked area).
# Add the detailed fuels together into the five groups set above.
fuel_table = pd.DataFrame({label: by_fuel[cols].sum(axis=1)
                           for label, (cols, _) in FUELS.items()})
fig = go.Figure()
for label, (_, colour) in FUELS.items():
    fig.add_scatter(x=YEARS, y=fuel_table[label].tolist(), name=label,
                    stackgroup="fuel",             # piles the areas up
                    mode="lines+markers", fillcolor=colour,
                    line=dict(color="white", width=1.5),
                    marker=dict(color=colour, size=5),
                    hovertemplate="%{y:,.0f} ktoe")
figs["fuel"] = style(fig, "Final energy use (ktoe)", "area", "Year", 420)

# Chart 6: annual energy by sector (stacked bars).
# Add the sector labels together in the same way.
sector_table = pd.DataFrame({label: by_sector[cols].sum(axis=1)
                             for label, (cols, _) in ENERGY_SECTORS.items()})
fig = go.Figure()
for label, (_, colour) in ENERGY_SECTORS.items():
    fig.add_bar(x=YEARS, y=sector_table[label].tolist(), name=label,
                marker=dict(color=colour, line=dict(color="white", width=1.5)),
                meta=dict(sector=label),        # used by this chart's menu
                hovertemplate="%{y:,.0f} ktoe")
fig.update_layout(barmode="stack", bargap=0.3)
figs["sector"] = style(fig, "Final energy use (ktoe)", "year", "Year", 420)


def margin_chart(df):
    """Line chart of reserve margin, one line per region."""
    chart = go.Figure()
    for region, (colour, dash, symbol) in REGIONS.items():
        part = df[df["region"] == region].set_index("year")
        if part.empty:
            continue                               # no line for this region
        line = part["value"].reindex(YEARS)        # missing years become gaps
        chart.add_scatter(x=YEARS, name=region, mode="lines+markers",
                          y=[None if pd.isna(v) else v for v in line],
                          line=dict(color=colour, dash=dash, width=2),
                          marker=dict(symbol=symbol, size=9),
                          meta=dict(region=region),
                          hovertemplate="%{y:.1f}%")
    style(chart, "Reserve margin (%)", "year", "Year", 340)
    chart.update_yaxes(range=[0, 50])              # same scale on both charts
    return chart


def region_charts():
    """Build the regional charts. Returns a list of (chart name, region)."""
    made = []                                  # will list every chart we build
    for region in REGIONS:                         # one bar chart per region
        part = regional[regional["region"] == region]  # rows for this region
        wide = part.pivot(index="year", columns="category", values="value")
        # Each bar: (column in the data, name on the page, colour).
        bars = [("peak_demand_mw", "Peak demand", INK),
                ("installed_capacity_mw", "Generating capacity", "#808a84")]
        bars = [b for b in bars if b[0] in wide]   # skip measures left blank
        if not bars:
            continue                               # nothing to draw here
        chart = go.Figure()
        for column, label, colour in bars:
            data = wide[column].dropna()           # leave gaps as gaps
            chart.add_bar(x=data.index.tolist(), y=data.tolist(), name=label,
                          marker_color=colour, hovertemplate="%{y:,.0f} MW")
        chart.update_layout(barmode="group", bargap=0.3)  # bars side by side
        key = "region_" + region.split()[0].lower()      # e.g. region_sabah
        figs[key] = style(chart, "Power (MW)", "year", "Year", 320)
        # Remember the chart's name and region for the page.
        made.append((key, region))

    margins = regional[regional["category"] == "reserve_margin_pct"]
    if not reports.empty:                          # the second source
        figs["margin_reports"] = margin_chart(reports)
        made.insert(0, ("margin_reports", None))   # None = several regions
    if not margins.empty:                          # the main source goes first
        figs["margin"] = margin_chart(margins)
        made.insert(0, ("margin", None))
    return made


REGION_CHARTS = region_charts()                    # empty list if no data


# ------------------------------------------------------ 7. PIECES OF THE PAGE
def data_table(df, decimals=0):
    """A fold-out table, so every chart can also be read as plain numbers."""
    df = df.rename_axis(index=None, columns=None)  # no extra heading rows
    table = df.to_html(border=0, float_format=lambda v: f"{v:,.{decimals}f}",
                       na_rep="no data")
    # <details> folds and unfolds without any JS. tabindex='0' lets people
    # scroll the table with the keyboard; the aria-label names it for screen
    # readers (software that reads a page aloud).
    return ("<details><summary>View the numbers (2018-2024)</summary>"
            f"<div class='scroll' tabindex='0' role='region' aria-label='Scrollable data table'>{table}</div></details>")


def options(choices, selected=None):
    """The choices inside a drop-down menu, from (value, label) pairs."""
    return "".join(f'<option value="{html.escape(str(value))}"'
                   f'{" selected" if value == selected else ""}>'
                   f"{html.escape(str(label))}</option>"
                   for value, label in choices)


# Each chart that can be split by sector has its own menu, listing the sectors
# in that chart. Each entry: chart name -> (value, label) pairs.
ELEC_CHOICES = [("all", "All sectors"), *[(k, v[0]) for k, v in ELEC.items()]]
SECTOR_MENUS = {
    "monthly": ELEC_CHOICES,
    "season": ELEC_CHOICES,
    "share": ELEC_CHOICES,
    "sector": [("all", "All sectors"), *[(k, k) for k in ENERGY_SECTORS]],
}


def card(chart, title, note, source, table, region=None):
    """One chart card: title, chart, explanation, source, numbers."""
    # data-region lets the JS hide the card when another region is chosen.
    tag = "" if region is None else f' data-region="{region}"'
    # Some cards have an extra control or message between title and chart.
    controls = ""
    # form="filters" makes a menu part of the filter form, so Reset clears it.
    if chart in SECTOR_MENUS:
        controls = ('<label>Sector <select form="filters" class="sector-menu" '
                    f'id="sector-{chart}" aria-label="Sector for {title}">'
                    f"{options(SECTOR_MENUS[chart])}</select></label>")
    # The calendar-month chart can compare monthly totals or daily use.
    if chart == "season":
        controls += ('<label>Compare <select form="filters" id="basis">'
                     '<option value="monthly">Monthly use (MKWh)</option>'
                     '<option value="daily">Daily use (MKWh/day)</option></select></label>')
    if controls:                                   # put the menus in one row
        controls = f'<div class="controls">{controls}</div>'
    # Charts whose side axis can zoom in get a line of text. The JS uses it to
    # say where the axis starts, so nobody assumes it starts at zero.
    if chart in ("monthly", "supply"):
        controls += f'<p id="zoom-{chart}" class="uses" hidden></p>'
    # An empty line of text. The JS fills it in to say which definition of
    # capacity applies to the years on screen.
    if chart == "margin" or chart.startswith("region_"):
        controls = f'<p id="basis-{chart}" class="uses"></p>'
    # A hidden message. The JS shows it when Sabah's 2024 figure is missing.
    if chart == "margin_reports":
        controls = '<p id="report-status" class="note" role="status" hidden></p>'
    note_html = f'<p class="note">{note}</p>' if note else ""  # skip if empty
    # The card itself. "reader" is the Read values menu, and "values" is where
    # its numbers appear. role="status" makes screen readers announce them.
    return f"""
    <section class="card"{tag}>
      <h3>{title}</h3>
      {controls}
      <div class="chart" id="chart-{chart}" role="img"
           aria-label="{title}"></div>
      <div class="reader" id="reader-{chart}">
        <label>Read values <select id="period-{chart}" aria-label="Read values for {title}">
          <option value="">Select period</option></select></label>
        <div class="values" id="values-{chart}" role="status" aria-atomic="true"></div>
      </div>
      {note_html}
      <p class="source">{source}</p>
      {table}
    </section>"""


def monthly_table(df, names):
    """Prepare monthly numbers for the fold-out table."""
    out = df[list(names)].rename(columns=names)    # pick and rename columns
    out.index = [f"{d:%b %Y}" for d in out.index]  # "Jan 2018"
    return data_table(out)


# The table under the calendar-month chart, with month names as rows.
season_table = pd.DataFrame({"Average per month (MKWh)": month_avg,
                             "Average per day (MKWh)": day_avg})
season_table.index = MONTHS
both = use.assign(supply=supply["total"])          # add supply as a column

# Build the six national chart cards, in page order. Each card needs:
# chart name, title, note, source, table of numbers, filters that apply.
CARDS = "".join([
    card("monthly", "Monthly electricity consumption by sector",
         "The dark band is the strict Movement Control Order (MCO), 18 March "
         "to 3 May 2020. The lighter band is the Conditional MCO, to 9 June "
         "2020." + cite("mco") + " The Department of "
         "Statistics Malaysia (DOSM) counts industry and mining as commercial, "
         "and public lighting as domestic.",
         f"{DOSM}, Monthly Electricity Consumption." + cite("use"),
         monthly_table(use, {k: f"{v[0]} (MKWh)" for k, v in ELEC.items()})),
    card("season", "Average consumption by calendar month",
         f"Across both sectors in 2018-2024, {top_months(month_avg)} have the "
         f"highest monthly totals on average. By daily use, {top_months(day_avg)} "
         "rank highest. Daily use divides each monthly total by its calendar days "
         "before averaging across the selected years, including leap years.",
         f"{DOSM}, Monthly Electricity Consumption. Averages calculated here."
         + cite("use"),
         data_table(season_table, 1)),
    card("share", "Share of electricity consumption by sector",
         "",                                       # no note on this chart
         f"{DOSM}, Monthly Electricity Consumption. Shares calculated here."
         + cite("use"),
         data_table(shares.rename(
             columns={k: f"{v[0]} (%)" for k, v in ELEC.items()}), 1)),
    card("supply", "Electricity supply and consumption",
         f"The gap was {gap[LAST]:.1f}% of supply in {LAST}. In DOSM's data it "
         "is made up of exports and recorded losses, mostly losses. Losses "
         "could include energy lost as heat in power lines, or electricity "
         "the system uses itself, but the data does not split these, so the "
         f"cause cannot be proven here. Losses went from {loss[2022]:.1f}% of "
         f"supply in 2022 to {loss[2023]:.1f}% in 2023; such a sudden step may "
         "be a change in recording and not a real improvement.",
         f"{DOSM}, Monthly Electricity Supply and Monthly Electricity "
         "Consumption." + cite("use", "supply"),
         monthly_table(both, {"supply": "Total supply (MKWh)",
                              "local": "Consumption (MKWh)",
                              "exports": "Exports (MKWh)",
                              "losses": "Losses (MKWh)"})),
    card("fuel", "Annual final energy use by fuel",
         "Final energy is all energy delivered to users, not only electricity. "
         "The unit is ktoe, kilotonnes of oil equivalent. Petroleum products "
         "combine petrol, diesel, jet fuel, liquefied petroleum gas (LPG), "
         "fuel oil, kerosene, refinery gas and non-energy products.",
         f"{DOSM}, Annual Final Energy Consumption by Commodity."
         + cite("fuel"),
         data_table(fuel_table)),
    card("sector", "Annual final energy use by sector",
         "Non-energy use means products not burned for energy, such as bitumen "
         "and lubricants, and fuel used as an industrial raw material, such as "
         "natural gas." + cite("neb2022") + " The annual and monthly sector definitions differ.",
         f"{DOSM}, Annual Final Energy Consumption by Sector."
         + cite("sector"),
         data_table(sector_table)),
])


def region_panel():
    """The regional section: charts, or a placeholder when there is no data."""
    # Nothing typed in yet: show a message in place of the charts.
    if not REGION_CHARTS:
        return ("<div class='placeholder'><strong>Regional data has not been "
                "added yet.</strong><br>Fill in data/raw/st_regional.csv, then "
                "run load_clean.py and build_dashboard.py again.</div>")
    parts = []                                 # the finished cards
    for chart, region in REGION_CHARTS:
        # The usual source line; some charts change it further down.
        credit = (f"{ST}: National Energy Balance reports (2018-2022) and "
                  "archived dashboard (2023-2024). Entered by hand."
                  + cite(*NEB, "dash2023", "dash2024"))
        if region is None:                         # a reserve margin chart
            data = regional if chart == "margin" else reports  # pick the right source
            data = data[data["category"] == "reserve_margin_pct"]
            table = data.pivot(index="year", columns="region", values="value")
            if chart == "margin":
                title = "Reserve margin by region"
                note = ("Reserve margin is spare capacity as a percentage of "
                        "peak demand" + cite("neb2018") + ". A thin margin leaves less room for "
                        "breakdowns. The source changes after 2022, so part "
                        "of the change between 2022 and 2023 may come from "
                        "how capacity was counted.")
            else:
                title = "Reserve margin in the Commission's annual reports"
                note = ("A second official source. For Sabah it counts only "
                        "dependable capacity, what its power stations can "
                        "deliver under the stated conditions. This series does "
                        "not cover Sarawak, and nothing was found for Sabah "
                        "in 2024.")
                credit = (f"{ST}: Annual Reports 2018-2024. Entered by hand."
                          + cite(*ANNUAL_REPORTS))
        else:                                      # one region's bar chart
            data = regional[regional["region"] == region]
            table = data.pivot(index="year", columns="category",
                               values="value")
            table = table.rename(columns={
                "peak_demand_mw": "Peak demand (MW)",
                "installed_capacity_mw": "Generating capacity (MW)",
                "reserve_margin_pct": "Reserve margin (%)"})
            title = f"{region}: peak demand and generating capacity"
            note = ("Each region has its own scale, so compare bars within a "
                    "region and not between regions. Capacity means available "
                    "capacity for 2018-2022 and installed capacity as "
                    "shown on the dashboard for 2023-2024, so the two "
                    "periods may not be counted in the same way.")
        if region == "Peninsular Malaysia":        # a second source agrees
            credit += " Tenaga Nasional Berhad (TNB) confirms the 2024 peak." + cite("tnb")
        # The last value lists the regions this card covers, separated by "|".
        parts.append(card(chart, title, note, credit,
                          data_table(table, 1),
                          region or "|".join(table.columns)))
    return f"<div class='grid'>{''.join(parts)}</div>"


def compare_table(headings, rows):
    """A small table that compares sources. Cells may contain citations."""
    head = "".join(f"<th>{h}</th>" for h in headings)
    body = "".join("<tr><th>" + row[0] + "</th>"
                   + "".join(f"<td>{cell}</td>" for cell in row[1:]) + "</tr>"
                   for row in rows)
    # The box lets the table scroll sideways, with the keyboard too, if a phone is too narrow
    return (f"<div class='compare-box' tabindex='0' role='region' aria-label='Source comparison'>"
            f"<table class='compare'><thead><tr>{head}</tr></thead>"
            f"<tbody>{body}</tbody></table></div>")


def disagreement(title, what, table, used, why):
    """One card: what disagrees, the values, which one we use, and why."""
    return f"""
    <section class="card">
      <h3>{title}</h3>
      <p class="note">{what}</p>
      {table}
      <p class="note"><strong>Used on this page:</strong> {used}</p>
      <p class="note"><strong>Why:</strong> {why}</p>
    </section>"""


def disagreements_panel():
    """The four places where the official sources do not agree."""
    def read(name):                                # a table from step 2
        path = TABLES / f"{name}.csv"
        if not path.exists():
            sys.exit(f"{path} is missing. Run: python src/disagreements.py")
        return pd.read_csv(path)

    def small(text):                               # small print under a value
        return f"<small>{text}</small>"

    # 1. Sabah's reserve margin, one row for each year.
    sabah = read("sabah_margins")
    rows = []
    for _, row in sabah.iterrows():
        year = int(row["year"])
        # Up to 2022 the figure is from a report, then from the dashboard.
        main_source = f"neb{year}" if year <= 2022 else f"dash{year}"
        if pd.isna(row["annual_report_pct"]):      # no figure was published
            report, gap_text = "not found", "-"
        else:
            report = (f"{row['annual_report_pct']:g}%"
                      + small(row["annual_report_location"] + cite(f"ar{year}")))
            gap_text = f"{row['gap_points']:.1f}"
        rows.append([str(year), report,
                     f"{row['main_pct']:g}%" + small(row["main_location"] + cite(main_source)),
                     gap_text])
    widest = sabah.loc[sabah["gap_points"].idxmax()]      # the biggest gap
    first = disagreement(
        "Sabah's reserve margin",
        "Two series from the same Commission. They differ most in "
        f"{int(widest['year'])}, with {widest['annual_report_pct']:g}% in the Annual Report "
        f"against {widest['main_pct']:g}% on the dashboard.",
        compare_table(["Year", "Annual Reports", "Energy Balance, then dashboard",
                       "Gap (points)"], rows),
        "the Energy Balance and dashboard series, in the main reserve margin chart. "
        "The Annual Reports have their own chart beside it.",
        "it covers all three regions in every year, so regions can be compared. The "
        "Annual Reports leave out Sarawak, and no 2024 figure was found for Sabah. "
        "For Sabah, the Annual Reports count only dependable capacity, what the power "
        "stations can be relied on to deliver, which is one reason they are lower.")

    # 2. The 2022 report's written text against its own table.
    neb = read("neb2022_margins").set_index("region")
    second = disagreement(
        "The 2022 Energy Balance contradicts itself",
        "The report gives two different reserve margins for Sabah and Sarawak.",
        compare_table(
            ["Region", "Text, page 11", "Table 17, page 57", "Formula check"],
            [[region, f"{v['text_pct']:g}%", f"{v['table_pct']:g}%", f"{v['formula_pct']:g}%"]
             for region, v in neb.iterrows()]),
        "the table." + cite("neb2022") + " Page numbers are PDF pages.",
        "it agrees with itself. Using the capacity and peak demand printed in the same "
        "table, the formula gives the table's margins and not the ones in the text.")

    # 3. The 2024 peak in four places.
    peak = read("peak_2024")
    odd = peak[peak["used"] == "no"].iloc[0]       # the one we do not use
    good = peak[peak["used"] == "yes"].iloc[0]     # the first one we do use
    third = disagreement(
        "Peninsular Malaysia's 2024 peak demand",
        "Three official places give one number. The Commission's own database "
        "gives another.",
        compare_table(["Source", "Peak (MW)"],
                      [[html.escape(v["source"]) + small(v["location"] + cite(v["reference"])),
                        f"{v['value']:,.0f}"] for _, v in peak.iterrows()]),
        f"{good['value']:,.0f} MW.",
        "three sources agree on it. The other number would mean growth of "
        f"{odd['growth_since_2023_pct']:.0f}% in one year, against "
        f"{good['growth_since_2023_pct']:.1f}%. It may be a typing error, but "
        "that has not been confirmed.")

    # 4. The sudden change at the start of 2023.
    jump = read("january_2023")
    labels = {"month": "December 2022 to January 2023", "year": "full year, 2022 to 2023"}
    fourth = disagreement(
        "A sudden change in January 2023",
        "Here one source changes suddenly, instead of two sources disagreeing. "
        "Private generation more than doubled in a month, and recorded losses "
        "stepped down at about the same time.",
        compare_table(
            ["Measure", "Before", "After"],
            [[v["measure"] + small(labels[v["period"]]),
              *[f"{x:.1f}%" if v["unit"] == "%" else f"{x:,.0f} MKWh"
                for x in (v["before"], v["after"])]] for _, v in jump.iterrows()]),
        "both periods exactly as published, with nothing adjusted.",
        "DOSM's dataset pages do not explain the change," + cite("use", "supply")
        + " so a real change cannot be told apart from a new way of recording. Any "
        "correction would be an invented number. These are online datasets, so there "
        "are no page numbers.")
    return first + second + third + fourth


def source_months():
    """When the monthly DOSM file ends, and the year its last months fall in."""
    table = pd.read_csv(TABLES / "data_check.csv").set_index("file")
    end = pd.Timestamp(table.loc["electricity_consumption.csv", "source_file_ends"])
    start = end - pd.DateOffset(months=5)          # the latest six months
    years = str(end.year) if start.year == end.year else f"{start.year} and {end.year}"
    return f"{end:%B %Y}", years


SOURCE_END, PROVISIONAL_YEARS = source_months()    # "June 2026" and "2026"

HEADLINES = "".join(                               # the three big numbers
    f"<div class='stat'><p>{label}</p><strong>{value}</strong>"
    f"<span>{detail}</span></div>"
    for label, value, detail in [
        (f"Total electricity consumption, {LAST}", f"{total_last:,.0f} MKWh",
         f"{total_last / 1000:,.2f} terawatt-hours (TWh) used in Malaysia"),
        (f"Growth, {FIRST} to {LAST}", f"{growth:+.1f}%",
         f"from {total_first:,.0f} MKWh in {FIRST}"),
        (f"Largest sector's share, {LAST}", f"{shares.loc[LAST, top]:.1f}%",
         html.escape(ELEC[top][0])),
    ])
# Turn each finding into a numbered list item with its citations.
# html.escape makes characters such as & safe to show on a page.
FINDINGS_HTML = "".join(f"<li><h3>{html.escape(question)}</h3>"
                        f"<p>{html.escape(answer)}{cite(*sources)}</p></li>"
                        for question, answer, sources in FINDINGS)
REFERENCES_HTML = "".join(                         # the numbered list
    f'<li id="ref-{key}">{author}. <em>{title}</em>. {detail}. '
    f'<a href="{html.escape(link)}" target="_blank" rel="noopener">{link}</a>'
    f"</li>" for key, (author, title, detail, link) in REFERENCES.items())


# -------------------------------------------------------- 8. THE PAGE TEMPLATE
# Words like @@CARDS@@ are placeholders that Python swaps for real content.
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<!-- This line makes the page fit phone screens. -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Malaysia's electricity, 2018-2024</title>
<meta name="author" content="Hasif Hammani Mohd Alizam">
<style>
/* The page font, stored inside this file so it works offline. */
@@FONTS@@
@@TEXTURE_CSS@@
/* Design tokens: every colour and size used by the page layout, in one place.
   Style: a central bank report. A deep pine title band, then charts printed on
   white plates on warm paper. */
:root {
  --text: #14201c;        /* main text: a green-black ink */
  --muted: #4f5a55;       /* smaller supporting text on paper */
  --accent: #1f6f5f;      /* pine green: links, buttons and focus */
  --pine-deep: #0e3a32;   /* the title band */
  --brass-light: #e8c477; /* brass text on the pine band */
  --mist: #c9d6d1;        /* quieter text on the pine band */
  --page: #f6f3ec;        /* page background: warm paper */
  --card: #ffffff;        /* the white plate each chart and table is printed on */
  --line: #ddd8cc;        /* thin dividing lines */
  --control: #7d8781;     /* borders of menus and buttons */
  --side: max(16px, calc((100% - 1200px) / 2));  /* left and right margins */
}
/* Older browsers do not know max(), so give them a simple margin */
@supports not (width: max(1px, 2px)) { :root { --side: 16px; } }
/* Basic page look */
* { box-sizing: border-box; }
/* scroll-padding keeps whatever we jump or Tab to clear of the fixed bar */
html { scroll-behavior: smooth; scroll-padding-top: 108px; }
body { margin: 0; background: var(--page); color: var(--text);
       font-size: 17px; line-height: 1.6;
       font-family: "Public Sans", system-ui, "Segoe UI", Roboto,
                    sans-serif; }
.page { padding: 0 var(--side) 96px; }
.answers { padding: 72px var(--side) 24px; }
.answers + .answers { padding-top: 0; }
h1, h2, h3 { line-height: 1.12; text-wrap: balance; }
h1, h2 { font-weight: 700; letter-spacing: -.025em; }
h3, strong, th { font-weight: 640; }
h2 { font-size: clamp(2rem, 4vw, 3rem); margin: 96px 0 32px; }
.answers > h2:first-child { margin-top: 0; }
h3 { font-size: 1.125rem; margin: 0; }
a { color: var(--accent); }
/* A clear outline for people who use the keyboard instead of a mouse */
:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
/* Hidden link that appears on the first Tab press */
.skip { position: absolute; left: 16px; top: -60px; z-index: 1200;
        padding: 10px 16px; background: #fff; color: var(--text); }
.skip:focus { top: 12px; }
/* The title panel: an inset, rounded panel of pine with topographic lines. The lines
   fade out in the middle, where the words sit (the texture is drawn by texture.js). */
header { --bg: var(--pine-deep); --surface: #164a40; --ink: var(--mist); --accent: var(--brass-light);
         margin: 12px; border-radius: 24px; overflow: hidden; text-align: center;
         color: var(--page); padding: 88px var(--side) 40px; }
h1 { font-size: clamp(2.6rem, 7vw, 5.5rem); line-height: 1; letter-spacing: -.035em;
     margin: 0 auto; max-width: 16ch;
     hyphens: auto; overflow-wrap: break-word; }  /* long words wrap with very large text */
header > p { max-width: 58ch; margin: 0 auto; font-size: 1.125rem; color: var(--mist); }
header > p + p { margin-top: 8px; }   /* a little space between the two intro paragraphs */
/* The author's name, under the title */
header > .byline { margin: 24px auto 12px; font-weight: 600; color: var(--brass-light); }
header a { color: var(--page); }
header :focus-visible { outline-color: var(--brass-light); }
/* The headline numbers: a rounded panel split in two, the numbers on the left and the
   same topographic texture, in light paper and pine, filling the right */
.verdict { --bg: #ece5d4; --surface: #e3dac5; --ink: #2c4a40; --accent: #b07d1c;
           margin: 24px var(--side) 0; border-radius: 24px; overflow: hidden; color: #14201c;
           padding: 48px; }
.stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 32px;
         max-width: 1000px; }
.stat { /* Share row heights, so the big numbers line up across all three */
        display: grid; grid-row: span 3; grid-template-rows: subgrid; }
.stat p { margin: 0; color: #3a463f; font-size: .9375rem; }
.stat strong { display: block; margin: 2px 0 4px; line-height: 1;
               font-size: clamp(2rem, 3.4vw, 3rem); font-weight: 700;
               letter-spacing: -.03em; color: #14201c;
               font-variant-numeric: tabular-nums; }
.stat span { color: #3a463f; font-size: .9375rem; }
/* Things marked as hidden must take up no space */
.chart[hidden], #report-status[hidden] { display: none; }
/* The Sector, monthly/daily, Region and Read values menus: 44px is tall enough
   for a finger */
#basis, #region, .sector-menu, .reader select {
  max-width: 100%; min-height: 44px; padding: 8px 10px; font: inherit;
  font-size: 1rem; color: var(--text); border: 1px solid var(--control);
  background: var(--card); border-radius: 4px;
}
/* Menus that belong to one chart, in a row between its title and the chart */
.controls { display: flex; flex-wrap: wrap; gap: 8px 24px; margin: 0 0 16px;
            color: var(--muted); font-size: .9375rem; }
.controls label { display: flex; flex-wrap: wrap; align-items: center;
                  gap: 6px 12px; min-width: 0; }
/* The Region menu, above the regional charts */
.region-filter { display: flex; flex-wrap: wrap; align-items: center;
                 gap: 6px 12px; margin: 0 0 12px; color: var(--muted); }
#region:disabled { background: var(--line); cursor: not-allowed; }
/* The Read values area under each chart */
.reader { margin-top: 12px; color: var(--muted); font-size: .9375rem; }
.reader label { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; }
/* The numbers it shows: name on the left, value on the right. The space
   above appears only when there is something to show */
.values:not(:empty) { margin-top: 8px; max-width: 34rem; color: var(--text); }
.values > div { display: flex; flex-wrap: wrap; justify-content: space-between;
  gap: 0 12px; border-bottom: 1px solid var(--line); padding: 4px 0; }
.values strong { font-variant-numeric: tabular-nums; }
/* Break very long words so they cannot stick out of a card */
.card, .reader, .values { overflow-wrap: anywhere; }
/* ...but never split a number such as 13,156 inside a table cell; the table scrolls instead */
.scroll td { overflow-wrap: normal; }
/* Make the View the numbers line easy to tap */
summary { min-height: 44px; }

/* Links to each section, under the headline numbers */
.jump { display: flex; flex-wrap: wrap; justify-content: center; gap: 0 28px; margin-top: 48px; }
.jump a { display: flex; align-items: center; min-height: 44px;
          font-weight: 600; text-underline-offset: 4px; }
.jump a:hover { color: var(--brass-light); }

/* Filter bar: stays at the top while scrolling */
.filters { position: sticky; top: 0; z-index: 1100; background: var(--card);
           border-top: 1px solid var(--line);
           border-bottom: 1px solid var(--line); }
.filters form { padding: 12px var(--side); display: flex; flex-wrap: wrap;
                gap: 8px 16px; align-items: end; }
.filters label { font-size: .875rem; color: var(--muted); }
.filters select, .filters button {
  display: block; min-height: 44px; padding: 8px 12px; max-width: 100%;
  font: inherit; font-size: 1rem;           /* below 1rem, iPhones zoom in */
  color: var(--text); background: var(--card);
  border: 1px solid var(--control); border-radius: 4px; cursor: pointer;
  transition: border-color .2s, background-color .2s; }
.filters select:hover { border-color: var(--accent); }
.filters select:disabled { color: var(--muted); background: var(--line);
                           cursor: not-allowed; }
.filters button { background: var(--accent); color: #fff; font-weight: 600;
                  padding: 8px 20px; border-color: var(--accent); }
.filters button:hover { background: var(--text);
                        border-color: var(--text); }
.page > .uses:first-child { margin: 24px 0 0; max-width: 100ch; }
/* Chart sections: two columns on wide screens, one on phones. Each is a question
   on the paper, with its chart printed on a white plate. */
.grid { display: grid; gap: 0 56px; grid-template-columns: 1fr 1fr; }
.card { padding: 40px 0 48px; border-top: 1px solid var(--line); }
.placeholder { background: var(--card); padding: 24px; border-radius: 4px; }
.grid .card { min-width: 0; }
/* The first card, and a last card left on its own, fill the whole row */
.grid .card:first-child,
.grid .card:last-child:nth-child(even) { grid-column: 1 / -1; }
.card h3 { margin-bottom: 12px; font-size: clamp(1.3rem, 2.2vw, 1.75rem); font-weight: 700;
           letter-spacing: -.02em; }
.card[hidden] { display: none; }
.uses[hidden] { display: none; }
.chart .nsewdrag { cursor: pointer !important; }  /* show it can be clicked */
.chart { overflow: hidden; background: var(--card); padding: 12px 8px 4px; }   /* the plate; a chart can never stick out of it */
.uses, .source { color: var(--muted); font-size: .875rem; margin: 4px 0 12px; }
.note { margin: 16px 0 8px; max-width: 75ch; }
.source { max-width: 85ch; }
.placeholder { border-style: dashed; text-align: center; padding: 40px 16px;
               overflow-wrap: anywhere; }
/* Fold-out number tables */
summary { cursor: pointer; font-size: .9375rem; color: var(--accent);
          padding: 10px 0; }
.scroll { max-height: 320px; overflow: auto; background: var(--card); }
table { border-collapse: collapse; font-size: .875rem; width: 100%;
        font-variant-numeric: tabular-nums; }
th, td { padding: 8px 12px; text-align: right;
         border-bottom: 1px solid var(--line); }
thead th { position: sticky; top: 0; background: var(--card);
           border-bottom: 2px solid var(--text); }
tbody th { text-align: left; white-space: nowrap; }
/* Keep the first column in view when a wide table is swiped sideways */
tbody th, thead th:first-child { position: sticky; left: 0;
                                 background: var(--card); }
thead th:first-child { z-index: 1; }
/* Tables that compare sources: text on the left, small print under values */
.compare-box { overflow-x: auto; margin: 12px 0; }
.compare { font-size: .9375rem; overflow-wrap: normal; }
.compare th, .compare td { position: static; vertical-align: top; padding: 8px 10px; }
.compare th:first-child { padding-left: 0; text-align: left; }
/* These tables do not scroll, so their headings wrap onto two lines on narrow screens */
.compare th { white-space: normal; }
.compare td:last-child, .compare th:last-child { padding-right: 0; }
.compare thead th { background: none; border-bottom-width: 1px; }
.compare tbody th { background: none; }   /* these tables sit on the paper, not on a plate */
.compare small { display: block; font-size: .8125rem; font-weight: 400;
                 color: var(--muted); }
@media (max-width: 480px) {                /* phones: narrower gaps */
  .compare th, .compare td { padding: 8px 5px; }
}
/* Findings: questions and answers on the paper */
.findings { list-style: none; margin: 0; padding: 0; }
.findings li { padding: 0 0 36px; }
/* Wide screens: two findings side by side. The first finding, total growth, runs
   across both columns in larger type, and so does an odd one out at the end. */
@media (min-width: 961px) {
  .findings { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 64px; }
  .findings li:first-child,
  .findings li:last-child:nth-child(even) { grid-column: 1 / -1; }
  .findings li:first-child { max-width: 62ch; }
  .findings li:first-child h3 { font-size: clamp(1.5rem, 2.6vw, 2rem); }
  .findings li:first-child p { font-size: 1.25rem; }
}
.findings h3 { font-size: 1.3125rem; color: var(--pine-deep); }
.findings p { margin: 8px 0 0; max-width: 72ch; }
/* Limitations and references */
.limits { padding-left: 20px; margin: 0; }
.limits li { margin-bottom: 12px; max-width: 75ch; }
.cite { text-decoration: none; white-space: nowrap; padding: 2px 1px; }
.cite:hover { text-decoration: underline; }
.refs { padding-left: 36px; font-size: .9375rem; margin: 0; }
.refs li { margin-bottom: 12px; padding: 4px; overflow-wrap: anywhere; }
.refs li:target { background: #f1e2bd; }    /* highlight the one clicked */
/* Tablets held upright, and smaller: one chart per row, at full width */
@media (max-width: 960px) {
  html { scroll-padding-top: 16px; }       /* the bar is not fixed here */
  .filters { position: static; }
  .filters form { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .filters label { min-width: 0; }
  .filters select { width: 100%; }
  .filters button { grid-column: 1 / -1; }
  .grid { grid-template-columns: 1fr; }
}
/* Phones turned sideways: there is no height to spare for a fixed bar */
@media (max-height: 520px) {
  html { scroll-padding-top: 16px; }
  .filters { position: static; }
}
/* Phones */
@media (max-width: 640px) {
  body { font-size: 16px; }
  header { margin: 8px; border-radius: 18px; padding-top: 48px; padding-bottom: 24px; }
  .verdict { margin-top: 16px; border-radius: 18px; padding: 28px 20px; }
  .stats { grid-template-columns: 1fr; gap: 20px; }
  .stat { display: block; }
  .answers { padding-top: 48px; }
  h2 { margin: 64px 0 20px; }
  .card { padding: 28px 0 32px; }
  /* Line up the menus on a chart: label on the left, menu filling the rest */
  .controls { display: block; }
  .controls label { display: grid; grid-template-columns: 4.5rem 1fr; gap: 0;
                    margin-bottom: 8px; }
  .controls select { width: 100%; min-width: 0; }
  .chart { margin: 0 -12px; padding: 12px 4px 4px; }   /* let charts use the full width */
  .filters label:nth-child(n+3) { grid-column: 1 / -1; }
  .filters form { grid-template-columns: repeat(2, minmax(0, 1fr));
                  gap: 12px; padding-top: 16px; padding-bottom: 16px; }
  th, td { padding: 8px; }
  .findings p { font-size: 1rem; }
  .refs { padding-left: 28px; }
}
/* On paper or as a PDF (Portable Document Format): only the content, with
   one chart under another. 680px is the printable width of an A4 page. The
   JS adds the "printing" class and redraws the charts at that width. */
body.printing .page, body.printing .answers { width: 680px; padding: 0; }
body.printing .grid { display: block; }
body.printing .card { margin-bottom: 12px; padding: 12px 16px; }
@page { size: A4; margin: 14mm; }
@media print {
  body, .card, header, .verdict { background: #fff !important; color: #000; }
  .ground > .gr-canvas { display: none; }   /* no texture on paper */
  header, .verdict { margin: 0; padding: 0; border-radius: 0; text-align: left; }
  h1, header > p { margin-left: 0; }
  header > p, header > .byline, .stat p, .stat span, .stat strong { color: #000; }
  body { font-size: 13px; line-height: 1.45; }
  .note, .source, .findings p, .refs, .uses { font-size: 12px; margin: 4px 0; }
  .findings li { padding: 10px 0; }
  .findings h3, .card h3 { font-size: 15px; }
  .refs li, .limits li { margin-bottom: 4px; padding: 0; }
  .page > p { break-after: avoid; }         /* keep with the chart below */
  header, .answers, .page { padding: 0; }
  h1 { font-size: 2rem; }
  h2 { margin: 16px 0 10px; padding-top: 8px; font-size: 1.4rem;
       break-after: avoid; }
  /* Keep the top short, so all five findings fit on page one */
  h1 { margin-bottom: 6px; }
  header > p { max-width: none; font-size: 13px; }
  header > .byline { margin-bottom: 6px; }
  .stats { margin-top: 12px; grid-template-columns: repeat(3, 1fr); }
  .stat strong { font-size: 1.5rem; }
  .filters, .jump, .skip, .controls, .region-filter, .reader,
  .page > .uses:first-child, details:not([open]) { display: none; }
  .answers + .answers { break-before: page; }   /* sources start on page two */
  .findings { display: block; }
  .findings li, .card, .refs li, .limits li { break-inside: avoid; }
  .scroll { max-height: none; overflow: visible; }
}
/* Respect people who ask their device for less movement */
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  * { transition: none !important; }
}
</style>
<!-- The whole Plotly library is pasted here so the page works offline. -->
<script>@@PLOTLY@@</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header class="ground" data-ground="topo" data-quiet="center" data-seed="7">
  <h1>Malaysia's electricity, 2018-2024</h1>
  <p class="byline">By Hasif Hammani Mohd Alizam</p>
  <p>Electricity demand, supply and regional generating capacity in Malaysia, from official
  sources. MKWh means millions
  of kilowatt-hours, the same size as a gigawatt-hour (GWh).</p>
  <p>2018-2024 covers seven full years shared by the national and regional
  datasets. The monthly electricity files extend to @@SOURCE_END@@, but the annual
  energy and regional comparisons in this study end in 2024.</p>
  <!-- Links that jump to each part of this long page -->
  <nav class="jump" aria-label="Sections">
    <a href="#findings">Findings</a>
    <a href="#sources">Source disagreements</a>
    <a href="#charts">National charts</a>
    <a href="#regional">Regional charts</a>
    <a href="#limitations">Limitations</a>
    <a href="#references">References</a>
  </nav>
</header>
<!-- The three headline numbers, on a split panel: numbers on the left, texture on the right -->
<section class="verdict ground" data-ground="topo" data-quiet="left" data-quiet-phone="top" data-seed="11"
         aria-label="Headline numbers">
  <div class="stats">@@HEADLINES@@</div>
</section>
<main id="main">
<!-- The answers come first. They sit above the year menus because they always
     cover the whole period, whatever years are chosen. -->
<section class="answers">
  <h2 id="findings">Findings</h2>
  <ol class="findings">@@FINDINGS@@</ol>
</section>
<section class="answers">
  <h2 id="sources">Where the official sources disagree</h2>
  <p class="uses">Four places where the published figures do not match, what this page uses, and why.</p>
  <div class="grid">@@DISAGREEMENTS@@</div>
</section>
<nav class="filters" aria-label="Filters">
  <form id="filters">
    <label>From year<select id="from">@@FROM@@</select></label>
    <label>To year<select id="to">@@TO@@</select></label>
    <button type="button" id="reset-button">Reset</button>
  </form>
</nav>
<div class="page">
  <p class="uses">The years change every chart. Headline numbers, findings, notes and tables always
  cover 2018-2024. Click any point or bar to see its period and value.</p>
  <h2 id="charts">Demand, supply and energy use</h2>
  <div class="grid">@@CARDS@@</div>
  <h2 id="regional">Regional capacity</h2>
  <!-- This menu sits here because it only changes the charts below it.
       form="filters" still makes it part of the filter form, so the Reset
       button at the top clears it too. -->
  <label class="region-filter">Region
    <select id="region" form="filters" @@REGION_OFF@@>@@REGIONS@@</select></label>
  <p class="uses">The capacity definition changed in 2023. A change across that boundary
  can reflect how capacity was counted. Compare reserve margins within the same series.</p>
  @@REGION_PANEL@@
  <h2 id="limitations">Limitations</h2>
  <ul class="limits">
    <li>DOSM's monthly data has only two using sectors. Industry cannot be
        separated from shops and offices.@@CITE_USE@@</li>
    <li>Total consumption here excludes exports and losses.
        DOSM's own total includes them and equals total
        supply.@@CITE_BOTH@@</li>
    <li>Private generation more than doubles in January 2023, and recorded losses
        step down at about the same time, so read growth across 2023 with
        care.@@CITE_BOTH@@</li>
    <li>DOSM marks its latest six months as provisional. In the file used here
        those are in @@PROVISIONAL_YEARS@@, so they are outside this page, but any year can
        still be revised.@@CITE_BOTH@@</li>
    <li>Annual energy data comes from a different series (the National Energy
        Balance), so its electricity figures do not match the monthly
        ones.@@CITE_ENERGY@@</li>
    <li>In 2019, 2021 and 2022, the annual sector total exceeds the commodity
        total by 1 ktoe. In 2024, the fuel components sum to 2 ktoe below the
        published total. The charts retain the source values.@@CITE_ENERGY@@</li>
    <li>Regional figures were typed in by hand from published reports and
        archived web pages. The source changes between 2022 and 2023.</li>
    <li>Official sources disagree on reserve margin, most of all for Sabah in
        2023, with 31% on the dashboard but 10% in the annual report. Both are
        shown above.@@CITE_SABAH@@</li>
  </ul>
<h2 id="references">References</h2>
  <p class="uses">The numbers in square brackets on this page point to this
  list. All sources were checked on @@ACCESSED@@. Opening a link needs
  internet.</p>
  <ol class="refs">@@REFERENCES@@</ol>
  <!-- How this page was made. The same sentence ends the README. -->
  <p class="note">I built this project with help from AI coding tools. Every number here comes from
  the code in this folder or from a source in the data card, and I checked the results myself.</p>
</div>
</main>
<script>
// ----- The charts, written here by Python as JSON -----
const FIGS = @@FIGS@@;

// Short way to find an element on the page by its id.
const el = id => document.getElementById(id);

// The year is the first four characters: "2020-04-01" or 2020 gives 2020.
const yearOf = x => Number(String(x).slice(0, 4));

// Work out the visible x range for each kind of chart.
function xRange(axis, from, to) {
  if (axis === "date") return [from + "-01-01", to + "-12-31"];
  if (axis === "year") return [from - 0.5, to + 0.5];   // half a bar each side
  if (axis === "area" && from < to) return [from - 0.1, to + 0.1];
  if (axis === "area") return [from - 1, to + 1];       // one year: one bar
  return null;                                          // months: show all 12
}

// Average of each calendar month, using only the chosen years.
function monthAverages(meta, from, to, daily) {
  // Twelve running totals and twelve counters, all starting at zero.
  const sums = Array(12).fill(0), counts = Array(12).fill(0);
  meta.rawX.forEach((date, i) => {
    if (yearOf(date) < from || yearOf(date) > to) return; // skip this year
    const month = Number(date.slice(5, 7)) - 1;           // January is 0
    // "daily ? A : B" means: if daily is true use A, otherwise use B. So this
    // divides by the days in that month, or by 1 for a plain monthly total.
    sums[month] += meta.rawY[i] / (daily ? meta.rawDays[i] : 1);                          // add the value
    counts[month] += 1;                                   // count the year
  });
  return sums.map((sum, m) => sum / counts[m]);           // the averages
}

// Leave exactly enough room above the plot for the legend, however many lines
// it needs, and make the chart taller by the same amount.
function fitLegend(box, baseHeight) {
  const legend = box.querySelector(".legend");
  if (!legend) return;                             // nothing to make room for
  const room = Math.ceil(legend.getBoundingClientRect().height) + 12;
  const height = baseHeight + Math.max(0, room - 32);  // 32 = a one-line legend
  box.style.height = height + "px";
  Plotly.relayout(box, { "margin.t": room, height: height });
}

// Keep exact period values accessible without requiring pointer precision.
// Intl is the browser's built-in formatter. This one writes "Apr 2020".
// UTC (Coordinated Universal Time) stops time zones changing the month.
// "en-US" writes September as Sep, matching the tables; "en-GB" writes Sept.
const periodDate = new Intl.DateTimeFormat("en-US", {
  month: "short", year: "numeric", timeZone: "UTC"
});
// Two number styles: up to 1 decimal for MKWh, up to 3 for other units.
const energyFormat = new Intl.NumberFormat("en-GB", {maximumFractionDigits: 1});
const numberFormat = new Intl.NumberFormat("en-GB", {maximumFractionDigits: 3});
// Name of a period for the menu. Ten characters means a full date such as
// 2020-04-01; anything else is already a year or a month name.
function periodName(x) {
  return String(x).length === 10 ? periodDate.format(new Date(x)) : String(x);
}

// The unit for a chart's values, trying each rule from top to bottom.
function unitFor(id, daily) {
  return id === "share" || id.startsWith("margin") ? "%"
    : id.startsWith("region_") ? " MW"
    : id === "sector" || id === "fuel" ? " ktoe"
    : id === "season" && daily ? " MKWh/day" : " MKWh";
}
// A value with its unit. A missing value shows "No data" and never a zero.
function amountText(value, unit) {
  if (!Number.isFinite(value)) return "No data";
  return (unit.startsWith(" MKWh") ? energyFormat : numberFormat).format(value) + unit;
}
// The label for one point: its series, then its x value, then its y value.
function pointText(trace, i, unit, names = trace.name) {
  return "<b>" + names + "</b><br>" + periodName(trace.x[i]) + "<br>"
         + amountText(trace.y[i], unit);
}

// Zoom the side axis in on the data, for line charts only. A bar's length IS
// its value, so charts with bars must always start at zero.
function zoomAxis(layout, traces) {
  const values = traces.filter(t => t.visible).flatMap(t => t.y).filter(Number.isFinite);
  const low = Math.min(...values), high = Math.max(...values);
  // Pick a round step that gives about eight gridlines.
  const step = [50, 100, 200, 500, 1000, 2000, 5000].find(s => s >= (high - low) / 8) || 10000;
  const pad = (high - low) * 0.03;                 // a little room at each end
  const start = Math.max(0, Math.floor((low - pad) / step) * step);
  const end = Math.ceil((high + pad) / step) * step;
  Object.assign(layout.yaxis, { range: [start, end], autorange: false, dtick: step });
  return start;                                    // where the axis begins
}

// Take the clicked label off a chart, leaving the chart's own labels.
function clearPin(box) {
  if (!box.pinned) return;
  box.pinned = null;
  Plotly.relayout(box, { annotations: box.ownLabels });
}
// On the stacked area chart, find which coloured band was clicked. Returns the
// band's position in "traces", or -1 for a click above all the bands.
function clickedBand(box, event, traces, point) {
  const nearest = point.curveNumber;               // the closest dot
  if (!event.event || !traces[nearest].stackgroup || traces[nearest].type === "bar") {
    return nearest;                                // not an area chart
  }
  // How far down the chart the click was, in pixels.
  const plotTop = box.querySelector(".nsewdrag").getBoundingClientRect().top;
  const clickY = event.event.clientY - plotTop;
  let under = 0, found = -1;
  for (let c = 0; c < traces.length; c++) {
    if (traces[c].visible !== true) continue;
    const value = traces[c].y[point.pointNumber] || 0;
    const bottom = point.yaxis.d2p(under), top = point.yaxis.d2p(under + value);
    // Some bands are too thin to hit, so a click on their dot is enough.
    if (c === nearest && bottom - top < 8 && Math.abs(clickY - top) < 5) return c;
    if (clickY <= bottom && clickY >= top - 5) found = found < 0 || clickY >= top ? c : found;
    under += value;
  }
  return found;
}
// Pin a label to the clicked point. Clicking the same point again removes it.
function pinPoint(box, event, traces, layout, unit) {
  const point = event.points && event.points[0];
  if (!point) return;                              // nothing was hit
  const band = clickedBand(box, event, traces, point);
  const trace = traces[band];
  if (!trace) return;                              // outside every band
  const i = point.pointNumber, key = band + ":" + i;
  if (!Number.isFinite(trace.y[i])) return;        // no value to show
  if (box.pinned === key) return clearPin(box);

  // Find where the point really is on the chart.
  const isBar = trace.type === "bar";
  const shown = traces.filter(t => t.visible === true);
  const place = shown.indexOf(trace);
  let x = trace.x[i], y = trace.y[i];
  if (layout.barmode === "stack") {
    // Stacked: start from the total of everything underneath. Then point to
    // the middle of a bar's segment, or to the top edge of an area.
    const under = shown.slice(0, place).reduce((sum, t) => sum + (t.y[i] || 0), 0);
    y = under + (isBar ? trace.y[i] / 2 : trace.y[i]);
  } else if (isBar) {
    // Side by side: move from the middle of the year to this bar. Bars fill
    // 0.7 of each year, shared equally between them.
    x += (place - (shown.length - 1) / 2) * (0.7 / shown.length);
  }

  // Lines can meet at exactly the same spot, where only the top one can be
  // clicked. Name every series that has this same value.
  const names = isBar || trace.stackgroup ? trace.name
    : shown.filter(t => t.y[i] === trace.y[i]).map(t => t.name).join(" and ");

  // Keep the label inside the chart: below high points, and leaning inwards
  // near the left and right edges.
  const range = point.yaxis && point.yaxis.range;
  const high = range ? (y - range[0]) / (range[1] - range[0]) > 0.6 : false;
  const across = trace.x.length > 1 ? i / (trace.x.length - 1) : 0.5;
  box.pinned = key;
  Plotly.relayout(box, { annotations: [...box.ownLabels, {
    x: x, y: y, text: pointText(trace, i, unit, names), align: "left",
    showarrow: true, arrowhead: 6, arrowwidth: 1.5, arrowcolor: "#1c2421",
    ax: 0, ay: high ? 48 : -48,
    xanchor: across < 0.25 ? "left" : across > 0.75 ? "right" : "center",
    bgcolor: "#1c2421", borderpad: 7, font: { color: "#ffffff", size: 12 }
  }] });
  Plotly.Fx.unhover(box);                          // the pinned label replaces it
}

// Fill one chart's Read values menu and show the numbers for the chosen
// period. Returns a function to run when someone taps the chart.
function prepareReader(id, traces, daily) {
  const select = el("period-" + id);           // the drop-down menu
  const result = el("values-" + id);           // where the numbers go
  const shown = traces.filter(t => t.visible === true);  // only lines the filters allow
  const periods = shown[0].x;                  // every month or year on the chart
  const previous = select.value;               // remember the current choice
  // Empty the menu, then add the prompt and one option for each period.
  select.textContent = "";
  select.add(new Option("Select period", ""));
  for (const x of periods) select.add(new Option(periodName(x), String(x)));
  // Show the numbers for one period.
  function show(key) {
    // Find the period's position in the list; -1 means it is not there.
    const i = periods.findIndex(x => String(x) === key);
    // Not there (for example, filtered out)? Go back to the prompt.
    select.value = i < 0 ? "" : key;
    result.textContent = "";                   // clear the old numbers
    if (i < 0) return;                         // nothing chosen: stop here
    const unit = unitFor(id, daily);
    // Add one line of results: a name and its value.
    function row(label, value) {
      // Create the pieces of HTML. textContent adds plain text safely.
      const line = document.createElement("div");
      const name = document.createElement("span");
      const amount = document.createElement("strong");
      name.textContent = label;
      amount.textContent = amountText(value, unit);
      // Put name and value in the line, and the line on the page.
      line.append(name, amount);
      result.append(line);
    }
    // One line for every series on the chart.
    for (const t of shown) row(t.name, t.y[i]);
    // With both electricity sectors showing, add their total as well.
    if ((id === "monthly" || id === "season") && shown.length === 2) {
      row("Both sectors", shown[0].y[i] + shown[1].y[i]);
    }
  }
  // Run show() whenever the menu changes.
  select.onchange = () => show(select.value);
  // After a filter change, keep showing the same period if it still exists.
  show(previous);
  // This part runs when someone taps or clicks a point on the chart.
  return event => {
    const point = event.points && event.points[0];  // the first point tapped
    if (!point) return;                        // nothing was hit
    // Find the period for that point. Prefer the original list of periods,
    // because Plotly may write its own x value differently.
    const source = point.data && point.data.x;
    const x = source && source[point.pointNumber] != null ? source[point.pointNumber] : point.x;
    // Keep only the date part (10 characters) and show its numbers.
    show(String(x).slice(0, 10));
  };
}
// Connect taps on a chart to its reader. The old connection is removed
// first, or every redraw would add another one.
function bindReader(box, onPoint) {
  if (box.readPoint) box.removeListener("plotly_click", box.readPoint);
  box.readPoint = onPoint;
  box.on("plotly_click", onPoint);
  // Hiding a series with the legend moves stacked points, so drop the label.
  if (!box.watched) box.on("plotly_restyle", () => clearPin(box));
  box.watched = true;
}

// Redraw every chart using the current filter choices.
function draw() {
  let from = Number(el("from").value), to = Number(el("to").value);
  if (from > to) {                          // wrong way round? swap them
    [from, to] = [to, from];
    el("from").value = from;
    el("to").value = to;
  }
  const daily = el("basis").value === "daily";   // true when Daily use is chosen
  const region = el("region").value;

  // Hide regional cards that do not cover the chosen region. A card that
  // covers several regions lists them with "|" between the names.
  document.querySelectorAll("[data-region]").forEach(box => {
    const covers = box.dataset.region.split("|");
    box.hidden = region !== "all" && !covers.includes(region);
  });

  for (const [id, fig] of Object.entries(FIGS)) {
    const box = el("chart-" + id);                 // where this chart goes
    if (box.parentElement.closest("[hidden]")) continue;         // hidden: nothing to draw
    // Charts split by sector have their own Sector menu; others show it all.
    const hasMenu = fig.data.some(t => t.meta && t.meta.sector);
    const sector = hasMenu ? el("sector-" + id).value : "all";
    const traces = fig.data.map(original => {
      const t = { ...original };                   // copy; keep the original
      const meta = t.meta || {};
      // Show a trace only if it matches the sector and region filters.
      const sectorOk = sector === "all" || !meta.sector
                       || meta.sector === sector;
      const regionOk = region === "all" || !meta.region
                       || meta.region === region;
      t.visible = sectorOk && regionOk;
      if (meta.rawX) {                             // the seasonality chart
        // Work out the twelve averages again for the chosen years and basis.
        t.y = monthAverages(meta, from, to, daily);
        t.hovertemplate = daily ? "%{y:,.1f} MKWh/day" : "%{y:,.0f} MKWh";
      } else {                                     // keep the chosen years
        const keep = original.x.map(x => yearOf(x) >= from && yearOf(x) <= to);
        t.x = original.x.filter((_, i) => keep[i]);
        t.y = original.y.filter((_, i) => keep[i]);
        if (Array.isArray(t.text)) t.text = t.text.filter((_, i) => keep[i]);
      }
      // An area needs two or more years, so show one year as a stacked bar.
      if (fig.layout.meta.axis === "area" && from === to) t.type = "bar";
      return t;
    });
    // The annual reports have no 2024 figure for Sabah, so explain that.
    if (id === "margin_reports") {
      const status = el("report-status");
      // True when the chosen years and region include that missing figure.
      const missing = to === 2024 && (region === "all" || region === "Sabah");
      status.hidden = !missing;
      status.textContent = missing
        ? "Sabah has no 2024 reserve margin in the annual report data used here. The separate Energy Commission dashboard reports 27%."
        : "";
      // If no visible line has a number, hide the chart and its reader too.
      box.hidden = !traces.some(t => t.visible && t.y.some(Number.isFinite));
      el("reader-" + id).hidden = box.hidden;
      if (box.hidden) continue;                // go to the next chart
    }
    const layout = JSON.parse(JSON.stringify(fig.layout));  // a separate copy
    // Change the axis title to match, for the eye and for screen readers.
    if (id === "season") {
      layout.yaxis.title.text = daily ? "Daily use (MKWh/day)" : "Average consumption (MKWh)";
      box.setAttribute("aria-label", layout.yaxis.title.text + " by calendar month");
    }
    // Charts that use capacity figures, whose definition changed in 2023.
    if (id === "margin" || id.startsWith("region_")) {
      // Do the chosen years include both sides of the change?
      const across = from < 2023 && to >= 2023;
      // Write one of three messages above the chart.
      el("basis-" + id).textContent = across
        ? "Dashed line marks the change from available capacity through 2022 to installed capacity from 2023."
        : (to < 2023 ? "Available capacity - National Energy Balance" : "Installed capacity - Energy Commission dashboard");
      // Add a dashed line between 2022 and 2023. "...(A || [])" copies any
      // shapes already there, or starts with none.
      if (across) {
        layout.shapes = [...(layout.shapes || []), {
          type: "line", xref: "x", x0: 2022.5, x1: 2022.5,
          yref: "paper", y0: 0, y1: 1, line: {color: "#775814", width: 2, dash: "dash"}
        }];
      }
    }
    if (layout.meta.axis === "area") layout.barmode = "stack";
    const range = xRange(layout.meta.axis, from, to);
    if (range) layout.xaxis.range = range;
    // Whole years only on yearly charts, so no "2018.5" labels appear.
    if (["year", "area"].includes(layout.meta.axis)) layout.xaxis.dtick = 1;
    layout.showlegend = true;                      // also for a single line
    if (box.clientWidth < 480) {                   // a phone-sized chart
      layout.height = Math.min(layout.height, 420);  // not too tall
      layout.font.size = 12;                       // slightly smaller text
      layout.margin.l = layout.margin.r = 4;       // thinner side margins
      layout.yaxis.title.standoff = 6;             // title closer to numbers
    }
    // Very narrow charts: give the labels more room.
    if (box.clientWidth < 420) {
      if (layout.meta.axis === "month") layout.xaxis.tickangle = -55;  // slant the months
      if (layout.meta.axis === "date") layout.xaxis.nticks = 4;  // about four dates
      // Six or more years: label every second year, and always the last one.
      // "i % 2 === 0" is true for positions 0, 2, 4 and so on.
      if (to - from >= 5 && ["area", "year"].includes(layout.meta.axis)) {
        layout.xaxis.tickmode = "array";
        layout.xaxis.tickvals = traces[0].x.filter((x,i) => i % 2 === 0 || x === to);
      }
      // The share bars are too thin for percentages, so hide those labels.
      if (id === "share" && to - from > 4) traces.forEach(t => t.textposition = "none");
    }
    // Zoom in on single-unit line charts. With both sectors on the monthly
    // chart, keep zero: one is about three times the other, and cutting the
    // axis would hide that.
    if (id === "supply" || id === "monthly") {
      const zoom = id === "supply" || sector !== "all";
      const start = zoom ? zoomAxis(layout, traces) : 0;
      el("zoom-" + id).hidden = start === 0;
      el("zoom-" + id).textContent = "Zoomed in: the side axis starts at "
        + numberFormat.format(start) + " MKWh, not zero.";
    }
    // Pointing at a point shows the same label that clicking it will pin.
    const unit = unitFor(id, daily);
    layout.hovermode = "closest";
    layout.hoverdistance = 40;                     // how near counts, in pixels
    layout.hoverlabel = { bgcolor: "#1c2421", bordercolor: "#1c2421", align: "left",
                          font: { color: "#ffffff", size: 12 } };
    for (const t of traces) {
      t.hovertemplate = null;
      t.hoverinfo = "text";
      t.hovertext = t.x.map((_, i) => pointText(t, i, unit));
    }
    // On the stacked area chart, a click anywhere in a band picks the nearest
    // year. Floating labels only know the dots, so they are off there.
    if (layout.meta.axis === "area" && from < to) {
      layout.hoverdistance = -1;                   // -1 means any distance
      for (const t of traces) t.hoverinfo = "none";
    }
    // Keep click events but avoid floating labels covering small touch displays.
    if (box.clientWidth < 480 || matchMedia("(hover: none)").matches) {
      // There is no pointer to hover with, so only a tap shows the label.
      for (const t of traces) t.hoverinfo = "none";
    }
    // The reader lists all filter-selected series, independent of legend toggles.
    const read = prepareReader(id, traces, daily);
    // A click does two things: pins the label, and fills in Read values.
    const onPoint = event => {
      pinPoint(box, event, traces, layout, unit);
      read(event);
    };
    box.pinned = null;                             // a redraw starts clean
    box.ownLabels = layout.annotations || [];      // such as the MCO label
    // On paper, use shorter charts so that two fit on each page.
    // The national charts have longer side labels, so they need more height.
    if (document.body.classList.contains("printing")) {
      layout.height = fig.data.some(t => t.name === "Peak demand") || id.startsWith("margin") ? 250 : 300;
      layout.font.size = 11;
    }
    layout.width = box.clientWidth;                // exactly fill the card
    box.style.height = layout.height + "px";       // reserve the space now
    Plotly.react(box, traces, layout, { displayModeBar: false })
      .then(() => {
        // Once the chart is drawn, connect taps and make room for the legend.
        bindReader(box, onPoint);
        fitLegend(box, layout.height);
      });
  }
}

// Redraw when the page gets wider or narrower, for example when a phone is
// turned. Height changes are ignored: phones cause them while scrolling.
let lastWidth = el("main").clientWidth, waiting;
// Called whenever the page changes size.
function redrawOnWidthChange() {
  const width = el("main").clientWidth;
  if (width === lastWidth) return;                 // only the height changed
  lastWidth = width;
  clearTimeout(waiting);                           // wait until it settles
  waiting = setTimeout(draw, 150);
}
// ResizeObserver reports size changes. Very old browsers do not have it,
// so they use the window's own resize event.
if (typeof ResizeObserver === "function") {
  new ResizeObserver(redrawOnWidthChange).observe(el("main"));
} else {
  window.addEventListener("resize", redrawOnWidthChange);
}

// Keep the two years in order without undoing what was just picked: a start
// year after the end moves the end up to match, and the other way round.
el("from").addEventListener("change", () => {
  if (Number(el("from").value) > Number(el("to").value)) el("to").value = el("from").value;
});
el("to").addEventListener("change", () => {
  if (Number(el("to").value) < Number(el("from").value)) el("from").value = el("to").value;
});

// Redraw when any filter changes; the button puts everything back.
el("filters").addEventListener("change", draw);
// These menus sit outside the filter bar, so they need their own listeners.
document.querySelectorAll(".sector-menu").forEach(menu => menu.addEventListener("change", draw));
el("basis").addEventListener("change", draw);
el("region").addEventListener("change", draw);
// (The button must not be called "reset", or it would hide the form's own
// built-in reset() command.)
el("reset-button").addEventListener("click", () => {
  el("filters").reset();
  // Clear every Read values menu as well.
  document.querySelectorAll(".reader select").forEach(s => s.value = "");
  draw();
});
// Pressing the Escape key closes any label, pinned or floating.
document.addEventListener("keydown", event => {
  if (event.key !== "Escape") return;
  document.querySelectorAll(".chart.js-plotly-plot").forEach(box => {
    clearPin(box);
    Plotly.Fx.unhover(box);
  });
});
// Printing: redraw the charts to fit the paper, then put them back afterwards.
addEventListener("beforeprint", () => {
  document.body.classList.add("printing");
  draw();
});
addEventListener("afterprint", () => {
  document.body.classList.remove("printing");
  draw();
});
// First drawing. Wait for the font, so Plotly measures the labels correctly.
document.fonts.load("13px 'Public Sans'").finally(draw);
</script>
<script>@@TEXTURE_JS@@</script>
</body>
</html>
"""

# ------------------------------------------------------- 9. FILL IN AND SAVE
def font_css():
    """CSS that loads the font from text stored inside the page itself."""
    # Public Sans is one variable font file that holds every weight, from thin to black
    data = base64.b64encode((FONTS / "public-sans.woff2").read_bytes()).decode()
    return ("@font-face { font-family: 'Public Sans'; font-display: swap; "
            "font-weight: 100 900; "
            f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}")


# Turn every chart into one long piece of JSON text for the page.
figs_json = json.dumps({k: json.loads(f.to_json()) for k, f in figs.items()})
figs_json = figs_json.replace("</", "<\\/")        # keeps the script tag safe
entered = [r for r in REGIONS if r in set(regional["region"])]  # with data
replacements = {                                   # placeholder -> content
    "@@HEADLINES@@": HEADLINES,
    "@@FROM@@": options([(y, y) for y in YEARS], FIRST),
    "@@TO@@": options([(y, y) for y in YEARS], LAST),
    "@@REGIONS@@": options([("all", "All regions" if entered
                             else "No regional data yet"),
                            *[(r, r) for r in entered]]),
    "@@REGION_OFF@@": "" if entered else "disabled",  # grey out if no data
    "@@FONTS@@": font_css(),
    # The topographic background texture, shared by all three projects
    "@@TEXTURE_CSS@@": (TEXTURE / "texture.css").read_text(encoding="utf-8"),
    "@@TEXTURE_JS@@": (TEXTURE / "texture.js").read_text(encoding="utf-8").replace("</", "<\\/"),
    "@@CARDS@@": CARDS,
    "@@REGION_PANEL@@": region_panel(),
    "@@FINDINGS@@": FINDINGS_HTML,
    "@@DISAGREEMENTS@@": disagreements_panel(),
    "@@SOURCE_END@@": SOURCE_END,
    "@@PROVISIONAL_YEARS@@": PROVISIONAL_YEARS,
    "@@REFERENCES@@": REFERENCES_HTML,
    "@@ACCESSED@@": ACCESSED,
    # These swap the citation markers typed in the limitations list.
    "@@CITE_USE@@": cite("use"),
    "@@CITE_BOTH@@": cite("use", "supply"),
    "@@CITE_ENERGY@@": cite("fuel", "sector"),
    "@@CITE_SABAH@@": cite("dash2023", "ar2023"),
    "@@FIGS@@": figs_json,
    "@@PLOTLY@@": get_plotlyjs(),                  # last: it is very large
}
page = PAGE                                    # start from the template
for marker, content in replacements.items():       # swap each placeholder
    page = page.replace(marker, content)
OUTPUT.parent.mkdir(exist_ok=True)                 # make output/ if missing
OUTPUT.write_text(page, encoding="utf-8")          # save the finished page

# Also print the findings, so they can be checked without opening the page.
print(f"Saved {OUTPUT} ({OUTPUT.stat().st_size / 1e6:.1f} MB)\n")
for number, (question, answer, _) in enumerate(FINDINGS, start=1):
    print(f"{number}. {question}\n   {answer}\n")
