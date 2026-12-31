# Example design

All values are fictional. A fixed reference of 800 sen/kg plus the nearest-rank 75th percentile of four changes (−30, 0, 20, 60 sen/kg) gives 820 sen/kg. This small example illustrates an allowance. It does not fit or evaluate a model.

The price paths in sen/kg are (890, 710, 830), (710, 830, 890) and (810, 810, 810). Each sums to 2,430. Apply the same adjustment to every price. Multiply the adjusted price minus 820 by the monthly kilograms to get each signed gap in sen.

- With carry-forward, take the largest cumulative gap less opening cash or zero, whichever is higher.
- With separate budgets, ignore opening cash and add only positive monthly gaps.
- For the total alone, take the sum of signed gaps less opening cash or zero, whichever is higher.

The buyer starts with the selected opening balance (zero by default) and receives each allowance before paying. Quantity is constant. No credit, fees, spoilage or financing costs are modelled. No supplier data, machine learning outputs or business recommendations are provided.

## Rebuild

From the repository root run `python 06-fish-budget/site/build.py` with Python 3.10 or newer. The standard library embeds the shared texture, Public Sans and their licences. Open `output/dashboard.html` inside the project folder offline.

Check the default extra cash is RM350, switching to last month gives RM0 and resetting restores RM350. At a flat price with +50 sen and 2,000 kg the total gap is RM2,400.

## Reading the charts

Prices and balances use integer sen. The first negative running balance identifies the first short month. The timing comparison keeps quantity, opening cash and the sum of prices fixed. The price comparison adds or subtracts 10 sen per kilogram from the selected setting, even at either slider limit. Each chart uses its own scale. Compare the labelled amounts across charts.

Run the optional arithmetic regression test from the repository root with Node.js using `node 06-fish-budget/site/check.cjs`. No package install is required. The offline page uses JavaScript and sends no inputs to a server.
