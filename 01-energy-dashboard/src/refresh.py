"""
refresh.py  -  OPTIONAL: fetch the newest DOSM files and rebuild the page.

Run from the 01-energy-dashboard folder with:   python src/refresh.py

GitHub runs this once a month (see .github/workflows/monthly-refresh.yml).

THE RULES
  1. Only the four DOSM files can be replaced. The regional figures were typed
     by hand, so this program never writes to them, and checks that it did not.
  2. If DOSM has revised any figure for 2018-2024, STOP. The findings, the
     write-ups and project 2 all depend on those figures, so a person must look.
  3. If anything goes wrong, put every old file back and end with an error.

Words used in this file
  DOSM    = Department of Statistics Malaysia
  Parquet = a compressed table format
"""

import io                          # lets pandas read a file held in memory
import subprocess                  # runs our other programs
import sys                         # stops the program with a message
import urllib.request              # downloads files

import pandas as pd                # tables

import load_clean as lc            # step 1: its folders, settings and checks

# The programs to run after new files arrive, in order.
STEPS = ["src/load_clean.py", "src/disagreements.py", "src/build_dashboard.py",
         "tests/test_data.py"]
# Checks that project 2 still matches this data.
PROJECT_2 = lc.ROOT.parent / "02-electricity-forecast"


def study_rows(table, info):
    """Keep 2018-2024, sorted, so two versions can be compared fairly."""
    table = table.copy()                                   # leave the original
    table["date"] = pd.to_datetime(table["date"])          # text -> real dates
    table = table[table["date"].dt.year.between(lc.FIRST_YEAR, lc.LAST_YEAR)]
    return table.set_index(["date", info["label_col"]])[info["value_col"]].sort_index()


def find_revisions(old, new, info):
    """List every 2018-2024 figure that was added, removed or changed."""
    both = pd.DataFrame({"old": study_rows(old, info), "new": study_rows(new, info)})
    # A missing figure is blank, and a blank never equals anything.
    return both[both["old"] != both["new"]]


def download(name):
    """Fetch one DOSM file into memory. Nothing is saved yet."""
    url = f"{lc.BASE_URL}{name}.parquet"
    with urllib.request.urlopen(url, timeout=120) as response:
        content = response.read()
    if content[:4] != b"PAR1":             # every real Parquet file starts so
        sys.exit(f"STOPPED: {url} did not return a Parquet file")
    return content


def hand_typed():
    """Fingerprints of every raw file that this program must not touch."""
    ours = {f"{name}.parquet" for name in lc.DATASETS} | {lc.DOWNLOADS.name}
    return {path.name: lc.fingerprint(path) for path in lc.RAW.iterdir()
            if path.name not in ours}


def clean_text():
    """The contents of every clean file, to show that none of them changed."""
    return {path.name: path.read_text(encoding="utf-8")
            for path in lc.CLEAN.glob("*.csv")}


def main():
    """Download, compare, save, rebuild, check."""
    # ---- 1. Download everything first, and compare it with what we have.
    new_files = {}
    for name, info in lc.DATASETS.items():
        content = download(name)
        path = lc.RAW / f"{name}.parquet"
        if content == path.read_bytes():           # exactly the same file
            print(f"{name}: no change")
            continue
        old, new = pd.read_parquet(path), pd.read_parquet(io.BytesIO(content))
        revised = find_revisions(old, new, info)
        if not revised.empty:
            sys.exit(f"STOPPED: DOSM revised {len(revised)} figure(s) for 2018-2024 "
                     f"in {name}. Nothing was changed.\n{revised.head(20)}\n"
                     "Review them, then update projects 1 and 2 by hand.")
        print(f"{name}: new file, ends {pd.to_datetime(new['date']).max():%Y-%m}")
        new_files[name] = content
    if not new_files:
        print("DOSM has published nothing new. Nothing to do.")
        return

    # ---- 2. Keep a copy of every file that could change, then save and rebuild.
    typed, clean = hand_typed(), clean_text()
    folders = [lc.RAW, lc.CLEAN, lc.TABLES, lc.ROOT / "output"]
    backup = {path: path.read_bytes() for folder in folders
              for path in folder.iterdir() if path.is_file()}
    try:
        for name, content in new_files.items():
            (lc.RAW / f"{name}.parquet").write_bytes(content)
            lc.record_download(name)               # new date and fingerprint
        for step in STEPS:                         # check=True: stop on an error
            subprocess.run([sys.executable, step], cwd=lc.ROOT, check=True)
        subprocess.run([sys.executable, "tests/test_shared_data.py"],
                       cwd=PROJECT_2, check=True)
        if hand_typed() != typed:
            raise RuntimeError("a hand-typed file changed")
        if clean_text() != clean:
            raise RuntimeError("a clean 2018-2024 file changed")
    except Exception as error:                     # anything at all went wrong
        for path, content in backup.items():       # put the old files back
            path.write_bytes(content)
        sys.exit(f"STOPPED: {error}\nThe old files were put back.")
    print("Finished. All checks passed, and 2018-2024 is unchanged.")


if __name__ == "__main__":             # true only when this file is run directly
    main()
