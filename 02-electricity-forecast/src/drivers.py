"""
drivers.py  -  STEP 2: build the new drivers: temperature, working days, Ramadan.

Run from the 02-electricity-forecast folder with:   python src/drivers.py
(load_clean.py must be run first)

It makes   data/clean/drivers.csv              one row per month
           output/tables/drivers_check.csv     missing values and ranges
           output/tables/city_weights.csv      how much each city counts

Temperature files that are already in data/raw are never downloaded again.

Words used in this file
  API  = Application Programming Interface: a web address made for programs
  ERA5 = a record of past weather made by the European weather centre. It
         covers the whole world with one consistent method.
  JSON = JavaScript Object Notation: data written as plain text
"""

import json                        # turns JSON text into Python lists
import sys                         # lets us stop the program with a message
import urllib.parse                # builds web addresses safely
import urllib.request              # built-in tool for downloading files

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py


def download(url, path):
    """Save one file from the web, unless we already have it."""
    if path.exists():                          # already there?
        return                                 # then use it untouched
    print(f"Downloading {path.name}")          # tell the user what is happening
    try:                                       # try something that may fail
        with urllib.request.urlopen(url, timeout=90) as response:
            content = response.read()          # read the whole file first
    except OSError as error:                   # no internet, site down, etc.
        sys.exit(f"Could not download it ({error}).\n"
                 f"Open {url} in a browser and save the answer as {path}")
    path.write_bytes(content)                  # save the answer unchanged


def city_temperature(city):
    """Monthly mean temperature of one city, in degrees C."""
    path = s.RAW / f"temperature_{city.lower().replace(' ', '_')}.json"
    latitude, longitude = s.CITIES[city]
    # The questions we ask the weather archive, one by one.
    question = urllib.parse.urlencode({
        "latitude": latitude, "longitude": longitude,          # where
        "start_date": f"{s.FIRST_YEAR}-01-01",                 # from when
        "end_date": f"{s.LAST_YEAR}-12-31",                    # until when
        "daily": s.WEATHER_VARIABLE,                           # daily mean
        "models": s.WEATHER_MODEL,                             # ERA5 only
        "timezone": "Asia/Kuala_Lumpur"})                      # local days
    download(f"{s.WEATHER_API}?{question}", path)
    answer = json.loads(path.read_text(encoding="utf-8"))
    if answer["daily_units"][s.WEATHER_VARIABLE] != "°C":      # the unit we expect
        sys.exit(f"{path.name}: temperature is not in degrees C")
    days = pd.Series(answer["daily"][s.WEATHER_VARIABLE], dtype=float,
                     index=pd.to_datetime(answer["daily"]["time"]))
    every_day = pd.date_range(f"{s.FIRST_YEAR}-01-01", f"{s.LAST_YEAR}-12-31")
    if not days.index.equals(every_day) or days.isna().any():  # a day is missing?
        sys.exit(f"{path.name}: some days are missing")        # never fill it in
    return days.resample("MS").mean()                          # average each month


def city_weights():
    """Each city's weight: the share of people who live in the states near it."""
    path = s.RAW / "population_state.parquet"
    download(s.POPULATION_LINK, path)
    people = pd.read_parquet(path)
    # Keep everybody: both sexes, all ages, all ethnic groups, one fixed year.
    everyone = ((people["sex"] == "both") & (people["age"] == "overall")
                & (people["ethnicity"] == "overall")
                & (pd.to_datetime(people["date"]).dt.year == s.POPULATION_YEAR))
    people = people[everyone].set_index("state")["population"]
    if set(people.index) != set(s.STATE_CITY):                 # all 16, no extras
        sys.exit("The list of states has changed")
    by_city = people.groupby(people.index.map(s.STATE_CITY)).sum()   # add the states
    return (by_city / by_city.sum()).loc[list(s.CITIES)]       # shares that add to 1


def working_days(months):
    """Monday to Friday, minus public holidays that were known in advance."""
    holidays = pd.read_csv(s.RAW / "holidays.csv", parse_dates=["date"])
    # Some holidays were only announced days before, such as election days. A
    # forecaster could not have known them, so they are not counted.
    known = set(holidays.loc[holidays["announced_late"] == "no", "date"])
    def count(month):
        """Count the working days in one month."""
        days = pd.date_range(month, month + pd.offsets.MonthEnd(0))
        return sum(day.weekday() < 5 and day not in known for day in days)   # 5 = Saturday
    return [count(month) for month in months]


def ramadan_share(months):
    """The share of each month's days that fall in Ramadan, from 0 to 1."""
    dates = pd.read_csv(s.RAW / "ramadan.csv", parse_dates=["first_day", "last_day"])
    fasting = set()                                            # every day of Ramadan
    for row in dates.itertuples():
        fasting |= set(pd.date_range(row.first_day, row.last_day))
    return [sum(day in fasting for day in pd.date_range(m, m + pd.offsets.MonthEnd(0)))
            / m.days_in_month for m in months]


def main():
    """Run step 2 from start to finish."""
    weights = city_weights()                                   # five shares
    cities = pd.DataFrame({city: city_temperature(city) for city in s.CITIES})
    drivers = pd.DataFrame({
        # Multiply each city by its share of people, then add the five up.
        "temperature": (cities * weights).sum(axis=1),
        "working_days": working_days(cities.index),
        "ramadan_share": ramadan_share(cities.index),
    }).rename_axis("date")
    monthly = pd.read_csv(s.CLEAN / "monthly.csv", index_col="date", parse_dates=True)
    if not drivers.index.equals(monthly.index) or drivers.isna().any().any():
        sys.exit("The drivers do not cover exactly the same months as the other data")
    drivers.to_csv(s.CLEAN / "drivers.csv")                    # save the tidy table
    report = pd.DataFrame({"months": drivers.count(), "missing": drivers.isna().sum(),
                           "lowest": drivers.min().round(2), "average": drivers.mean().round(2),
                           "highest": drivers.max().round(2)}).rename_axis("driver")
    report.to_csv(s.TABLES / "drivers_check.csv")
    weights.rename("weight").rename_axis("city").round(4).to_csv(s.TABLES / "city_weights.csv")
    print(report.to_string(), "\n\n" + weights.round(3).to_string())


if __name__ == "__main__":     # true only when this file is run directly
    main()
