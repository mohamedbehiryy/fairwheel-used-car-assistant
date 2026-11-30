# Variables, features and target

The numbers come from `code_03_condition_keywords.py`, `code_06_create_label.py` and `code_07_features.py`.

## Dependent variables (targets)

| Model | Target | Kind |
|---|---|---|
| Price model (regression) | `log_price` = log(price_in_euro) | number |
| Deal model (classification) | `deal_class`: good deal, fair or overpriced | 3 classes |

The price model predicts log(price), and the app turns it back into euros with exp().
The deal class does not exist in the raw data. It is made by `code_06_create_label.py` (see below).

## Independent variables (features)

| Feature | Kind | Used by |
|---|---|---|
| car_age | number (new, from year) | both models |
| mileage_in_km | number | both models |
| km_per_year | number (new, from mileage and car_age) | both models |
| power_kw | number | both models |
| brand | category | both models |
| model | category | both models |
| fuel_type | category | both models |
| transmission_type | category | both models |
| color | category | both models |
| log_price | number (the asking price) | deal model only |

The deal model also gets the asking price, because a good deal or an overpriced offer can only be recognised by comparing the price with the car.
How the new features are made is on [Data transformation](Data-Transformation.md).

## Columns that are not used

| Column | Why not |
|---|---|
| power_ps | same information as power_kw |
| registration_date | same information as year (car_age) |
| fuel_consumption_l_100km, fuel_consumption_g_km | text with mixed units, not converted |
| offer_description | short titles, too little information |
| group_median_price, group_size, ratio, mileage_band, power_band | helper columns of the label, using them would give the answer to the model |

## Why no condition class

My first idea was to predict the condition of a car (good / medium / bad).
`code_03_condition_keywords.py` checked if the data can support this.

- The descriptions are short titles, not real descriptions. The median length is 38 characters.
- Only 124 of 251,079 offers contain a damage word (for example "Motorschaden" or "defekt").

This is far too little to learn a condition class, so I dropped the idea.
Instead, the project uses the deal class. This change was agreed with Prof. Garmann on 27 Oct 2026.

## How the deal class is made

`code_06_create_label.py` compares every car with the median price of similar cars.

### Groups of similar cars

Similar cars have the same brand, model, year, mileage band, fuel type, transmission and power band.
Since 2 Nov 2026 the transmission and the power band are part of the group too.
One model name covers weak and strong engines, for example a Golf with 63 kW and a Golf GTI with 180 kW.
Without power bands a strong car would look overpriced only because it is compared with the weaker versions.

Mileage and power are put into bands, because almost no two cars have exactly the same value.

| Mileage band | Cars |
|---|---|
| 0-50k | 94,525 |
| 50-100k | 62,650 |
| 100-150k | 38,769 |
| 150-200k | 24,515 |
| over 200k | 21,067 |

| Power band | Cars |
|---|---|
| up to 60 kW | 19,194 |
| 61-80 kW | 31,998 |
| 81-100 kW | 51,402 |
| 101-125 kW | 53,680 |
| 126-150 kW | 37,809 |
| 151-200 kW | 21,644 |
| 201-250 kW | 11,560 |
| over 250 kW | 14,239 |

- There are 58,386 groups.
- 80 cars have no fuel type and 1,108 cars have no transmission, so they are in no group.
- The median group size of a car is 9, the largest group has 281 cars.

### Minimum group size

A group needs at least 5 cars. With fewer cars, one odd offer moves the median too much.

- Cars with a label: 163,187 (67.6 %)
- Cars without a label: 78,339 (32.4 %)

### Ratio and limits

For every car: ratio = price / median price of its group.

- ratio <= 0.90: **good deal** (at least 10 % cheaper than similar cars)
- ratio >= 1.10: **overpriced** (at least 10 % more expensive than similar cars)
- in between: **fair**

The limits are in `src/labels.py`, so the app uses exactly the same limits.
Cars with a ratio below 0.5 or above 2.0 are removed (see [Outliers](Outliers.md)). This removes 2,042 cars, and 161,145 cars are left.
The median ratio is 1.000.

### Class distribution

| Class | Cars | Percent |
|---|---|---|
| fair | 106,750 | 66.2 |
| overpriced | 29,314 | 18.2 |
| good deal | 25,081 | 15.6 |

The labelled data is saved as `data/labelled-data.csv` (161,145 rows, 20 columns).

### Limitations

- The price of a car is also part of its own group median. This pulls the ratio a bit towards 1.0, especially in small groups.
- 78,339 cars (32.4 %) get no label, because their group has fewer than 5 cars or they have no fuel type or transmission. With the stricter groups this share is higher than before the change on 2 Nov 2026.
