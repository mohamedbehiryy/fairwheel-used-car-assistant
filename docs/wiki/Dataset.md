# Dataset

## Source

- **Name:** Germany Used Cars Dataset 2023 by wspirat
- **Link:** https://www.kaggle.com/datasets/wspirat/germany-used-cars-dataset-2023
- **Content:** Used car offers from AutoScout24, one of the largest car sales websites in Germany.
- **Cars:** Built from 1995 to 2023.
- **Licence:** CC0 Public Domain

## Why this dataset

- The data is tabular (one CSV file), so it works well with pandas and scikit-learn.
- It contains real offers from the German used car market.
- The price column is a clear target for a regression model.
- It has about 251,000 rows before cleaning, which is enough to train and test a model.
- The CC0 licence allows free use.

## Rejected alternative: BMW Worldwide Sales Records

I first looked at the BMW Worldwide Sales Records (2010-2024) dataset.
I rejected it because the data looks synthetic.

- The correlation of price with mileage is -0.004238.
- The correlation of price with year is 0.003547.
- The correlation of price with engine size is 0.000146.
- In real data, older cars and cars with more mileage are cheaper. Here there is almost no relation at all.
- The average price is almost the same for every model. It goes only from 74,435 USD (X6) to 75,570 USD (7 Series).
  Very different models, from small cars to luxury cars, should not have almost the same average price.

A price model cannot learn anything useful from data like this.

## Overview

These numbers come from the script `code_02_data_overview.py`.

- **Rows and columns:** 251,079 rows and 14 columns.
- **Target:** `price_in_euro`
- **Brands:** 47 brands found in the data.
- **Top 5 brands:** Volkswagen (33,281), Mercedes-Benz (27,226), Audi (21,161), Opel (20,388), BMW (19,810).

**Medians of the numeric columns:**

| Column | Median |
|---|---|
| year | 2018 |
| price_in_euro | 19,890 |
| power_kw | 110 |
| power_ps | 150 |
| mileage_in_km | 67,500 |

**Transmission types:**

| Type | Count |
|---|---|
| Automatic | 131,749 |
| Manual | 117,869 |
| Unknown | 1,144 |
| Semi-automatic | 317 |

**Fuel types (most common):**

| Type | Count |
|---|---|
| Petrol | 143,280 |
| Diesel | 86,421 |
| Hybrid | 12,607 |
| Electric | 5,967 |
| LPG | 1,255 |
| CNG | 508 |
| Diesel Hybrid | 476 |

## Data quality problems

- **Shifted rows:** In some rows the values are in the wrong columns.
  For example, `fuel_type` contains values like "Automatic", "Manual" and "01/2023".
- **Numeric columns read as text:** Because of the shifted rows, `year`, `price_in_euro`, `power_kw` and `power_ps` are read as text.
  Between 81 and 199 values per column cannot be converted to a number.
- **Duplicates:** There are 6,353 duplicate rows.
- **Implausible values:** Some minimum and maximum values are not realistic.
  The year goes up to 27,449, the price goes from 120 to 5,890,500 euro, the power starts at 1 kW and the mileage goes up to 3,800,000 km.
- **Missing fuel consumption:** `fuel_consumption_l_100km` is missing in 26,873 rows.
  Part of this is electric cars, which do not use litres of fuel (5,496 of these rows).
- **"Unknown" values:** Some missing data is stored as the text "Unknown".
  This affects 1,144 rows in `transmission_type` and 96 rows in `fuel_type`.
- **Unbalanced brands:** A few brands have many offers and many brands have only a few.
  Volkswagen alone has 33,281 offers.
  The smallest brands are Daewoo (61), Rover (51), Chrysler (32) and Proton (only 1 offer).
  The model may be less accurate for rare brands.

## Data files

All files are in the `data/` folder of the repository.

| File | Rows | What it contains | Made by |
|---|---|---|---|
| `original-data.csv` | 251,079 | the original Kaggle file, unchanged | download from Kaggle |
| `cleaned-data.csv` | 241,526 | the offers after cleaning (no duplicates, no shifted rows, plausible values) | `code_04_clean_data.py` |
| `labelled-data.csv` | 161,145 | the cleaned offers that have a deal class (good deal, fair, overpriced), with the mileage and power bands | `code_06_create_label.py` |
| `transformed-data.csv` | 161,145 | the labelled offers plus `car_age`, `km_per_year` and `log_price`, and a column `split` (128,916 train, 32,229 test) | `code_07_features.py` |
| `fake-data.csv` | 14,653 | generated (fake) offers made from the real training offers | `code_08_fake_data.py` |
| `augmented-data.csv` | 143,569 | the real training offers plus the fake offers (column `is_fake`), the data the "with fake" models are trained on | `code_08_fake_data.py` |
| `real-data-sample.csv` | 5,000 | random real training offers for the real-data page | `code_11_app_data.py` |
| `car-options.csv` | 486 | the brand/model combinations with at least 20 training offers and their typical values | `code_11_app_data.py` |
| `lookup-cars.csv.gz` | 226,164 | the cleaned real offers of these models, for the chatbot lookups | `code_11_app_data.py` |
| `dataset-sizes.csv` | 3 | the number of real training, real test and fake cars, shown in the app | `code_11_app_data.py` |

## Next step

How the data was cleaned and prepared is on [Data Engineering](Data-Engineering.md).
