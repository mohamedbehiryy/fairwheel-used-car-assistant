# Data types and values

The numbers on this page come from `code_02_data_overview.py` (raw data) and a check of `data/cleaned-data.csv` with pandas (cleaned data).

## Raw data

The raw file `data/original-data.csv` has 251,079 rows and 14 columns.
When pandas reads it, only `mileage_in_km` is a number. All other columns are read as text.
The reason is shifted rows: in some rows the values are in the wrong column, so a numeric column also contains text.

| Column | Values that cannot be read as a number |
|---|---|
| year | 195 |
| price_in_euro | 199 |
| power_kw | 159 |
| power_ps | 81 |

How these rows were treated is described on [Missing values](Missing-Values.md).

## Columns of the cleaned data

After cleaning, the numeric columns are stored as numbers.

| Column | Kind of data | Type after cleaning | Different values | Example (first raw row) |
|---|---|---|---|---|
| brand | categorical | text | 47 | alfa-romeo |
| model | categorical | text | 1,261 | Alfa Romeo GTV |
| color | categorical | text | 14 | red |
| registration_date | date (month/year) | text | 344 | 10/1995 |
| year | numeric (whole number) | int64 | 29 | 1995 |
| price_in_euro | numeric | float64 | 17,517 | 1300 |
| power_kw | numeric (whole number) | int64 | 473 | 148 |
| power_ps | numeric (whole number) | int64 | 473 | 201 |
| transmission_type | categorical | text | 3 | Manual |
| fuel_type | categorical | text | 10 | Petrol |
| fuel_consumption_l_100km | text with a unit | text | 523 | 10,9 l/100 km |
| fuel_consumption_g_km | text with a unit | text | 1,418 | 260 g/km |
| mileage_in_km | numeric (whole number) | int64 | 71,164 | 160500 |
| offer_description | free text | text | 198,132 | 2.0 V6 TB |

## Values of the categorical columns (cleaned data)

**Transmission:**

| Value | Offers |
|---|---|
| Automatic | 126,958 |
| Manual | 113,156 |
| Semi-automatic | 304 |
| missing | 1,108 |

**Fuel type:**

| Value | Offers |
|---|---|
| Petrol | 138,023 |
| Diesel | 83,763 |
| Hybrid | 11,643 |
| Electric | 5,669 |
| LPG | 1,118 |
| CNG | 507 |
| Diesel Hybrid | 466 |
| Other | 168 |
| Hydrogen | 79 |
| Ethanol | 10 |
| missing | 80 |

**Colour:** 14 colours. The most common are black (57,154), grey (45,276), white (38,802), silver (33,245) and blue (30,707).

## Which columns are used

The models use brand, model, year (as car age), mileage, power (kW), fuel type, transmission and colour.
Why the other columns are not used is explained on [Variables, features and target](Variables-and-Target.md).
