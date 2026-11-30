# Data transformation

The transformations are in `src/features.py`, so the training scripts and the app transform a car in exactly the same way.
The numbers come from `code_07_features.py`.

## Categorical values -> numbers

**One-hot encoding** (for Linear Regression, Logistic Regression and Naive Bayes):
every category gets its own 0/1 column (`OneHotEncoder`).
Categories that appear fewer than 20 times are put into one "infrequent" column, so rare models do not each get their own column.
A category the model has never seen (for example typed by a user) also goes into that column.

| Feature | One-hot columns |
|---|---|
| brand | 40 |
| model | 487 |
| fuel_type | 8 |
| transmission_type | 3 |
| color | 14 |

With the 4 numeric features this gives 556 columns.

**Ordinal (label) encoding** (for the gradient-boosting models, which are the final models):
every category gets a number (`OrdinalEncoder`), and the model is told that these columns are categories.
The model can handle at most 255 categories per column, so only the 249 most frequent values are kept and all others go into one "infrequent" group.
Unknown or missing values get -1.

**Rare fuel types:** Hydrogen, Ethanol and Other have too few offers, so they are put into one group "Other".

## Numeric values

**Scaling:** for the linear models and Naive Bayes, the numeric features are scaled with `StandardScaler` (mean 0, standard deviation 1), so power (kW) and mileage (km) are on the same range.
Tree models do not need scaling, so the numbers are passed through unchanged.

**New attributes:**

- `car_age` = 2023 - year (the data was collected in 2023). A car cannot be younger than 0 years.
- `km_per_year` = mileage_in_km / car_age. Cars from 2023 count as 1 year old, so there is no division by 0. It shows how hard a car was used.

| | car_age | km_per_year |
|---|---|---|
| mean | 5.5 | 11,473.0 |
| min | 0 | 0 |
| 25 % | 2 | 6,496.7 |
| median | 4 | 10,816.7 |
| 75 % | 8 | 15,625.0 |
| max | 28 | 122,500.0 |

(161,145 labelled offers)

**log_price** = log(price_in_euro). Prices are right-skewed. The skewness is 4.658 for the price and -0.445 for log(price) (0 = symmetric), so log(price) suits a regression model better.
The price model predicts log_price, the deal model gets the asking price as log_price.

**Binning:** mileage and power are put into bands (for example 50-100k km, 101-125 kW) to find groups of similar cars for the deal class (see [Variables, features and target](Variables-and-Target.md)). The bands are not used as model features.

**Missing values** are filled with the median (numbers) or the most frequent value (categories), see [Missing values](Missing-Values.md).

## Text data

The text columns are not used as features:

- `offer_description` is a short title (median 38 characters). `code_03_condition_keywords.py` counted damage words in it, but only 124 offers have one. No stop words are removed and no word counts are made, because the titles contain too little information.
- The fuel consumption columns are text with units (for example "5,2 l/100 km", "174 g/km"). They are not converted.

## Date data

- `registration_date` is month/year text (for example "10/1995"). It is not used, because `year` has the same information.
- The year is turned into a duration: `car_age` (see above).

## Train/test split

`code_07_features.py` splits the 161,145 labelled offers 80/20 with a fixed random seed.
The split is stratified by deal class, so both parts have the same class shares.

| Part | Offers | fair | overpriced | good deal |
|---|---|---|---|---|
| train | 128,916 | 66.2 % | 18.2 % | 15.6 % |
| test | 32,229 | 66.2 % | 18.2 % | 15.6 % |

The scaling, encoding and filling values are learned on the training part only, so no information from the test cars leaks into the models.
