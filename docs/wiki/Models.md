# Models

There are two models:

- **Price model (regression)** for the seller: predicts the fair price of a car (target `log_price`).
- **Deal model (classification)** for the buyer: predicts the deal class (good deal, fair or overpriced) from the car and the asking price.

All models are trained on the real training cars (128,916) and checked on the same real test cars (32,229), which they never saw during training.
The features are on [Variables, features and target](Variables-and-Target.md).

## 1. First models and baselines

`code_09_train_models.py`, results in `docs/models/model_comparison.csv`.
Linear Regression and a Bayesian classifier (Naive Bayes) are the recommended starting points. Gradient boosting is tried as a stronger model.
A baseline is a very simple rule that every model must beat.

**Price model:**

| Model | MAE (EUR) | Median error (%) | R² (log price) |
|---|---|---|---|
| Baseline: always the median price | 13,571 | 38.4 | -0.007 |
| Linear Regression | 3,073 | 9.0 | 0.948 |
| Gradient Boosting | 2,840 | 7.7 | 0.956 |

**Deal model:**

| Model | Accuracy | Macro F1 |
|---|---|---|
| Baseline: always "fair" | 0.662 | 0.266 |
| Naive Bayes (Bernoulli) | 0.605 | 0.363 |
| Logistic Regression | 0.736 | 0.582 |
| Gradient Boosting | 0.787 | 0.673 |

- MAE = mean absolute error: on average the estimate is this many euros off.
- Median error = half of the test cars are estimated within this percentage.
- Macro F1 = the average F1 score of the three classes. Accuracy alone is misleading, because "always fair" is already right for 66.2 % of the cars.

Gradient boosting (`HistGradientBoostingRegressor` and `HistGradientBoostingClassifier`) is the best model for both tasks, so it was tuned.

## 2. Tuning

`code_10_tune_evaluate.py` uses `GridSearchCV` with 3-fold cross-validation on the real training cars.
12 settings were tried (results in `docs/models/tuning_price_model.csv` and `tuning_deal_model.csv`):

- learning_rate: 0.05, 0.1, 0.2
- max_leaf_nodes: 31, 63
- max_iter: 300, 600

| Model | Best setting | CV score |
|---|---|---|
| Price model | learning_rate 0.05, max_leaf_nodes 63, max_iter 600 | mean absolute error of log price 0.1068 |
| Deal model | learning_rate 0.1, max_leaf_nodes 63, max_iter 600 | macro F1 0.7837 |

## 3. Final models with and without fake data

With the best settings, each model is trained twice: on the real training cars and on the real plus the fake cars ([Fake data](Fake-Data.md)).
All four are checked on the same real test cars (`docs/models/final_metrics.csv`).

| Model | Trained on | MAE (EUR) | Median error (%) | R² (log price) | Accuracy | Macro F1 |
|---|---|---|---|---|---|---|
| Price | real | 2,646 | 7.2 | 0.9596 | | |
| Price | real + fake | 2,630 | 7.2 | 0.9598 | | |
| Deal | real | | | | 0.8617 | 0.8127 |
| Deal | real + fake | | | | 0.8668 | 0.8213 |

- Tuning made both models better than the first gradient-boosting models (MAE 2,840 -> 2,646 EUR, macro F1 0.673 -> 0.8127).
- With fake data, the price model is almost the same (16 EUR lower MAE). The deal model is a bit better (accuracy +0.0051, macro F1 +0.0086).

## 4. Error analysis

**Price model (real data): estimate vs real price**

![Price model: estimate vs real price](images/price_estimate_vs_real.png)

Error by car age (real test cars):

| Car age | Test cars | MAE (EUR) | Median error (%) |
|---|---|---|---|
| 0-3 years | 12,055 | 3,438.9 | 6.1 |
| 4-7 years | 12,010 | 2,580.4 | 6.8 |
| 8-12 years | 5,001 | 1,856.3 | 8.6 |
| 13+ years | 3,163 | 1,122.1 | 15.2 |

The error in percent is much higher for cars older than 13 years. The chatbot tells the user this for old cars.

**Deal model (real data): confusion matrix**

![Deal model: confusion matrix](images/deal_confusion_matrix.png)

| Class | Precision | Recall | F1 | Test cars |
|---|---|---|---|---|
| good deal | 0.866 | 0.670 | 0.755 | 5,016 |
| fair | 0.858 | 0.950 | 0.902 | 21,350 |
| overpriced | 0.874 | 0.706 | 0.781 | 5,863 |

From `docs/models/deal_error_analysis.csv` (real data):

- 4,458 test cars are wrong. 99.2 % of these errors are between neighbour classes (good deal <-> fair or fair <-> overpriced). Only 37 cars (0.8 %) are a good deal predicted as overpriced or the other way round.
- 22.2 % of the test cars have a ratio within ±0.03 of a limit (0.90 or 1.10). Their error rate is 31.0 %. For cars further away from the limits it is 8.9 %.

So most errors happen near the limits, where a few hundred euros change the class.
That is why the app shows a note when the deal model and the price model disagree.

## 5. The 4 joblib files

| File | Model | Trained on |
|---|---|---|
| `models/price_model_real.joblib` | price model | real data |
| `models/price_model_with_fake.joblib` | price model | real + fake data |
| `models/deal_model_real.joblib` | deal model | real data |
| `models/deal_model_with_fake.joblib` | deal model | real + fake data |

The app loads them with `joblib.load`. The chatbot uses the models trained on real data, the Buyer and Seller pages can use both (switch in the sidebar).
