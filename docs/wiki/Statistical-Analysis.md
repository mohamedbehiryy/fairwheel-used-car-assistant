# Statistical analysis

The numbers come from `describe()` of pandas on `data/cleaned-data.csv` (241,526 offers).
The charts are made by `code_05_eda.py`.

## 5-number summary

| | year | price_in_euro | power_kw | power_ps | mileage_in_km |
|---|---|---|---|---|---|
| count | 241,526 | 241,526 | 241,526 | 241,526 | 241,526 |
| mean | 2016.1 | 24,961.6 | 126.0 | 171.4 | 86,876.4 |
| std | 5.4 | 25,159.4 | 69.9 | 95.1 | 75,733.0 |
| **min** | 1995 | 500 | 25 | 34 | 0 |
| **25 %** | 2013 | 11,900 | 84 | 114 | 27,000 |
| **median** | 2018 | 19,500 | 110 | 150 | 69,551.5 |
| **75 %** | 2020 | 29,850 | 140 | 190 | 128,777.8 |
| **max** | 2023 | 300,000 | 735 | 999 | 999,999 |

The 5-number summary is min, 25 %, median, 75 % and max (in bold).

- The mean price (24,962 EUR) is much higher than the median price (19,500 EUR). A few expensive cars pull the mean up, so the price is right-skewed.
- Half of the offers cost between 11,900 and 29,850 EUR.
- Half of the cars are from 2013 to 2020.
- The minimum and maximum values are the plausibility limits of the cleaning (see [Outliers](Outliers.md)).

## Histogram of the price

![Price distribution](images/01a_price_hist.png)

Three quarters of the offers cost less than 29,850 EUR. A few very expensive cars make a long tail to the right.

![Price distribution on a log scale](images/01b_price_hist_log.png)

On a log scale the price is close to a bell shape.
The skewness of the price is 4.658, the skewness of log(price) is -0.445 (0 = symmetric, from `code_07_features.py` on the 161,145 labelled offers).
That is why the price model predicts log(price) (see [Data transformation](Data-Transformation.md)).

## Line graph: median price per year

![Median offer price per first-registration year](images/08_median_price_by_year_line.png)

The median price goes down from 9,450 EUR (1995) to 2,999 EUR (2002).
From 2002 to 2023 it goes up every year, to 33,900 EUR (2023).
So newer cars are clearly more expensive, but the oldest cars (1995 to 1997) cost more than cars from around 2000.

## Box plot: price per year

![Price by first-registration year](images/02_price_by_year.png)

The box plot shows the spread of the price for every year (the outlier dots are hidden).
The boxes get higher with newer years, like the line graph.
