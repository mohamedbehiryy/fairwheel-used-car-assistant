# Duplicate values

The numbers come from `code_02_data_overview.py` and `code_04_clean_data.py`.

## How they were found

A duplicate is a row where every column has the same value as another row: same brand, model, colour, registration date, price, power, mileage, fuel consumption and offer description.
pandas finds them with `duplicated()`.

- The raw data has 6,353 duplicate rows (of 251,079).

## How they were treated

Step 1 of `code_04_clean_data.py` removes them with `drop_duplicates()`. The first copy of each offer is kept.

| | Rows |
|---|---|
| Before | 251,079 |
| Removed | 6,353 |
| After | 244,726 |

## Why

A duplicate is the same offer listed twice.
It would be counted twice when the models are trained, and it could end up in the training part and in the test part at the same time.
Then the test would check the model on a car it has already seen.
