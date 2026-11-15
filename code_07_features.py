"""Feature engineering and train/test split for the labelled used-car data.

Reads data/labelled-data.csv and writes data/transformed-data.csv (all cars with
the new attributes and a column "split" = train or test).
Run with: .venv/bin/python code_07_features.py
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.features import CATEGORICAL_FEATURES, NUMERIC_FEATURES, add_features, build_preprocessor

df = pd.read_csv("data/labelled-data.csv", index_col=0, low_memory=False)
print("Rows loaded:", len(df))

# Step 1: add the new features (car_age, km_per_year, grouped fuel types).
df = add_features(df)
print("\n1. New numeric features:")
print(df[["car_age", "km_per_year"]].describe().round(1).to_string())
print("\n   fuel_type after grouping rare fuels:")
print(df["fuel_type"].value_counts(dropna=False).to_string())

# Step 2: prices are right-skewed (a few very expensive cars). log(price) is
# closer to a bell shape, which suits a regression model better.
df["log_price"] = np.log(df["price_in_euro"])
print("\n2. Skewness (0 = symmetric):")
print(f"   price_in_euro: {df['price_in_euro'].skew():.3f}")
print(f"   log_price:     {df['log_price'].skew():.3f}")

# Step 3: the test part is kept aside to check the models on unseen cars.
# Stratifying keeps the same deal_class shares in both parts.
train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["deal_class"])
print(f"\n3. Train/test split: train {len(train):,} | test {len(test):,}")
shares = pd.DataFrame({
    "train %": (train["deal_class"].value_counts(normalize=True) * 100).round(1),
    "test %": (test["deal_class"].value_counts(normalize=True) * 100).round(1),
})
print(shares.to_string())

# Step 4: the preprocessor learns medians, scaling and categories from the
# train part only, otherwise information from the test cars would leak in.
preprocessor = build_preprocessor()
X_train = preprocessor.fit_transform(train)
X_test = preprocessor.transform(test)
print(f"\n4. Preprocessor output: train {X_train.shape} | test {X_test.shape}")
print(f"   {len(NUMERIC_FEATURES)} numeric columns: {', '.join(NUMERIC_FEATURES)}")
onehot = preprocessor.named_transformers_["cat"].named_steps["onehot"]
names = onehot.get_feature_names_out(CATEGORICAL_FEATURES)
print("   One-hot columns per categorical feature:")
for col in CATEGORICAL_FEATURES:
    print(f"   {col:18} {sum(n.startswith(col + '_') for n in names):>5}")

# Step 5: columns that are kept in the files but not used as features.
not_used = {
    "power_ps": "same information as power_kw",
    "registration_date": "same information as year (car_age)",
    "fuel_consumption_l_100km / _g_km": "text with mixed units, not converted yet",
    "offer_description": "short titles, too little information",
    "group_median_price, group_size, ratio, mileage_band, power_band": "label helper columns, using them would leak the answer",
}
print("\n5. Columns not used as features:")
for col, why in not_used.items():
    print(f"   {col}: {why}")

# Step 6: save all cars in one file. The column "split" keeps the train/test
# split, so every later model uses exactly the same train and test cars.
# The original row index is kept for tracing back.
transformed = pd.concat([train.assign(split="train"), test.assign(split="test")])
transformed.to_csv("data/transformed-data.csv")
print(f"\n6. Saved data/transformed-data.csv {transformed.shape}: train {len(train):,} | test {len(test):,}")
