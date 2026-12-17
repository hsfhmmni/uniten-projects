# Can machine learning predict the ringgit?

**No. No machine learning model beat the simple rules at predicting whether the US dollar would cost more ringgit 5 trading days later.**

By Hasif Hammani Mohd Alizam

**[Open the live page](https://hsfhmmni.github.io/uniten-projects/03-ringgit-forecast/)** on a phone or a computer,
or download [forecast.html](output/forecast.html), which works without internet.

Machine learning (ML) means programs that learn patterns from past examples. This project
gives them market data from Bank Negara Malaysia (BNM), the central bank, and tests them on
every year from 2019 to 2024.

## The answer

1. **ML did not win.** The best model, Random Forest, scored 51.4%. A coin flip scores 50%.
   The simple rule "the last 5-day direction continues" (momentum) scored 53.1%, and even
   that could be luck.
2. **No BNM indicator carried a signal we can trust.** Random numbers did as well as the real
   indicators in 15 to 87 of 100 tries, depending on the model.
3. **Nothing was stable.** Random Forest scored 61.5% in 2020 and 44.5% in 2022.
4. **The models got stuck.** In 2021, two of the three almost never answered "up".

![Balanced accuracy of every method in every year](output/charts/balanced_accuracy.png)

## Results

Balanced accuracy in %: the average of the share of "up" days and the share of other days
answered correctly.

| Method | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Average |
|---|---|---|---|---|---|---|---|
| Momentum | 52.8 | 48.3 | 57.5 | 46.0 | 56.8 | 57.1 | **53.1** |
| *Random Forest* | 50.3 | 61.5 | 49.9 | 44.5 | 50.6 | 51.8 | **51.4** |
| Most common class | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | 50.0 | **50.0** |
| Random guess | 49.3 | 50.5 | 49.9 | 50.9 | 49.5 | 47.4 | **49.6** |
| *Logistic Regression* | 47.5 | 50.2 | 50.0 | 48.9 | 46.9 | 51.2 | **49.1** |
| *AdaBoost* | 45.0 | 49.6 | 45.3 | 47.8 | 50.3 | 45.7 | **47.3** |
| Mean reversion | 47.2 | 51.7 | 42.5 | 54.0 | 43.2 | 42.9 | **46.9** |

ML models are in italics. The others are simple methods.

## How it was tested

- The past always predicts the future. Each year is predicted using earlier years only, with a
  5-day gap in between.
- The rule for "beats" was fixed first: better than the best simple method in at least 5 of 6
  years, with a 95% range for the gain above zero. **No model passed.**
- A test replaces all later data with nonsense and checks that earlier predictions do not move.

## Main limitations

1. BNM's reference rate starts in June 2016, not January 2015 as planned.
2. US interest rates, oil prices and world news are not included.
3. There are only six test years.

## How to run it

With Python from python.org, open a terminal in this folder and run:

```
python -m pip install -r requirements.txt
python src/run_all.py
```

It takes about 20 minutes on a 16-core computer. The data is included.

## Data

Source: Bank Negara Malaysia, downloaded on 17 December 2026. Data and information are subject
to [Terms of Use for BNM Datasets](https://data.bnm.gov.my/terms-of-use). Every address is in
[sources.csv](data/raw/sources.csv).

**Read more:** [EXPLAINED.md](EXPLAINED.md) walks through every step for beginners.
[DETAILS.md](DETAILS.md) has every table, limitation and reference.

I built this project with help from AI coding tools. Every number here is produced by the code in this folder, and I checked the results and the leakage test myself.
