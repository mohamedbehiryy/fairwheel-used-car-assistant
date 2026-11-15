"""Model development: compare baselines and models for both tasks.

Regression (seller): predict the fair price of a car from its details.
Classification (buyer): predict the deal class (good deal / fair / overpriced)
from the car details plus the asking price.

All models are trained on the real training cars and checked on the same real
test cars. Linear Regression and Naive Bayes are the recommended starting
points; gradient boosting is tried as a stronger model.

Reads data/transformed-data.csv, writes docs/models/model_comparison.csv.
Run with: .venv/bin/python code_09_train_models.py
"""
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score
from sklearn.naive_bayes import BernoulliNB
from sklearn.pipeline import Pipeline

from src.features import (
    CATEGORICAL_FEATURES, CLASSIFIER_NUMERIC_FEATURES, NUMERIC_FEATURES,
    build_preprocessor, build_tree_preprocessor,
)

SEED = 42
Path("docs/models").mkdir(parents=True, exist_ok=True)

data = pd.read_csv("data/transformed-data.csv", index_col=0, low_memory=False)
train = data[data["split"] == "train"].drop(columns="split")
test = data[data["split"] == "test"].drop(columns="split")
print(f"Train:{len(train):,} real cars | Test: {len(test):,} real cars")


def regression_scores(name, predicted_log_price, seconds):
    """MAE in euros is easy to explain: 'on average the estimate is X EUR off'."""
    predicted_price = np.exp(predicted_log_price)
    true_price = test["price_in_euro"]
    return {
        "task": "regression", "model": name,
        "MAE (EUR)": round(mean_absolute_error(true_price, predicted_price)),
        "median error (%)": round(100 * np.median(np.abs(predicted_price - true_price) / true_price), 1),
        "R2 (log price)": round(r2_score(test["log_price"], predicted_log_price), 3),
        "train time (s)": round(seconds, 1),
    }


def classification_scores(name, predicted_class, seconds):
    """Accuracy alone is misleading because most cars are 'fair', so macro F1 is shown too
    (the average F1 of the three classes, every class counts the same)."""
    return {
        "task": "classification", "model": name,
        "accuracy": round(accuracy_score(test["deal_class"], predicted_class), 3),
        "macro F1": round(f1_score(test["deal_class"], predicted_class, average="macro"), 3),
        "train time (s)": round(seconds, 1),
    }


results = []

# ---------------------------------------------------------------- Regression
print("\n--- Regression: fair price (target log_price) ---")
reg_x = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Baseline: always guess the median training price. Every model must beat it.
median_log_price = np.full(len(test), np.log(train["price_in_euro"].median()))
results.append(regression_scores("Baseline: median price", median_log_price, 0))

regression_models = {
    "Linear Regression": Pipeline([("prep", build_preprocessor()), ("model", LinearRegression())]),
    "Gradient Boosting": Pipeline([
        ("prep", build_tree_preprocessor()),
        ("model", HistGradientBoostingRegressor(categorical_features=CATEGORICAL_FEATURES, random_state=SEED)),
    ]),
}
for name, model in regression_models.items():
    start = time.time()
    model.fit(train[reg_x], train["log_price"])
    results.append(regression_scores(name, model.predict(test[reg_x]), time.time() - start))
    print(f"   {name}: done")

# ------------------------------------------------------------ Classification
print("\n--- Classification: deal class (car details + asking price) ---")
clf_x = CLASSIFIER_NUMERIC_FEATURES + CATEGORICAL_FEATURES

classification_models = {
    # Baseline: always answer the most frequent class ("fair").
    "Baseline: always 'fair'": DummyClassifier(strategy="most_frequent"),
    # Bayesian classifier (recommended start). BernoulliNB works with the
    # one-hot (0/1) columns; scaled numbers are turned into "above/below average".
    "Naive Bayes (Bernoulli)": Pipeline([
        ("prep", build_preprocessor(CLASSIFIER_NUMERIC_FEATURES)), ("model", BernoulliNB()),
    ]),
    "Logistic Regression": Pipeline([
        ("prep", build_preprocessor(CLASSIFIER_NUMERIC_FEATURES)),
        ("model", LogisticRegression(max_iter=2000)),
    ]),
    "Gradient Boosting": Pipeline([
        ("prep", build_tree_preprocessor(CLASSIFIER_NUMERIC_FEATURES)),
        ("model", HistGradientBoostingClassifier(categorical_features=CATEGORICAL_FEATURES, random_state=SEED)),
    ]),
}
for name, model in classification_models.items():
    start = time.time()
    model.fit(train[clf_x], train["deal_class"])
    results.append(classification_scores(name, model.predict(test[clf_x]), time.time() - start))
    print(f"   {name}: done")

# ------------------------------------------------------------------- Results
table = pd.DataFrame(results)
print("\n=== Results on the real test cars ===")
columns = {
    "regression": ["model", "MAE (EUR)", "median error (%)", "R2 (log price)", "train time (s)"],
    "classification": ["model", "accuracy", "macro F1", "train time (s)"],
}
for task, cols in columns.items():
    print(f"\n{task.capitalize()}:")
    print(table.loc[table["task"] == task, cols].to_string(index=False))

table.to_csv("docs/models/model_comparison.csv", index=False)
print("\nSaved docs/models/model_comparison.csv")
