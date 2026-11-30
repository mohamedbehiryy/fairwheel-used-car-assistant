# Outliers

The numbers come from `code_02_data_overview.py`, `code_04_clean_data.py`, `code_06_create_label.py` and a check of `cleaned-data.csv` with pandas.

## Implausible values in the raw data

Some minimum and maximum values are not realistic.
The year goes up to 27,449, the price goes from 120 to 5,890,500 EUR, the power starts at 1 kW and the mileage goes up to 3,800,000 km.

## 1. Plausibility limits (cleaning)

Step 3 of `code_04_clean_data.py` removes offers outside these limits.

| Column | Allowed range | Removed by this filter alone | Reason |
|---|---|---|---|
| year | 1995 to 2023 | 0 | The dataset only contains cars from 1995 to 2023. |
| price_in_euro | 500 to 300,000 EUR | 680 | Under 500 EUR are mostly placeholder prices (for example 1 EUR) or scrap cars. Over 300,000 EUR are rare supercars or typos. |
| mileage_in_km | 0 to 1,000,000 km | 31 | Mileage cannot be negative. More than 1,000,000 km is almost surely a typo. |
| power_kw | 20 to 800 kW | 53 | 20 kW (27 PS) is about the weakest real car. Over 800 kW (1,088 PS) is a typo or an extreme hypercar. |

Together 764 offers were removed. The four numbers add up to exactly 764, so no offer broke more than one limit.

## 2. Expensive cars are kept

With the IQR rule (more than 1.5 x IQR above the 75 % value), 14,606 cleaned offers would be price outliers (above 56,775 EUR).
They were not removed, because they are real expensive cars, not errors.
Instead, the price model predicts log(price), which makes the long tail much smaller (skewness 4.658 -> -0.445, see [Statistical analysis](Statistical-Analysis.md)).

## 3. Implausible deal ratios (label)

For the deal class, every car is compared with the median price of similar cars (see [Variables, features and target](Variables-and-Target.md)).
A car at less than half or more than double the price of similar cars is most likely a price typo or a very different variant, not a real deal.
`code_06_create_label.py` removes these cars: 2,042 cars, 161,145 are left.

## 4. Unusual input in the app

The app does not remove anything, it warns the user:

- More than 60,000 km a year: the input form shows a warning, the chatbot answers with the note "This mileage is unusual (more than 60,000 km a year), so please double-check it."
- A power outside half to double the typical power of the model: the input form shows a warning.
- A year outside 1995 to 2023: the chatbot asks for the year again, because the models have no cars from that year.
