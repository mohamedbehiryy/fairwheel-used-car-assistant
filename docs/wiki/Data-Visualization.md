# Visualization of the data

The charts are made by `code_05_eda.py` from the 241,526 cleaned offers and saved in `docs/eda/`.
The histograms, the line graph and the box plot of the price are on [Statistical analysis](Statistical-Analysis.md).

## Price vs mileage

![Price vs mileage](images/03_price_vs_mileage.png)

This chart uses a random sample of 5,000 offers.
Cars with more mileage are cheaper, but the spread of prices is large at every mileage.

## Offers of the 15 most common brands

![Number of offers of the 15 most common brands](images/04_offers_top15_brands.png)

The brands are very unbalanced.
Volkswagen has 32,668 offers, Mini as number 15 has 4,254.
The models may be less exact for rare brands.

## Median price of the 15 most common brands

![Median price of the 15 most common brands](images/05_median_price_top15_brands.png)

Toyota (23,990 EUR), Audi (22,990 EUR) and Mercedes-Benz (21,980 EUR) have the highest median price.
Opel (13,980 EUR) and Fiat (14,390 EUR) have the lowest.
The brand alone moves the price a lot, so it is an important feature.

## Median price by fuel type

![Median price by fuel type](images/06_median_price_by_fuel.png)

Diesel Hybrid (41,700 EUR), Hybrid (30,880 EUR) and Electric (29,990 EUR) cars have the highest median price.
Petrol (17,990 EUR) and Diesel (19,900 EUR) cars, which are most of the offers, are cheaper.
Some fuel types have very few offers, for example Ethanol (10) and Hydrogen (79), so their median is not reliable.
That is why Hydrogen, Ethanol and Other are put into one group "Other" (see [Data transformation](Data-Transformation.md)).

## Correlation heatmap

![Correlation of the numeric features](images/07_correlation_heatmap.png)

| Feature | Correlation with price |
|---|---|
| power_kw | 0.713 |
| year | 0.399 |
| mileage_in_km | -0.386 |

Power has the strongest link with the price.
Year and mileage have a correlation of -0.732, so older cars usually have more mileage. The two features share a lot of information.
