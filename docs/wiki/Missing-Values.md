# Missing values

The numbers come from `code_02_data_overview.py`, `code_04_clean_data.py` and a check of the processed files with pandas.

## Missing values in the raw data

| Column | Empty | Stored as the text "Unknown" |
|---|---|---|
| color | 166 | 0 |
| registration_date | 4 | 0 |
| power_kw | 134 | 0 |
| power_ps | 129 | 0 |
| transmission_type | 0 | 1,144 |
| fuel_type | 0 | 96 |
| fuel_consumption_l_100km | 26,873 | 0 |
| fuel_consumption_g_km | 0 | 1 |
| mileage_in_km | 152 | 0 |
| offer_description | 1 | 0 |

## How they were treated

1. **Rows without a usable year, price, power or mileage were removed** (step 2 of `code_04_clean_data.py`).
   Text in a numeric column (from shifted rows) is turned into a missing value first.
   This removed 362 rows: 184 shifted rows and 178 rows with an empty power or mileage.
   Without these values no price can be estimated.
2. **"Unknown" was replaced with a real missing value** (step 5).
   This affected 1,108 rows in `transmission_type` and 80 rows in `fuel_type` (after the steps before).
   As a real missing value, pandas and scikit-learn do not treat "Unknown" as an extra category.
3. **Offers without fuel type or transmission get no deal class.**
   The deal class compares a car with similar cars of the same fuel type and transmission (see [Variables, features and target](Variables-and-Target.md)).
   Without these values the car is in no group, so it is not in `labelled-data.csv` or `transformed-data.csv`.
4. **Fuel consumption is not used.** It is missing in 25,200 cleaned offers and it is text with mixed units, so it is not a feature.
5. **The model pipelines fill the rest** (`src/features.py`):
   numeric features with the median of the training data, categorical features with the most frequent value (`SimpleImputer`).
   The median is not pulled by outliers.

## Missing values after cleaning

| Column | `cleaned-data.csv` (241,526) | train part of `transformed-data.csv` (128,916) | test part (32,229) |
|---|---|---|---|
| color | 83 | 70 | 13 |
| transmission_type | 1,108 | 0 | 0 |
| fuel_type | 80 | 0 | 0 |
| fuel_consumption_l_100km | 25,200 | 13,455 | 3,249 |

All other columns have no missing values.
