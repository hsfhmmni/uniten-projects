"""
test_data.py  -  STEP 4 of 4: check the data foundation and the page.

Run from the 01-energy-dashboard folder with:   python tests/test_data.py

Each test stops with an error if something is wrong.
"""

import re                              # finds patterns in text
import sys                             # lets us point Python at the src folder
from pathlib import Path               # handles folder paths

ROOT = Path(__file__).resolve().parent.parent      # 01-energy-dashboard folder
sys.path.insert(0, str(ROOT / "src"))              # so src/ files can be found

import pandas as pd                    # tables

import disagreements                   # step 2
import load_clean as lc                # step 1
import refresh                         # the monthly refresh

PAGE = (ROOT / "output" / "dashboard.html").read_text(encoding="utf-8")


def test_raw_files_are_untouched():
    """Each DOSM file must be exactly the one recorded in downloads.csv."""
    for name in lc.DATASETS:
        lc.check_fingerprint(name)                 # stops if it is different


def test_clean_matches_raw():
    """Every clean DOSM figure must equal the figure DOSM published."""
    for name, info in lc.DATASETS.items():
        raw = refresh.study_rows(pd.read_parquet(lc.RAW / f"{name}.parquet"), info)
        clean = pd.read_csv(lc.CLEAN / f"{name}.csv")
        assert sorted(raw.tolist()) == sorted(clean["value"].tolist()), name


def test_tables_are_up_to_date():
    """Making the tables again must give exactly the saved tables."""
    for make in (disagreements.sabah_margins, disagreements.neb2022_margins,
                 disagreements.peak_2024, disagreements.january_2023):
        saved = (lc.TABLES / f"{make.__name__}.csv").read_text(encoding="utf-8")
        assert make().to_csv(index=False, lineterminator="\n") == saved, make.__name__


def test_page_shows_the_tables():
    """Every compared value must be inside the new section of the page."""
    start = PAGE.index('id="sources"')
    section = PAGE[start:PAGE.index("</main>", start)]
    section = section[:section.index('class="filters"')]
    text = re.sub(r"<[^>]+>", " ", section)        # remove the HTML tags
    values = []                                    # what we expect to see
    for _, row in disagreements.sabah_margins().iterrows():
        values.append(f"{row['main_pct']:g}%")
        if pd.notna(row["annual_report_pct"]):
            values += [f"{row['annual_report_pct']:g}%", f"{row['gap_points']:.1f}"]
    for _, row in disagreements.neb2022_margins().iterrows():
        values += [f"{row[c]:g}%" for c in ("text_pct", "table_pct", "formula_pct")]
    values += [f"{v:,.0f}" for v in disagreements.peak_2024()["value"]]
    for _, row in disagreements.january_2023().iterrows():
        style = "{:.1f}%" if row["unit"] == "%" else "{:,.0f} MKWh"
        values += [style.format(row["before"]), style.format(row["after"])]
    for value in values:
        assert value in text, f"{value} is not on the page"


def test_data_card_is_complete():
    """DATA_CARD.md must describe every clean file, with the right size."""
    card = (ROOT / "DATA_CARD.md").read_text(encoding="utf-8")
    for _, row in pd.read_csv(lc.TABLES / "data_check.csv").iterrows():
        line = f"| `{row['file']}` | {row['rows']} | {row['first']} to {row['last']} |"
        assert line in card, f"DATA_CARD.md should contain: {line}"


def test_refresh_notices_a_revision():
    """Change, remove or add one old figure: the refresh must notice each one."""
    name = "electricity_consumption"
    info = lc.DATASETS[name]
    old = pd.read_parquet(lc.RAW / f"{name}.parquet")
    year = pd.to_datetime(old["date"]).dt.year
    assert refresh.find_revisions(old, old.copy(), info).empty
    inside = old.index[year == 2020][0]            # a row inside 2018-2024
    changed = old.copy()
    changed.loc[inside, info["value_col"]] = 1
    assert len(refresh.find_revisions(old, changed, info)) == 1
    assert len(refresh.find_revisions(old, old.drop(inside), info)) == 1
    assert len(refresh.find_revisions(old.drop(inside), old, info)) == 1
    # A change AFTER 2024 is normal, because new months arrive all the time.
    later = old.copy()
    later.loc[old.index[year == 2026][0], info["value_col"]] = 1
    assert refresh.find_revisions(old, later, info).empty


def test_refresh_protects_typed_files():
    """Every hand-typed file must be on the refresh's do-not-touch list."""
    expected = {"st_regional.csv", "st_regional_sources.csv",
                "st_annual_report_margins.csv", "source_disagreements.csv"}
    assert set(refresh.hand_typed()) == expected


if __name__ == "__main__":             # true only when this file is run directly
    for test_name, test in list(globals().items()):
        if test_name.startswith("test_"):          # run every function above
            test()
            print(f"passed: {test_name}", flush=True)
