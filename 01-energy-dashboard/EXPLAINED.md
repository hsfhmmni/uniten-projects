# The project explained, step by step

This guide assumes no background in programming. For the short version, see the [README](README.md).

## The idea in one minute

Before asking whether a clever method can predict electricity use, the numbers themselves must be right. This
project collects Malaysia's electricity figures, checks them, writes down where each one came from, and shows
them on one page. The other projects can then build on them.

## Step 1: Load, check and clean the data

**File:** `src/load_clean.py`

Four files come from DOSM (the Department of Statistics Malaysia). The regional figures were typed by hand from
the Energy Commission's reports and website.

**Cleaning** here means giving every table the same shape, which is one row per measurement. No number is changed. The
code stops with an error if a month is missing, a value is negative, or the parts do not add up to the total.

Each DOSM file also gets a **fingerprint**, which is a long code worked out from its contents. If one character of the
file changes, the code changes, so accidental edits are noticed.

## Step 2: Compare the sources

**File:** `src/disagreements.py`

Official sources do not always agree. This step puts the different values side by side and saves them as tables.

For example, **reserve margin** is spare generating capacity as a percentage of the highest demand. With made-up
numbers, if the highest demand is 100 and the power stations can make 130, the margin is 30%. The 2022 National
Energy Balance gives Sabah two margins, 29.8% in its text and 26.1% in its table. We put
the table's own capacity and peak into the formula and got 26.1%, so we use the table.

We never average two values or pick one quietly. The page shows both, and says which is used and why.

## Step 3: Build the page

**File:** `src/build_dashboard.py`

This works out the findings, draws the charts and puts everything into one file, `output/dashboard.html`. The
numbers in the charts, findings and comparison tables are read from the data, not typed into the page.

## Step 4: Test it

**File:** `tests/test_data.py`

A **test** is a small program that checks another one. For example, one test changes a single old figure in a
practice copy and confirms that the monthly refresh notices.

## One source of truth

Project 2 forecasts electricity use. It used to have its own copy of the electricity file. Two copies can
drift apart without anyone noticing, so project 2 now reads this project's file.

## The monthly refresh

**Files:** `src/refresh.py` and `.github/workflows/monthly-refresh.yml`

DOSM adds new months over time. Once a month, GitHub starts a temporary computer, downloads the new files and
runs every step above. This is called a **workflow**.

It is built to be careful. If DOSM has changed an old figure, it stops and changes nothing, because the findings
and project 2 depend on those figures. A failed run is marked in red and GitHub sends an email. It never writes
to the figures typed by hand.

## Words to know

| Word | Meaning |
|---|---|
| Data card | A fact sheet for a dataset: source, licence, checks and known problems |
| MW (megawatt) | Power at one moment |
| MKWh (millions of kilowatt-hours) | Energy used over a month or a year |
| ktoe (kilotonnes of oil equivalent) | One unit for comparing different fuels |
| Peak demand | The highest demand at any one moment in the year |
| Provisional | Published early, and may be corrected later |
| Recording change | The same thing, counted in a new way. It can look like a real change |
