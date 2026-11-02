"""Create the deal label (good deal / fair / overpriced) for the cleaned dataset.

Every car is compared with the median price of very similar cars (same brand,
model, year, mileage band, fuel type, transmission and power band).
Reads data/processed/cars_clean.csv and writes data/processed/cars_labeled.csv.
Run with: .venv/bin/python code_06_create_label.py
"""
import numpy as np
import pandas as pd

# A group needs at least this many cars, otherwise its median is not a
# reliable "fair price" (with 1-4 cars one odd offer moves it a lot).
MIN_GROUP_SIZE = 5
# A car at least 10 % cheaper than similar cars counts as a good deal,
# at least 10 % more expensive as overpriced. In between is fair.
GOOD_DEAL_MAX_RATIO = 0.90
OVERPRICED_MIN_RATIO = 1.10
# A car at less than half or more than double the price of similar cars is
# most likely a price typo or a very different variant, not a real deal.
RATIO_MIN = 0.5
RATIO_MAX = 2.0

df = pd.read_csv("data/processed/cars_clean.csv", index_col=0, low_memory=False)
print("Rows loaded:", len(df))

# Step 1: mileage is a number, so almost no two cars share the same value.
# Bands make cars with similar mileage comparable in one group.
df["mileage_band"] = pd.cut(
    df["mileage_in_km"],
    bins=[0, 50_000, 100_000, 150_000, 200_000, np.inf],
    labels=["0-50k", "50-100k", "100-150k", "150-200k", "over 200k"],
    right=False,
)
print("\n1. Mileage bands:")
print(df["mileage_band"].value_counts(sort=False).to_string())

# One model name covers weak and strong engines with very different prices
# (e.g. a Golf with 63 kW and a Golf GTI with 180 kW), so cars are also put
# into power bands. Without them a strong car would look overpriced only
# because it is compared with the weaker versions of the same model.
df["power_band"] = pd.cut(
    df["power_kw"],
    bins=[0, 60, 80, 100, 125, 150, 200, 250, np.inf],
    labels=["up to 60 kW", "61-80 kW", "81-100 kW", "101-125 kW", "126-150 kW",
            "151-200 kW", "201-250 kW", "over 250 kW"],
)
print("\n   Power bands:")
print(df["power_band"].value_counts(sort=False).to_string())

# Step 2: cars of the same brand, model, year, mileage band, fuel type,
# transmission and power band are "similar cars". Each of these changes the
# price a lot: a diesel and a petrol version, or an automatic and a manual of
# the same model are not comparable. Their median price is the fair-price
# reference (the median ignores single outliers). Rows with a missing fuel_type
# or transmission_type are in no group, so they get no median and later no label.
group_cols = ["brand", "model", "year", "mileage_band", "fuel_type", "transmission_type", "power_band"]
groups = df.groupby(group_cols, observed=True)["price_in_euro"]
df["group_median_price"] = groups.transform("median")
df["group_size"] = groups.transform("size")
print("\n2. Groups (brand, model, year, mileage band, fuel type, transmission, power band):", groups.ngroups)
print("   Cars without fuel_type (no group):", df["fuel_type"].isna().sum())
print("   Cars without transmission_type (no group):", df["transmission_type"].isna().sum())
print("   Group size of each car: median", df["group_size"].median(), "| max", df["group_size"].max())

# Step 3: only cars in big enough groups get a label, the rest have no
# reliable reference price.
labeled = df["group_size"] >= MIN_GROUP_SIZE
print(f"\n3. Groups with at least {MIN_GROUP_SIZE} cars")
print(f"   Cars with a label:    {labeled.sum():>7,} ({labeled.mean():.1%})")
print(f"   Cars without a label: {(~labeled).sum():>7,} ({(~labeled).mean():.1%})")
df = df[labeled].copy()

# Step 4: the ratio says how much more or less a car costs than similar cars
# (1.0 = exactly the group median).
df["ratio"] = df["price_in_euro"] / df["group_median_price"]
print("\n4. Ratio price / group median:")
print(df["ratio"].describe().round(3).to_string())

# Extreme ratios are removed, so typos do not end up as "good deal" or
# "overpriced" examples in the training data.
plausible = df["ratio"].between(RATIO_MIN, RATIO_MAX)
print(f"\n   Removed (ratio < {RATIO_MIN} or > {RATIO_MAX}): {(~plausible).sum():,} | left: {plausible.sum():,}")
df = df[plausible].copy()

# Step 5: turn the ratio into the three classes the assistant will show.
df["deal_class"] = np.select(
    [df["ratio"] <= GOOD_DEAL_MAX_RATIO, df["ratio"] >= OVERPRICED_MIN_RATIO],
    ["good deal", "overpriced"],
    default="fair",
)
print("\n5. deal_class created")

# Step 6: check if the classes are balanced; a very small class would be
# hard for a model to learn.
counts = df["deal_class"].value_counts()
print("\n6. Class counts:")
print(pd.DataFrame({"cars": counts, "percent": (counts / len(df) * 100).round(1)}).to_string())

# Step 7: look at real examples to check that the labels make sense.
show_cols = ["brand", "model", "year", "mileage_in_km", "transmission_type", "power_kw",
             "price_in_euro", "group_median_price", "ratio"]
print("\n7. Examples (3 random cars per class):")
for cls in ["good deal", "fair", "overpriced"]:
    print(f"\n   {cls}:")
    print(df[df["deal_class"] == cls].sample(3, random_state=42)[show_cols].round(3).to_string())

# Step 8: save only the labelled cars; they are the training data for the
# deal classifier. The original row index is kept for tracing back.
df.to_csv("data/processed/cars_labeled.csv")
print("\n8. Saved data/processed/cars_labeled.csv, shape:", df.shape)
