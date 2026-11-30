# Fake data

The fake data is made by `code_08_fake_data.py` and saved as `data/fake-data.csv`.
The numbers on this page come from the output of this script.

## How it was made

Every fake car starts from a real car of the **training** part (a template).
So brand, model, fuel type, transmission and power always form a combination that really exists.
The test part is never used, so the models are always checked on real cars only.

1. **Value loss per year:** from the real training data, the median log price of 0-year-old cars minus that of 15-year-old cars, divided by 15. The result is 0.118, so a car loses about 11.2 % of its value per year.
2. **Templates:** 20,000 random real training cars (the same car can be picked more than once).
3. **Year:** changed by -1, 0 or +1 (not newer than 2023).
4. **Mileage:** the km per year of the template (+/- 15 %) times the new age, rounded to 100 km.
5. **Price:** the template price, adjusted for the age change with the value loss from step 1, with +/- 5 % random noise, rounded to 10 EUR.
6. **Colour:** drawn with the colour shares of the real data. The registration month and the offer description come from the Faker library.
7. **Derived columns:** car_age, km_per_year, log_price, mileage band and power band are made exactly like for the real data.
8. **Deal class:** the same rule as for the real data. The reference price is the median of the **real** training cars in the same group, so a fake car is compared with real offers only.

## How much

| Step | Cars |
|---|---|
| Fake cars made | 20,000 |
| In a group with at least 5 real cars | 14,716 |
| Removed (ratio below 0.5 or above 2.0) | 63 |
| **Saved in `data/fake-data.csv`** | **14,653** |

The real training data has 128,916 cars, so real + fake training data has 143,569 cars.

## Is the fake data realistic?

**Median values:**

| | Real | Fake |
|---|---|---|
| car_age | 4.0 | 4.0 |
| mileage_in_km | 52,637 | 43,000 |
| km_per_year | 10,802.8 | 10,100.0 |
| power_kw | 110 | 110 |
| price_in_euro | 21,490 | 21,720 |

**Deal classes (% of cars):**

| Class | Real | Fake |
|---|---|---|
| fair | 66.2 | 55.5 |
| overpriced | 18.2 | 23.5 |
| good deal | 15.6 | 21.0 |

**Correlation with the price:**

| Feature | Real | Fake |
|---|---|---|
| car_age | -0.400 | -0.375 |
| mileage_in_km | -0.364 | -0.334 |
| power_kw | 0.757 | 0.762 |

Age, power and price are very close to the real data, and the correlations with the price are almost the same.
The fake cars have less mileage, and more of them are good deals or overpriced. A likely reason is the random price noise (+/- 5 %), which moves some cars over the 0.90 and 1.10 limits.

## How it is used

Each model is trained twice: on the real training cars, and on the real plus the fake cars.
Both versions are checked on the same real test cars. The results are on [Models](Models.md).
In the app, the sidebar switch "Model trained on" chooses the version.
