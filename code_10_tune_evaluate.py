"""Hyperparameter tuning, final models with and without fake data, evaluation.

1. GridSearchCV with 3-fold cross-validation finds good settings for the two
   gradient-boosting models (only on the real training cars).
2. With these settings, each model is trained twice: on the real training cars
   and on the real training cars plus the fake cars. All four are checked on
   the same real test cars.
3. Error analysis: where are the models weak? Charts for the Wiki.
4. The four models are saved as joblib files for the Streamlit app.

Reads data/transformed-data.csv and data/augmented-data.csv.
Writes models/*.joblib, docs/models/*.csv and docs/models/*.png.
Run with: .venv/bin/python code_10_tune_evaluate.py   (takes a few minutes)
"""
import time
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")  # save charts to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import (
    ConfusionMatrixDisplay, accuracy_score, classification_report, f1_score,
    mean_absolute_error, r2_score,
)
from sklearn.model_selection import GridSearchCV, KFold, StratifiedKFold
from sklearn.pipeline import Pipeline

from src.features import (
    CATEGORICAL_FEATURES, CLASSIFIER_FEATURES, CLASSIFIER_NUMERIC_FEATURES,
    REGRESSION_FEATURES, build_tree_preprocessor,
)

SEED = 42
CLASSES = ["good deal", "fair", "overpriced"]
Path("models").mkdir(exist_ok=True)
Path("docs/models").mkdir(parents=True, exist_ok=True)

data = pd.read_csv("data/transformed-data.csv", index_col=0, low_memory=False)
train = data[data["split"] == "train"].drop(columns="split")
test = data[data["split"] == "test"].drop(columns="split")
augmented = pd.read_csv("data/augmented-data.csv", low_memory=False)
train_with_fake = augmented.drop(columns="is_fake")
print(f"Train real: {len(train):,} | fake: {augmented['is_fake'].sum():,} | real + fake: {len(train_with_fake):,} "
      f"| Test (real only): {len(test):,}")

# The settings that are tried. learning_rate = how big each correction step is,
# max_leaf_nodes = how detailed one tree may be, max_iter = maximum number of
# trees (early stopping ends training before that when the model stops improving).
PARAM_GRID = {
    "model__learning_rate": [0.05, 0.1, 0.2],
    "model__max_leaf_nodes": [31, 63],
    "model__max_iter": [300, 600],
}


def tune(name, pipeline, x_cols, target, scoring, cv):
    """Run GridSearchCV, print and save every tried setting, return the best pipeline."""
    n_settings = np.prod([len(values) for values in PARAM_GRID.values()])
    print(f"\n--- Tuning: {name} ({n_settings} settings x {cv.n_splits} folds) ---")
    start = time.time()
    search = GridSearchCV(pipeline, PARAM_GRID, scoring=scoring, cv=cv, n_jobs=1)
    search.fit(train[x_cols], train[target])
    cv_table = pd.DataFrame(search.cv_results_)[
        ["param_model__learning_rate", "param_model__max_leaf_nodes", "param_model__max_iter",
         "mean_test_score", "std_test_score", "mean_fit_time"]
    ].sort_values("mean_test_score", ascending=False)
    cv_table.columns = ["learning_rate", "max_leaf_nodes", "max_iter", "mean CV score", "std", "fit time (s)"]
    print(cv_table.round(4).to_string(index=False))
    print(f"Best: {search.best_params_} | CV score {search.best_score_:.4f} | {time.time() - start:.0f} s")
    cv_table.round(4).to_csv(f"docs/models/tuning_{name}.csv", index=False)
    return search.best_estimator_


# ---------------------------------------------------------------- 1. Tuning
price_pipeline = Pipeline([
    ("prep", build_tree_preprocessor()),
    ("model", HistGradientBoostingRegressor(categorical_features=CATEGORICAL_FEATURES, random_state=SEED)),
])
deal_pipeline = Pipeline([
    ("prep", build_tree_preprocessor(CLASSIFIER_NUMERIC_FEATURES)),
    ("model", HistGradientBoostingClassifier(categorical_features=CATEGORICAL_FEATURES, random_state=SEED)),
])
# Regression score: mean absolute error of log price (negative, because
# scikit-learn always maximises). Classification score: macro F1.
price_real = tune("price_model", price_pipeline, REGRESSION_FEATURES, "log_price",
                  "neg_mean_absolute_error", KFold(3, shuffle=True, random_state=SEED))
deal_real = tune("deal_model", deal_pipeline, CLASSIFIER_FEATURES, "deal_class",
                 "f1_macro", StratifiedKFold(3, shuffle=True, random_state=SEED))

# ------------------------------------------- 2. Same settings, with fake data
print("\n--- Training the same models on real + fake data ---")
price_fake = clone(price_real).fit(train_with_fake[REGRESSION_FEATURES], train_with_fake["log_price"])
deal_fake = clone(deal_real).fit(train_with_fake[CLASSIFIER_FEATURES], train_with_fake["deal_class"])


def price_scores(model):
    predicted = np.exp(model.predict(test[REGRESSION_FEATURES]))
    true = test["price_in_euro"]
    return {
        "MAE (EUR)": round(mean_absolute_error(true, predicted)),
        "median error (%)": round(100 * np.median(np.abs(predicted - true) / true), 1),
        "R2 (log price)": round(r2_score(test["log_price"], np.log(predicted)), 4),
    }


def deal_scores(model):
    predicted = model.predict(test[CLASSIFIER_FEATURES])
    return {
        "accuracy": round(accuracy_score(test["deal_class"], predicted), 4),
        "macro F1": round(f1_score(test["deal_class"], predicted, average="macro"), 4),
    }


final = pd.DataFrame([
    {"model": "price", "training data": "real", **price_scores(price_real)},
    {"model": "price", "training data": "real + fake", **price_scores(price_fake)},
    {"model": "deal", "training data": "real", **deal_scores(deal_real)},
    {"model": "deal", "training data": "real + fake", **deal_scores(deal_fake)},
])
print("\n=== Final models on the real test cars ===")
print(final[final["model"] == "price"].dropna(axis=1).to_string(index=False))
print()
print(final[final["model"] == "deal"].dropna(axis=1).to_string(index=False))
final.to_csv("docs/models/final_metrics.csv", index=False)

# -------------------------------------------------------- 3. Error analysis
print("\n--- Error analysis (models trained on real data) ---")
analysis = test.copy()
analysis["predicted_price"] = np.exp(price_real.predict(test[REGRESSION_FEATURES]))
analysis["abs_error"] = (analysis["predicted_price"] - analysis["price_in_euro"]).abs()
analysis["pct_error"] = 100 * analysis["abs_error"] / analysis["price_in_euro"]

analysis["age group"] = pd.cut(analysis["car_age"], [-1, 3, 7, 12, 30],
                               labels=["0-3 years", "4-7 years", "8-12 years", "13+ years"])
analysis["price range"] = pd.cut(analysis["price_in_euro"], [0, 10_000, 20_000, 40_000, 80_000, np.inf],
                                 labels=["< 10k", "10-20k", "20-40k", "40-80k", "> 80k"])
# How often does the model of a car appear in the training data?
model_counts = train["model"].value_counts()
analysis["model frequency"] = pd.cut(analysis["model"].map(model_counts).fillna(0),
                                     [-1, 99, 999, np.inf],
                                     labels=["rare (< 100 offers)", "medium (100-999)", "common (1000+)"])
for group in ["age group", "price range", "model frequency"]:
    print(f"\nPrice error by {group}:")
    print(analysis.groupby(group, observed=True).agg(
        cars=("abs_error", "size"), MAE_EUR=("abs_error", "mean"), median_error_pct=("pct_error", "median"),
    ).round(1).to_string())

deal_predicted = deal_real.predict(test[CLASSIFIER_FEATURES])
print("\nDeal model, per class:")
print(classification_report(test["deal_class"], deal_predicted, labels=CLASSES, digits=3))

# Charts for the Wiki.
fig, ax = plt.subplots(figsize=(6, 6))
sample = analysis.sample(5000, random_state=SEED)
ax.scatter(sample["price_in_euro"], sample["predicted_price"], s=4, alpha=0.3)
ax.plot([500, 300_000], [500, 300_000], color="black", linewidth=1, label="perfect estimate")
ax.set(xscale="log", yscale="log", xlabel="Real price (EUR)", ylabel="Estimated price (EUR)",
       title="Price model: estimate vs real price (5,000 test cars)")
ax.legend()
fig.tight_layout()
fig.savefig("docs/models/price_estimate_vs_real.png", dpi=120)

fig, ax = plt.subplots(figsize=(6, 5))
ConfusionMatrixDisplay.from_predictions(test["deal_class"], deal_predicted, labels=CLASSES,
                                        normalize="true", values_format=".2f", ax=ax, colorbar=False)
ax.set_title("Deal model: share of each real class (rows)")
fig.tight_layout()
fig.savefig("docs/models/deal_confusion_matrix.png", dpi=120)
print("Saved charts: docs/models/price_estimate_vs_real.png, docs/models/deal_confusion_matrix.png")

# ------------------------------------------------------------- 4. Save models
files = {
    "models/price_model_real.joblib": price_real,
    "models/price_model_with_fake.joblib": price_fake,
    "models/deal_model_real.joblib": deal_real,
    "models/deal_model_with_fake.joblib": deal_fake,
}
print()
for path, model in files.items():
    joblib.dump(model, path, compress=3)
    print(f"Saved {path} ({Path(path).stat().st_size / 1e6:.1f} MB)")
