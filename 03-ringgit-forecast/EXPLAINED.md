# The project explained, step by step

This guide assumes no background in machine learning or finance. For the results, see the
[README](README.md). For every table, see [DETAILS.md](DETAILS.md).

## The idea in one minute

USD/MYR is the price of one US dollar (USD) in ringgit (MYR). If it goes from 4.40 to 4.45,
the dollar costs more, so the ringgit has become weaker.

The question is simple. Will USD/MYR be **higher** in 5 trading days, yes or no? A coin flip is
right about half the time. Machine learning (ML) means letting a program find patterns in past
data. We ask whether it can do better than the coin, and better than very simple rules.

## Why exchange rates are hard to predict

1. **Efficient markets.** Thousands of traders see the same public data. If it clearly showed that
   the dollar will rise next week, they would buy dollars today, and the price would rise
   today. What is left for next week is mostly the part nobody knew.
2. **News.** Prices move when something surprising happens. A surprise, by definition, is not
   in yesterday's data.
3. **US interest rates.** When US rates rise, holding dollars earns more, so money tends to move
   there. In September 2022, Bank Negara Malaysia (BNM, the central bank) linked the strong dollar
   to aggressive interest rate policy in the US. Our data is Malaysian, so the models cannot see this.

So the expected answer is that we cannot predict it. It is still worth testing fairly, because
many people claim the opposite.

## Step 1: Download the data

**File:** `src/download.py`

BNM has an **API** (Application Programming Interface), which is a web address that answers programs with
data instead of a web page. Each kind of data has its own address, called an **endpoint**. The
answers are saved exactly as they arrive, and never edited.

| Series | In plain words |
|---|---|
| USD/MYR reference rate | The average price of all dollar trades between banks that day, published at 15:30 |
| Interbank rate | The interest banks charge each other for one night |
| Islamic interbank rate | The same, in the Islamic money market |
| FX turnover | How much foreign exchange (FX) was traded in Malaysia |
| Swap volume | Deals to exchange dollars and ringgit now and swap them back later |
| Kijang Emas | The price of Malaysia's gold coin |
| OPR decisions | The Overnight Policy Rate, set by BNM: raised, cut or held |

We planned to start in January 2015, but BNM only publishes the reference rate from **20 June
2016**. We started there instead of inventing the missing part.

## Step 2: Clean the data

**File:** `src/load_clean.py`

- Every series is lined up on **trading days**, the days with a reference rate.
- A blank is filled with the **last earlier** value, never a later one. At most 20 values were
  filled in any series, out of 2,083 days.
- The code stops if it finds a repeated day, an impossible value or a long gap.

It found two impossible reference rates. One was dated on a Sunday. The other, 2 February 2024,
was 4.4607, although the cheapest trade that day was 4.7155. An average cannot be lower than the
lowest number in it. Both days were left out, and nothing was put in their place.

## Step 3: Build the target and the features

**File:** `src/features.py`

The **target** is the answer, which is 1 if the rate is higher 5 trading days later, 0 if not.

A **feature** is one piece of information given to the model. Each day has the 20 below.

| Features | How many | Example of what it says |
|---|---|---|
| USD/MYR change over 1, 5 and 20 days, and volatility (how jumpy it was) | 4 | The dollar rose 1% this week |
| Interbank rate, its 5-day change, and its distance from the OPR | 3 | Banks charge a little more than BNM aims for |
| Islamic interbank rate and its 5-day change | 2 | The rate fell this week |
| FX turnover and swap volume against their 20-day average | 2 | Trading is 20% busier than usual |
| Gold price change over 1 and 5 days | 2 | Gold rose 2% this week |
| Days since the OPR last changed, and the latest decision | 2 | 40 days since a change; the last decision was a hold |
| Day of the week, as five yes/no columns | 5 | It is Friday |

**Leakage** means using information you would not have had at the time. It is like seeing the exam
answers first. The reference rate comes out at 15:30, but most other series come out later. So
every other series waits one extra trading day. On Wednesday, for example, we only use Tuesday's turnover.

`tests/test_leakage.py` checks this in six ways.

| Test | What it proves |
|---|---|
| `test_waiting_times` | Only the reference rate is ever used on the same day |
| `test_lags` | Every feature, recalculated by counting days back, gives the same number |
| `test_features` | Replacing the future with nonsense changes no earlier feature |
| `test_gap` | No training answer depends on the test year |
| `test_alarm_works` | A leak added on purpose (tomorrow's rate) is caught |
| `test_whole_pipeline` | Replacing the future with nonsense changes no earlier prediction |

The test cannot know when BNM really published each number in the past. If a figure came out two
days late, the test would still pass. This is listed as a limitation.

## Step 4: The simple methods (baselines)

**File:** `src/models.py`

| Method | The answer |
|---|---|
| Random guess | Flip a coin |
| Most common class | Always give the answer seen most often in the past |
| Momentum | It rose over the last 5 days, so it will keep rising |
| Mean reversion | It rose over the last 5 days, so it will fall back |

If a clever model cannot beat these, it has not learned anything useful.

## Step 5: Choose the features (hybrid selection)

**File:** `src/models.py`, function `choose_features`

With many features, a model easily finds patterns that are only coincidence. So we cut 20 down
to 6 in two stages.

1. **Filter.** **Mutual information** measures how much knowing a feature tells us about the
   answer. Zero means nothing at all. Keep the best 12. This is quick, but looks at each feature alone.
2. **Wrapper.** **Recursive feature elimination (RFE)** trains a Random Forest, drops the feature
   it used least, and repeats until 6 are left. This is slower, but sees features working together.

Using both is called **hybrid** selection. It only ever sees the training days.

## Step 6: The three ML models

| Model | How it works |
|---|---|
| Logistic Regression | Multiplies each feature by a weight, adds them up, and turns the total into a probability |
| Random Forest | Averages 100 decision trees (flow charts of yes/no questions), each grown on a random re-draw of the days |
| AdaBoost | Builds 50 tiny trees in a row, each focusing on the days the earlier ones got wrong |

Each gives a probability of up. Above 50% counts as up. They are kept small, because large
models memorise noise.

## Step 7: Test fairly (walk-forward validation)

**File:** `src/walk_forward.py`

| Learn from | Then predict |
|---|---|
| July 2016 to 2018 | 2019 |
| July 2016 to 2019 | 2020 |
| July 2016 to 2020 | 2021 |
| July 2016 to 2021 | 2022 |
| July 2016 to 2022 | 2023 |
| July 2016 to 2023 | 2024 |

The days are never shuffled. The last 5 trading days before each test year are left out, because
their answers look 5 days ahead, into the test year. This is the **gap**.

## Step 8: Judge the results

**File:** `src/report.py`

**Balanced accuracy.** Here is a made-up example. In a year with 60 up days and 40 others, always
answering up is right 60% of the time, with no skill at all. Balanced accuracy averages the two
groups, so 100% of the up days and 0% of the others gives 50%. The lazy answer gets no reward.

**Luck.** A small win can be luck. The **bootstrap** re-draws the test days 10,000 times and
looks at how the gain varies. If the middle 95% of results includes zero, the win is not
convincing. Days are drawn in runs of 20, because neighbouring days are related.

**Stability.** Models with randomness are run with five **seeds** (fixed starting points), and
everything is compared across six years. A method that is good only sometimes cannot be trusted.

## Step 9: Is the signal real? The sugar-pill test

In a medical trial, a real pill is compared with a sugar pill (a **placebo**). Here the placebo is
a set of random series. They move by a similar amount as the real indicators, but know nothing
about the ringgit. They go through exactly the same steps, 100 times.

For Random Forest, 15 of 100 random sets did as well as the real indicators. For the other two
models it was 76 and 87. To call a signal real, we wanted 5 or fewer.

## Step 10: Explain the model with SHAP

**File:** `src/explain.py`

SHAP (SHapley Additive exPlanations) splits each prediction between the features, like splitting
a restaurant bill fairly. Random Forest relied most on OPR decisions (31%) and past USD/MYR
moves (26%). That shows what the **model** used. It does not show what moves the ringgit, and
a model can rely on something and still be wrong.

## Step 11: Do the top features really help?

**File:** `src/removal.py`

Suppose a student says one textbook helped them most. Take the book away, let them study again, and repeat the exam. If
the marks do not fall more than when you take away any other book, it was not that helpful.

We remove the top 1, 2 and 3 features, train again, and compare with removing every other possible choice. This is called a
**RemOve And Retrain (ROAR)** style test. No model passed, because their favourite features were no more useful than features
picked at random.

## Step 12: Judge on several criteria at once (fuzzy ranking)

**Files:** `../framework/fuzzy_ranking.py` and `src/ranking.py`

Each method gets an opinion in words on every criterion, and the opinions are combined into one score from 0 to 2. The
method is called 2TLFFDOSM. Project 2 has a [worked example](../02-electricity-forecast/EXPLAINED.md) you can follow with a
calculator. The opinions come from fixed rules that I set. They are not from experts.

**Skill is measured from a coin flip.** In project 2, zero error is perfect. Here the question is yes or no, and a coin
flip already gets half of them right. So we use the **edge**, which is the score minus 50. Momentum's edge is 53.1 - 50 = 3.1 points.
Random Forest's is 1.4. It is (3.1 - 1.4) / 3.1, or about 54%, away from the best, which counts as a considerable shift.

**Steady is not the same as good.** Someone who answers up every single day is perfectly steady and knows nothing. So two
no-skill methods are not ranked at all, and any ranked method with an average of 50% or less carries the warning no skill
shown.

**The rules came first.** They were published online before any ranking was calculated, so nobody can say they were chosen to
get a nice result. They are not fully blind, though, because the accuracy results were already known.

## Step 13: What if the data has mistakes? (robustness)

**File:** `src/robustness.py`

**Robustness** asks whether the answer stays the same when something small goes wrong. A robust model gives about the
same answers, for about the same reasons, even if a few numbers in its data are wrong.

BNM's own data had two impossible values, which we normally leave out. So we asked what would happen if we had not noticed them,
and if there were more mistakes like them. We tried four things.

1. **The two real mistakes, put back in.** Nothing measurable changed, neither the accuracy nor any verdict. The
   features the models relied on shifted a little.
2. **Made-up mistakes, 20 times each:** a few days moved by 5%, a little noise added to every day, or fake weekend days
   added. Then we measured what changed.
3. **The same mistakes with the checks switched on.** The checks look for weekend dates and for rates outside the
   lowest and highest trade of the day.
4. **A stress test.** Someone who knows the model nudges each input by a tiny amount, in the direction that fools it most.

**What we found.** The mistakes changed *why* the models answered more than *how often* they were right. With the
larger noise, only about one of each model's three most important features stayed the same. The stress test did the
opposite. It made the models wrong more often, but they still relied on the same features.

**Why can the reasons change when the accuracy does not?** Imagine two students who each get 50% in a test. One guessed
from the question length, the other from the first word. Same mark, different reasons. A mistake in the training data
can push a model towards a different shortcut without changing how often it is right. The stress test is different, because it
leaves the model alone and only nudges the questions, so the model keeps the same habits but gets some answers wrong.

**Why do bad models seem to improve?** Mistakes make answers more random, and a random answer scores 50%. So a model
below 50% drifts up towards 50%, and a model above 50% drifts down. That is not a gain in skill.

**What the checks protect against.** They caught every fake weekend day, which put the data back exactly as it was. They
also caught every shifted day that BNM gives a trading range for. But removing a day is itself a small disturbance,
because the program counts rows, not dates, so five days later and the 20-day averages all move by one. So for a single
bad day, removing it did about as much harm as leaving it in. The checks are not designed to catch small noise. With
noise, they flag about a quarter of all days, because BNM's trading range for a day is narrow, so they would throw away
a lot of good data.

**The robustness ranking** combines skill, robustness of accuracy, robustness of explanations and two kinds of steadiness,
with the same fuzzy method as before. Random Forest came first in 21 of 24 settings. The opinions are rules I set, not
expert opinions.

## Questions you may be asked

**Is a no answer a failed project?**
No. The question was tested fairly, and the answer is no. Reporting only models that seem to work
would be misleading.

**Did Random Forest not beat some of the simple rules?**
On average, yes. Its 51.4% is above a random guess, the most common class and mean reversion. But
those gains could be luck, and it lost to momentum. The rule, fixed in advance, was to beat the best one.

**Random Forest scored 61.5% in 2020. Is that not good?**
One good year out of six is not enough. The same model scored 44.5% in 2022. Nobody could have known
in advance which year would be the good one.

**Should I use momentum, since it won?**
No. Its average was 53.1%, but the 95% range for its gain includes zero, so it could be luck. It
also ignores trading costs.

**Why did some models answer not up almost every day in 2021?**
We do not know for certain. One possible reason is that interest rates were then far below most of
what the models had learned from.

**One indicator passed your test. Why not trust it?**
It was one of 18 tests, and about 0.6 passes are expected from luck. The model that passed scored
exactly 50% in four of six years, which is no better than a coin.

**Why not use accuracy, the plain share of right answers?**
In 2022 the rate was higher on 63.4% of days. Always answering up would look good that year
without any skill.

**Which ML model is the best?**
We cannot say. Random Forest is first with BNM's indicators, and Logistic Regression is first without them. In project 2, the
best model stayed the same. A ranking should always be shown with how much it changes.

**Why does Logistic Regression rank second if it is worse than a coin flip?**
Because it was steady from year to year, and stability counts in the score. That is exactly why the warning is shown next to
the rank.

**Is the stress test a real attack?**
No. It assumes the attacker knows the model and the right answers, and can change the inputs directly. That does not
happen in a real market. It is a way to see how fragile a model is.

**Did the data errors help some models?**
No. They pulled every model towards 50%, a coin flip. Models below 50% therefore rose, and models above 50% fell.

**What would you do next?**
Add US interest rates and the strength of the dollar against other currencies, and test whether
they change the answer, with the same rules fixed in advance.
