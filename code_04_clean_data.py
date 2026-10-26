"""First cleaning pass of the raw used-car dataset.

Reads data/raw/data.csv (never changes it) and writes data/processed/cars_clean.csv.
After each step it prints: step name | rows removed | rows left.
Run with: .venv/bin/python code_04_clean_data.py
"""
import os

import numpy as np
import pandas as pd

# Plausibility limits for step 3.
# The dataset only contains cars built from 1995 to 2023.
YEAR_MIN, YEAR_MAX = 1995, 2023
# Under 500 EUR are mostly placeholder prices (e.g. 1 EUR) or scrap cars,
# over 300,000 EUR are rare supercars or typos that would distort the model.
PRICE_MIN, PRICE_MAX = 500, 300_000
# Mileage cannot be negative, and more than 1,000,000 km is almost surely a typo.
MILEAGE_MIN, MILEAGE_MAX = 0, 1_000_000
# 20 kW (27 PS) is about the weakest real car, over 800 kW (1,088 PS) is a typo
# or an extreme hypercar.
POWER_KW_MIN, POWER_KW_MAX = 20, 800

# The first column of the CSV is a saved row index without a name.
df = pd.read_csv("data/raw/data.csv", index_col=0, low_memory=False)
print(f"{'Start':40} | removed {0:>7,} | left {len(df):>7,}")

# Step 1: an exact duplicate is the same offer listed twice; it would be counted
# twice when training the model.
before = len(df)
df = df.drop_duplicates()
print(f"{'1. Remove exact duplicates':40} | removed {before - len(df):>7,} | left {len(df):>7,}")

# Step 2: the numeric columns are stored as text because some rows are shifted
# (values landed in the wrong column). Values that cannot be read as a number
# become NaN, and rows without a usable year, price, power or mileage are dropped.
for col in ["year", "price_in_euro", "power_kw", "power_ps", "mileage_in_km"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
before = len(df)
df = df.dropna(subset=["year", "price_in_euro", "power_kw", "mileage_in_km"])
print(f"{'2. Drop non-numeric (shifted) rows':40} | removed {before - len(df):>7,} | left {len(df):>7,}")

# Step 3: values outside realistic limits are typos or special cases that would
# mislead the price model. Each filter is also counted on its own.
filters = {
    "year": df["year"].between(YEAR_MIN, YEAR_MAX),
    "price_in_euro": df["price_in_euro"].between(PRICE_MIN, PRICE_MAX),
    "mileage_in_km": df["mileage_in_km"].between(MILEAGE_MIN, MILEAGE_MAX),
    "power_kw": df["power_kw"].between(POWER_KW_MIN, POWER_KW_MAX),
}
for name, ok in filters.items():
    print(f"   {name} filter alone removes {(~ok).sum():,}")
keep = filters["year"] & filters["price_in_euro"] & filters["mileage_in_km"] & filters["power_kw"]
before = len(df)
df = df[keep]
print(f"{'3. Plausibility filters':40} | removed {before - len(df):>7,} | left {len(df):>7,}")

# Step 4: some offers have only the brand as model name (e.g. model "Mercedes-Benz").
# Without a real model name there is no fair group of similar cars to compare
# against: "Mercedes-Benz" could be an A-Class or an S-Class. Brand and model are
# compared case-insensitively, with "-" treated as a space and repeated spaces
# collapsed, so "mercedes-benz" matches "Mercedes-Benz".
def normalize(s):
    return s.astype(str).str.lower().str.replace("-", " ", regex=False).str.split().str.join(" ")

before = len(df)
df = df[normalize(df["model"]) != normalize(df["brand"])]
print(f"{'4. Remove model == brand':40} | removed {before - len(df):>7,} | left {len(df):>7,}")

# Step 5: "Unknown" is missing data written as text. As a real NaN, pandas and
# scikit-learn treat it as missing instead of as an extra category.
for col in ["transmission_type", "fuel_type"]:
    print(f"   {col}: {(df[col] == 'Unknown').sum():,} 'Unknown' replaced with NaN")
    df[col] = df[col].replace("Unknown", np.nan)
print(f"{'5. Unknown -> NaN (no rows dropped)':40} | removed {0:>7,} | left {len(df):>7,}")

# Step 6: fuel consumption is text like "10,9 l/100 km". How to convert it is
# decided later, so here it is only inspected.
for col in ["fuel_consumption_l_100km", "fuel_consumption_g_km"]:
    print(f"   {col}: dtype={df[col].dtype}")
    print("   examples:", df[col].dropna().sample(5, random_state=42).tolist())
print(f"{'6. Inspect fuel consumption (no change)':40} | removed {0:>7,} | left {len(df):>7,}")

# Check: shifted rows can still hide here, e.g. "Automatic" or a date in
# fuel_type. Only printed for now, nothing is removed.
for col in ["fuel_type", "transmission_type"]:
    print(f"\n   {col} values:")
    print(df[col].value_counts(dropna=False).to_string())

# A year, power or mileage is a whole number, so it is stored as an integer
# (otherwise the CSV shows 1995.0). power_ps can still be empty, so it uses
# the nullable "Int64" type.
for col in ["year", "power_kw", "mileage_in_km"]:
    df[col] = df[col].astype("int64")
df["power_ps"] = df["power_ps"].astype("Int64")
print()

# Step 7: save the cleaned data as the input for the next steps. The original
# row index is kept so every row can be traced back to the raw file.
os.makedirs("data/processed", exist_ok=True)
df.to_csv("data/processed/cars_clean.csv")
print(f"{'7. Save data/processed/cars_clean.csv':40} | removed {0:>7,} | left {len(df):>7,}")
print("\nFinal shape:", df.shape)
print(f"New median price: {df['price_in_euro'].median():,.0f} EUR")
