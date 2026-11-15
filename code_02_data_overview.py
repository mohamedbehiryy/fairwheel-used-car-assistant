"""Quick overview of the raw used-car dataset.

Reads data/original-data.csv and prints facts for the Wiki's Dataset page.
It only reads the file and never changes it.
"""
import pandas as pd

# The first column of the CSV is a saved row index without a name.
df = pd.read_csv("data/original-data.csv", index_col=0)

print("Rows, columns:", df.shape)

print("\nColumn types:")
print(df.dtypes)

print("\nMissing values per column:")
print(df.isna().sum())

print("\n'Unknown' values per column (missing data hidden as text):")
unknown = (df == "Unknown").sum()
print(unknown[unknown > 0])

# Values that cannot be converted to a number are counted as invalid.
# A high invalid count points to broken or shifted rows.
numeric_cols = ["year", "price_in_euro", "power_kw", "power_ps", "mileage_in_km"]
print("\nNumeric columns:")
for col in numeric_cols:
    values = pd.to_numeric(df[col], errors="coerce")
    invalid = values.isna().sum() - df[col].isna().sum()
    print(
        f"{col:15} min={values.min():>12,.0f}  median={values.median():>10,.0f}"
        f"  max={values.max():>12,.0f}  invalid={invalid}"
    )

print("\nDuplicate rows:", df.duplicated().sum())

print("\nNumber of brands:", df["brand"].nunique())
print("Top 10 brands:")
print(df["brand"].value_counts().head(10))

print("\nTransmission types:")
print(df["transmission_type"].value_counts())

print("\nFuel types (top 15):")
print(df["fuel_type"].value_counts().head(15))

# Rare brands show how unbalanced the brand distribution is.
print("\nSmallest brands (bottom 10):")
print(df["brand"].value_counts().tail(10))

# Electric cars have no fuel consumption in litres, so they explain part of the gaps.
print("\nMissing fuel_consumption_l_100km by fuel type (top 6):")
print(df.loc[df["fuel_consumption_l_100km"].isna(), "fuel_type"].value_counts().head(6))
