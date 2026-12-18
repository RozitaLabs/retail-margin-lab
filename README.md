# Retail Margin Lab

Why did gross profit fall while net sales held steady? This Python and SQLite case study follows a fictional retailer across three channels over a year.

![Monthly gross margins and the September to December profit bridge](overview.png)

## Decision brief

December net sales rose 0.3% from September, yet gross profit fell 10.2%. Online gross profit alone fell about $5,234. Stores and wholesale offset part of that decline. Of the online loss, roughly $4,854 came from lower margin at December sales levels.

Before extending the discount, compare similar products with and without a promotion. Estimate how many extra units would have been needed to maintain gross profit. These synthetic orders cannot establish whether a discount caused higher demand.

## Reproduce locally

Use Python 3.12. From this directory run the following commands in a virtual environment.

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest -v
python3 analysis.py --out generated
```

The generator uses a fixed random seed. No downloads, credentials or client records are needed to run the analysis once Matplotlib is installed. The chart is designed for this particular scenario.

## How the numbers work

- Each record contains a month number, channel, net sales and cost of goods sold. Money is in US cents. Online discounts rise from 4% in October to 12% in December. Unit cost is based on the original price.
- SQLite sums sales and gross profit before dividing, so a small order does not have the same weight as a large order. Gross margin is gross profit divided by net sales.
- For each channel, multiply the sales change by its September margin to get the sales effect. The remaining profit change is the margin effect. The total row sums channel effects. Displayed dollars are rounded independently.
- [Monthly data](monthly.json) gives sales and profit in cents and margin in percent. The analysis excludes overhead, taxes and returns.

## Project provenance

This is an AI-assisted demonstration using generated data. It represents a fictional business scenario and contains no previous client work.
