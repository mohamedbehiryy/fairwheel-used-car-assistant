"""Small data files for the Streamlit app.

The pipeline files in data/ are big, so the app does not read them. This script
makes small files from the train part of data/transformed-data.csv:
- data/car-options.csv: every brand/model with at least 20 offers and its
  typical year, mileage, power, fuel type and transmission (the default values
  of the input form in the app)
- data/real-data-sample.csv: 5,000 random real cars for the real-data page
- data/dataset-sizes.csv: number of real training, real test and fake cars,
  so the app can show them without typing the numbers into the code
- data/lookup-cars.csv.gz: the cleaned real offers of these models, for the
  chatbot lookups (average price, normal mileage, cheaper similar cars)

Run with: .venv/bin/python code_11_app_data.py
"""
import pandas as pd

# Same limit as the one-hot encoder in src/features.py: a model with fewer
# offers is not learned well, so it is not offered in the app.
MIN_OFFERS = 20
# Enough cars for tables and charts, small enough to keep in git.
SAMPLE_SIZE = 5_000
SEED = 42
SAMPLE_COLUMNS = [
    "brand", "model", "year", "car_age", "mileage_in_km", "km_per_year", "power_kw",
    "fuel_type", "transmission_type", "color", "price_in_euro", "deal_class",
]

data = pd.read_csv("data/transformed-data.csv", index_col=0, low_memory=False)
train = data[data["split"] == "train"].drop(columns="split")
print("Real training cars:", len(train))

# Step 1: one row per brand/model with typical values. The median is used for
# numbers and the most frequent value for categories, so a single odd offer
# does not change the default value.
offers = train.groupby(["brand", "model"])["price_in_euro"].transform("size")
common = train[offers >= MIN_OFFERS]
options = common.groupby(["brand", "model"]).agg(
    offers=("price_in_euro", "size"),
    year=("year", "median"),
    mileage_in_km=("mileage_in_km", "median"),
    power_kw=("power_kw", "median"),
    fuel_type=("fuel_type", lambda s: s.mode().iloc[0]),
    transmission_type=("transmission_type", lambda s: s.mode().iloc[0]),
).reset_index()
options["year"] = options["year"].round().astype(int)
options["mileage_in_km"] = options["mileage_in_km"].round(-3).astype(int)
options["power_kw"] = options["power_kw"].round().astype(int)
print(f"\n1. Brand/model combinations with at least {MIN_OFFERS} offers: {len(options)} "
      f"(of {train['model'].nunique()}), covering {len(common) / len(train):.1%} of the cars")

# Step 2: brands are stored in lower case ("land-rover"), but every model name
# starts with the brand as it is normally written ("Land Rover Defender").
# The app shows that spelling, the models still get the stored value.
options["brand_name"] = [model[:len(brand)] for brand, model in zip(options["brand"], options["model"])]
wrong = options["brand_name"].str.lower().str.replace(" ", "-") != options["brand"]
options.loc[wrong, "brand_name"] = options.loc[wrong, "brand"].str.title()
print(f"2. Brand names taken from the model names: {options['brand'].nunique()} brands, "
      f"{wrong.sum()} model names did not start with the brand")

options = options[["brand", "brand_name", "model", "offers", "year", "mileage_in_km",
                   "power_kw", "fuel_type", "transmission_type"]]
options.to_csv("data/car-options.csv", index=False)
print(f"   Saved data/car-options.csv, shape: {options.shape}")
print(options.sort_values("offers", ascending=False).head(3).to_string(index=False))

# Step 3: a random sample of real cars. The full training file (35 MB) is too
# big for git, 5,000 cars are enough to show the data in the app.
sample = train.sample(SAMPLE_SIZE, random_state=SEED)[SAMPLE_COLUMNS]
sample["km_per_year"] = sample["km_per_year"].round()
sample.to_csv("data/real-data-sample.csv", index=False)
print(f"\n3. Saved data/real-data-sample.csv, shape: {sample.shape}")

# Check: the dropdowns in the app take their choices from the sample, so every
# category the models know should appear in it.
for col in ["fuel_type", "transmission_type", "color"]:
    missing = set(train[col].dropna()) - set(sample[col].dropna())
    print(f"   {col}: {sample[col].nunique()} values in the sample, missing: {sorted(missing) or 'none'}")

# Step 4: the app tells the user how many cars the models learned from and
# were tested on. These numbers change whenever the data is rebuilt, so they
# are saved here instead of being typed into the app.
test = data[data["split"] == "test"]
fake = pd.read_csv("data/fake-data.csv", low_memory=False)
sizes = pd.DataFrame({
    "data set": ["real training cars", "real test cars", "fake cars"],
    "cars": [len(train), len(test), len(fake)],
})
sizes.to_csv("data/dataset-sizes.csv", index=False)
print("\n4. Saved data/dataset-sizes.csv:")
print(sizes.to_string(index=False))

# Step 5: the chatbot looks things up in real offers ("What does a 2018 Golf
# cost on average?", "Are there cheaper ones?"). The cleaned real data is used,
# so all real offers count, not only the labelled ones, and no fake cars. Only
# the models the chat knows and the columns it needs are kept, and the file is
# compressed (13 MB as plain CSV, about 2 MB as .csv.gz; pandas reads both).
LOOKUP_COLUMNS = ["brand", "model", "year", "mileage_in_km", "price_in_euro", "fuel_type",
                  "transmission_type", "power_kw"]
clean = pd.read_csv("data/cleaned-data.csv", index_col=0, low_memory=False)
lookup = clean[clean["model"].isin(options["model"])][LOOKUP_COLUMNS].copy()
lookup["price_in_euro"] = lookup["price_in_euro"].round().astype(int)
lookup.to_csv("data/lookup-cars.csv.gz", index=False)
print(f"\n5. Saved data/lookup-cars.csv.gz: {len(lookup):,} real offers of {lookup['model'].nunique()} models "
      f"(of {len(clean):,} cleaned offers)")
