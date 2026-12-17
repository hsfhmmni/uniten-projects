"""
download.py  -  STEP 1: save the raw answers from Bank Negara Malaysia (BNM).

Run from the 03-ringgit-forecast folder with:   python src/download.py

It makes   data/raw/<series>.jsonl   the answers exactly as BNM sent them
           data/raw/sources.csv      where, when and under which terms

A series that is already saved is never downloaded again and never edited.
To get a fresh copy of one series, delete its .jsonl file and run this again.

Words used in this file
  API      = Application Programming Interface: a web address made for
             programs. It answers with data instead of a web page.
  Endpoint = one such address, for one kind of data
  Header   = a short note sent with the request. BNM's API only answers if
             the "Accept" header names its version 1 format.
  JSON     = JavaScript Object Notation: data written as plain text
  JSONL    = a file with one JSON answer on each line
"""

import json                        # turns JSON text into Python lists
import sys                         # lets us stop the program with a message
import time                        # lets us wait between requests
import urllib.error                # the errors a download can raise
import urllib.request              # built-in tool for downloading
from datetime import date          # today's date, for the sources file

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py


def ask(url):
    """Send one request. Return BNM's answer as text, unchanged."""
    request = urllib.request.Request(url, headers=s.API_HEADERS)
    for attempt in range(3):                   # a busy server gets 3 chances
        try:                                   # try something that may fail
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError) as error:
            problem = error                    # remember what went wrong
            time.sleep(3)                      # wait a little, then try again
    # Still failing: show the exact error and stop. Nothing is made up.
    sys.exit(f"BNM's API did not answer.\nAddress: {url}\nError: {problem}\n"
             f"Download the series by hand from {s.CATALOGUE} instead.")


def download(name):
    """Save every answer for one series, one line per answer."""
    path = s.RAW / f"{name}.jsonl"             # where the file should be
    if path.exists():                          # already there?
        return False                           # then leave it untouched
    print(f"Downloading {name}", flush=True)   # show which series is running
    source = s.SOURCES[name]                   # its endpoint and details
    answers = []                               # collects the raw text
    for year in range(s.DOWNLOAD_FROM, s.LAST_YEAR + 1):
        # OPR decisions come as one answer per year, the rest one per month.
        months = [None] if source["by_year"] else range(1, 13)
        for month in months:
            url = s.API + source["endpoint"].format(year=year, month=month)
            text = ask(url)                    # BNM's answer, unchanged
            if "data" not in json.loads(text):     # not the usual answer?
                sys.exit(f"Unexpected answer from {url}:\n{text[:500]}")
            # A line break inside an answer would spoil the one-per-line rule.
            answers.append(text.strip().replace("\n", " "))
            time.sleep(0.1)                    # be polite to BNM's server
    path.write_text("\n".join(answers) + "\n", encoding="utf-8", newline="\n")
    return True


def main():
    """Run step 1 from start to finish."""
    s.RAW.mkdir(parents=True, exist_ok=True)   # make the folder if needed
    path = s.RAW / "sources.csv"
    # Dates already written down for the files we keep.
    old = (pd.read_csv(path, index_col="series")["date_fetched"].to_dict()
           if path.exists() else {})
    rows = []                                  # collects one row per series
    for name, source in s.SOURCES.items():
        new = download(name)                   # True if it was downloaded now
        fetched = date.today().isoformat() if new else old.get(name, "unknown")
        rows.append({"series": name, "file": f"{name}.jsonl",
                     "endpoint": s.API + source["endpoint"],
                     "header": "Accept: " + s.API_HEADERS["Accept"],
                     "date_fetched": fetched, "dataset_page": s.CATALOGUE + "/" + source["page"],
                     "licence": s.LICENCE, "terms": s.TERMS,
                     "publication_timing": source["timing"],
                     "extra_lag_days": source["lag"]})
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"{len(rows)} raw files are ready in data/raw")


if __name__ == "__main__":     # true only when this file is run directly
    main()
