"""Generate realistic fake used-car offers (data augmentation).

Every fake car starts from a real car of the TRAINING part (template), so brand,
model, fuel type, transmission and power always form a combination that really
exists. Year, mileage, colour, registration month and price are then changed
randomly in a realistic way. The test part is never used here, so the models are
always checked on real cars only.

Reads data/processed/train.csv and writes data/fake-data.csv.
Run with: .venv/bin/python code_08_fake_data.py
"""
import numpy as np
import pandas as pd
from faker import Faker

from src.features import REFERENCE_YEAR, add_features
from src.labels import GOOD_DEAL_MAX_RATIO, OVERPRICED_MIN_RATIO

N_FAKE = 20_000          # about 13 % of the 158,400 real training cars
SEED = 42                # same fake data on every run

# Same label rules as code_06_create_label.py.
MIN_GROUP_SIZE = 5
RATIO_MIN, RATIO_MAX = 0.5, 2.0
MILEAGE_BINS = [0, 50_000, 100_000, 150_000, 200_000, np.inf]
MILEAGE_LABELS = ["0-50k", "50-100k", "100-150k", "150-200k", "over 200k"]
POWER_BINS = [0, 60, 80, 100, 125, 150, 200, 250, np.inf]
POWER_LABELS = ["up to 60 kW", "61-80 kW", "81-100 kW", "101-125 kW", "126-150 kW",
                "151-200 kW", "201-250 kW", "over 250 kW"]
GROUP_COLS = ["brand", "model", "year", "mileage_band", "fuel_type", "transmission_type", "power_band"]

rng = np.random.default_rng(SEED)
fake = Faker("de_DE")
Faker.seed(SEED)

train = pd.read_csv("data/processed/train.csv", index_col=0, low_memory=False)
print("Real training cars:", len(train))

# Step 1: how much value does a car lose per year? Taken from the real data:
# median log price of 0-year-old cars minus that of 15-year-old cars, per year.
# This drop already includes the extra mileage a car usually gets in a year.
median_log_price = train.groupby("car_age")["log_price"].median()
yearly_loss = (median_log_price.loc[0] - median_log_price.loc[15]) / 15
print(f"\n1. Average value loss per year (log price): {yearly_loss:.3f} "
      f"(about {1 - np.exp(-yearly_loss):.1%} per year)")

# Step 2: pick random real cars as templates (with replacement).
fake_cars = train.sample(N_FAKE, replace=True, random_state=SEED).reset_index(drop=True)
template_age = fake_cars["car_age"].to_numpy()
template_km_per_year = fake_cars["km_per_year"].to_numpy()
template_price = fake_cars["price_in_euro"].to_numpy()

# Step 3: change the year by -1, 0 or +1 (not newer than the data year).
year_shift = rng.choice([-1, 0, 1], size=N_FAKE)
fake_cars["year"] = np.clip(fake_cars["year"] + year_shift, 1995, REFERENCE_YEAR)
new_age = REFERENCE_YEAR - fake_cars["year"].to_numpy()

# Step 4: mileage = how much the template car drives per year (+/- 15 %)
# times the new age, rounded to 100 km like in real offers.
usage = rng.normal(1.0, 0.15, size=N_FAKE).clip(0.5, 1.5)
fake_cars["mileage_in_km"] = (
    np.round(template_km_per_year * usage * np.maximum(new_age, 1), -2).astype(int)
)

# Step 5: price = template price, adjusted for the age change, with +/- 5 %
# random noise (the same car is offered at different prices), rounded to 10 EUR.
age_change = new_age - template_age          # +1 = one year older
noise = rng.normal(1.0, 0.05, size=N_FAKE).clip(0.85, 1.15)
fake_cars["price_in_euro"] = np.round(
    template_price * np.exp(-yearly_loss * age_change) * noise, -1
)

# Step 6: colour drawn with the real colour shares; registration month and
# offer description from Faker.
colour_shares = train["color"].value_counts(normalize=True)
fake_cars["color"] = rng.choice(colour_shares.index, size=N_FAKE, p=colour_shares.to_numpy())
fake_cars["registration_date"] = [f"{fake.month()}/{y}" for y in fake_cars["year"]]
fake_cars["power_ps"] = np.round(fake_cars["power_kw"] * 1.35962).astype(int)
fake_cars["offer_description"] = [
    f"{m} {fake.word().capitalize()} Edition" for m in fake_cars["model"]
]

# Step 7: recompute the derived columns exactly like for the real data.
fake_cars = fake_cars.drop(columns=["car_age", "km_per_year"])
fake_cars = add_features(fake_cars)
fake_cars["log_price"] = np.log(fake_cars["price_in_euro"])
fake_cars["mileage_band"] = pd.cut(
    fake_cars["mileage_in_km"], bins=MILEAGE_BINS, labels=MILEAGE_LABELS, right=False
).astype(str)
# The power is taken over from the template car, but the band is recomputed
# anyway, so the fake data is built with exactly the same rule as the real data.
fake_cars["power_band"] = pd.cut(
    fake_cars["power_kw"], bins=POWER_BINS, labels=POWER_LABELS
).astype(str)

# Step 8: deal class with the same rule as the real data. The reference price
# is the median of REAL training cars in the same group, so a fake car is
# compared with real offers only.
real_groups = (
    train.groupby(GROUP_COLS)["price_in_euro"].agg(group_median_price="median", group_size="size")
    .reset_index()
)
fake_cars = fake_cars.drop(columns=["group_median_price", "group_size"])
fake_cars = fake_cars.merge(real_groups, on=GROUP_COLS, how="left")
before = len(fake_cars)
fake_cars = fake_cars[fake_cars["group_size"] >= MIN_GROUP_SIZE].copy()
print(f"\n8. Fake cars in a group with at least {MIN_GROUP_SIZE} real cars: "
      f"{len(fake_cars):,} of {before:,} (others dropped, no reliable reference price)")

fake_cars["ratio"] = fake_cars["price_in_euro"] / fake_cars["group_median_price"]
plausible = fake_cars["ratio"].between(RATIO_MIN, RATIO_MAX)
print(f"   Removed (ratio < {RATIO_MIN} or > {RATIO_MAX}): {(~plausible).sum():,}")
fake_cars = fake_cars[plausible].copy()
fake_cars["deal_class"] = np.select(
    [fake_cars["ratio"] <= GOOD_DEAL_MAX_RATIO, fake_cars["ratio"] >= OVERPRICED_MIN_RATIO],
    ["good deal", "overpriced"],
    default="fair",
)
fake_cars["is_fake"] = True

# Step 9: compare fake and real data, so we can show in the Wiki that the fake
# data is realistic.
print("\n9. Real vs fake (median values):")
cols = ["car_age", "mileage_in_km", "km_per_year", "power_kw", "price_in_euro"]
print(pd.DataFrame({"real": train[cols].median(), "fake": fake_cars[cols].median()}).round(1).to_string())
print("\n   Deal class shares in %:")
print(pd.DataFrame({
    "real": (train["deal_class"].value_counts(normalize=True) * 100).round(1),
    "fake": (fake_cars["deal_class"].value_counts(normalize=True) * 100).round(1),
}).to_string())
print("\n   Correlation with price (real | fake):")
for col in ["car_age", "mileage_in_km", "power_kw"]:
    print(f"   {col:14} {train[col].corr(train['price_in_euro']):6.3f} | "
          f"{fake_cars[col].corr(fake_cars['price_in_euro']):6.3f}")

print("\n   Three example fake cars:")
show = ["brand", "model", "year", "mileage_in_km", "power_kw", "fuel_type", "price_in_euro", "deal_class"]
print(fake_cars[show].head(3).to_string(index=False))

# Step 10: save with the same columns as train.csv plus is_fake.
fake_cars = fake_cars[list(train.columns) + ["is_fake"]]
fake_cars.to_csv("data/fake-data.csv", index=False)
print(f"\n10. Saved data/fake-data.csv, shape: {fake_cars.shape}")
