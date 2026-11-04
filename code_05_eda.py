"""Exploratory data analysis (EDA) of the cleaned used-car dataset.

Reads data/processed/cars_clean.csv and saves the charts as PNG files to docs/eda/.
Run with: .venv/bin/python code_05_eda.py
"""
import os

import matplotlib

matplotlib.use("Agg")  # only save files, no window needed
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter, NullFormatter
import numpy as np
import pandas as pd
import seaborn as sns

OUT_DIR = "docs/eda"
# One color for all single-series charts, so color never suggests a category.
BLUE = "#2a78d6"
# Correlation: red for negative, light gray for zero, blue for positive.
CORR_CMAP = LinearSegmentedColormap.from_list("corr", ["#e34948", "#f0efec", BLUE])

# Plain style: white background, light grid, no top/right frame lines.
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#888888",
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#e5e5e5",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
})
# Thousands separators (e.g. 20,000) instead of 2e4 or 10^4 on the axes.
thousands = FuncFormatter(lambda v, _: f"{v:,.0f}")

df = pd.read_csv("data/processed/cars_clean.csv", index_col=0, low_memory=False)
os.makedirs(OUT_DIR, exist_ok=True)
saved = []
print("Rows loaded:", len(df))

# 1a. Price distribution: shows the typical price range and how skewed prices are.
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(df["price_in_euro"], bins=100, color=BLUE)
ax.set_title("Distribution of offer prices")
ax.set_xlabel("Price (EUR)")
ax.set_ylabel("Number of offers")
ax.xaxis.set_major_formatter(thousands)
ax.yaxis.set_major_formatter(thousands)
path = f"{OUT_DIR}/01a_price_hist.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 1b. Same on a log scale: a few expensive cars squeeze the linear chart, the log
# scale shows the shape of the main mass (and hints that log(price) may suit the model).
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(df["price_in_euro"], bins=np.logspace(np.log10(500), np.log10(300_000), 100), color=BLUE)
ax.set_xscale("log")
ax.set_title("Distribution of offer prices (log scale)")
ax.set_xlabel("Price (EUR, log scale)")
ax.set_ylabel("Number of offers")
ax.xaxis.set_major_formatter(thousands)
ax.xaxis.set_minor_formatter(NullFormatter())
ax.yaxis.set_major_formatter(thousands)
path = f"{OUT_DIR}/01b_price_hist_log.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 2. Price vs year: age should be one of the strongest price drivers.
# Outlier dots are hidden, with 240,000 rows they would cover the boxes.
fig, ax = plt.subplots(figsize=(12, 5))
sns.boxplot(data=df, x="year", y="price_in_euro", color=BLUE, showfliers=False, ax=ax)
ax.set_yscale("log")
ax.set_title("Offer price by first-registration year")
ax.set_xlabel("Year")
ax.set_ylabel("Price (EUR, log scale)")
ax.yaxis.set_major_formatter(thousands)
ax.yaxis.set_minor_formatter(NullFormatter())
ax.tick_params(axis="x", rotation=90)
path = f"{OUT_DIR}/02_price_by_year.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 3. Price vs mileage: shows how fast cars lose value with use. A sample of
# 5,000 rows keeps the points readable.
sample = df.sample(5_000, random_state=42)
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(sample["mileage_in_km"], sample["price_in_euro"], s=6, alpha=0.3, color=BLUE, linewidths=0)
ax.set_yscale("log")
ax.set_title("Offer price vs mileage (random sample of 5,000 offers)")
ax.set_xlabel("Mileage (km)")
ax.set_ylabel("Price (EUR, log scale)")
ax.xaxis.set_major_formatter(thousands)
ax.yaxis.set_major_formatter(thousands)
ax.yaxis.set_minor_formatter(NullFormatter())
path = f"{OUT_DIR}/03_price_vs_mileage.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 4. Offers per brand: shows which brands have enough data for a good model
# and how unbalanced the brands are.
top_brands = df["brand"].value_counts().head(15)
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(top_brands.index[::-1], top_brands.values[::-1], color=BLUE)
ax.set_title("Number of offers for the 15 most common brands")
ax.set_xlabel("Number of offers")
ax.set_ylabel("Brand")
ax.xaxis.set_major_formatter(thousands)
ax.grid(axis="y", visible=False)
path = f"{OUT_DIR}/04_offers_top15_brands.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 5. Median price per brand: shows that the brand alone moves the price a lot.
# The median is used because a few very expensive cars would pull the mean up.
brand_median = df[df["brand"].isin(top_brands.index)].groupby("brand")["price_in_euro"].median().sort_values()
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(brand_median.index, brand_median.values, color=BLUE)
ax.set_title("Median offer price for the 15 most common brands")
ax.set_xlabel("Median price (EUR)")
ax.set_ylabel("Brand")
ax.xaxis.set_major_formatter(thousands)
ax.grid(axis="y", visible=False)
path = f"{OUT_DIR}/05_median_price_top15_brands.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 6. Median price per fuel type: checks if fuel type is worth using as a feature.
# The number of offers is in the label, because tiny groups give unreliable medians.
fuel = df.groupby("fuel_type")["price_in_euro"].agg(["median", "count"]).sort_values("median")
labels = [f"{name} (n={n:,})" for name, n in zip(fuel.index, fuel["count"])]
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(labels, fuel["median"], color=BLUE)
ax.set_title("Median offer price by fuel type")
ax.set_xlabel("Median price (EUR)")
ax.set_ylabel("Fuel type (number of offers)")
ax.xaxis.set_major_formatter(thousands)
ax.grid(axis="y", visible=False)
path = f"{OUT_DIR}/06_median_price_by_fuel.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 7. Correlation heatmap: shows which numeric features move together with the
# price, and which features are strongly linked to each other.
num_cols = ["year", "price_in_euro", "power_kw", "mileage_in_km"]
corr = df[num_cols].corr()
nice_names = ["Year", "Price (EUR)", "Power (kW)", "Mileage (km)"]
fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap=CORR_CMAP, vmin=-1, vmax=1, center=0,
            square=True, linewidths=2, linecolor="white", xticklabels=nice_names,
            yticklabels=nice_names, cbar_kws={"label": "Correlation (Pearson)"}, ax=ax)
ax.set_title("Correlation of the numeric features")
ax.grid(False)
ax.tick_params(axis="x", rotation=30)
ax.tick_params(axis="y", rotation=0)
path = f"{OUT_DIR}/07_correlation_heatmap.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

# 8. Line graph of the median price per first-registration year: one value per
# year, so the trend over time is easy to see.
year_median = df.groupby("year")["price_in_euro"].median()
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(year_median.index, year_median.values, marker="o", color=BLUE)
ax.set_title("Median offer price per first-registration year")
ax.set_xlabel("First-registration year")
ax.set_ylabel("Median price (EUR)")
ax.yaxis.set_major_formatter(thousands)
path = f"{OUT_DIR}/08_median_price_by_year_line.png"
fig.savefig(path, dpi=150, bbox_inches="tight")
plt.close(fig)
saved.append(path)

print("\nCorrelation with price_in_euro:")
print(corr["price_in_euro"].drop("price_in_euro").round(3).to_string())

print("\nSaved files:")
for path in saved:
    print(" -", path)
