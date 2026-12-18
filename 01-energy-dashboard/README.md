# Malaysia electricity dashboard, 2018-2024

**The data foundation of the framework, in which every figure is checked, documented and traced to its source.**

By Hasif Hammani Mohd Alizam

**[Open the live dashboard](https://hsfhmmni.github.io/uniten-projects/01-energy-dashboard/)** on a phone or a computer,
or download [dashboard.html](output/dashboard.html), which works without internet.

It shows Malaysia's electricity demand, supply and regional capacity. The data comes from
the Department of Statistics Malaysia (DOSM), the Energy Commission and Tenaga Nasional Berhad
(TNB). [Project 2](../02-electricity-forecast/README.md) reads its electricity data from here,
so there is only one copy.

## Where the official sources disagree

Reserve margin is spare generating capacity as a percentage of peak demand. MW means megawatts,
and MKWh means millions of kilowatt-hours.

| What | One source says | Another says | Used here | Why |
|---|---|---|---|---|
| Sabah's reserve margin, 2023 (the widest gap) | 10%, Annual Report | 31%, archived dashboard | 31%, with the other in its own chart | It covers every region and year |
| Sabah's 2022 margin | 29.8%, National Energy Balance text | 26.1%, its own table | 26.1% | The table matches its own capacity and peak |
| Sarawak's 2022 margin | 29.3%, same text | 25.2%, same table | 25.2% | The same reason |
| Peninsular peak, 2024 | 24,873 MW, the website's Database tab | 20,066 MW, three other sources | 20,066 MW | Three sources agree |
| Private generation, December 2022 to January 2023 | 190 MKWh before | 520 MKWh after | Both, as published | The sources do not explain the jump |

Page numbers and every year are on the dashboard and in [DETAILS.md](DETAILS.md#4-where-the-official-sources-disagree).

## How to run it

With Python from python.org, run these commands in this folder.

```
python -m pip install -r requirements.txt
python src/load_clean.py
python src/disagreements.py
python src/build_dashboard.py
python tests/test_data.py
```

## Automatic monthly refresh

On the 15th of each month, GitHub downloads the four DOSM files again, reruns every check and
rebuilds the page.

- It **never** writes to the regional figures, which were typed by hand.
- If DOSM has revised any 2018-2024 figure, or any check fails, it **stops with an error**,
  changes nothing, and GitHub sends an email.
- To run it by hand, open the repository's Actions tab, choose Monthly data refresh, then Run workflow.

**Read more:** [DATA_CARD.md](DATA_CARD.md) describes every dataset, its licence and its known
problems. [EXPLAINED.md](EXPLAINED.md) walks through each step for beginners.
[DETAILS.md](DETAILS.md) has every decision, limitation and reference.

I built this project with help from AI coding tools. Every number here comes from the code in this folder or from a source in the [data card](DATA_CARD.md), and I checked the results myself.
