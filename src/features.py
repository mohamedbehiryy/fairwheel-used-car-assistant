"""Feature engineering for the used-car models.

This file is reused by the training scripts and by the Streamlit app, so a car
entered by the user is transformed exactly like the training data.
"""
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

# The data was collected in 2023.
REFERENCE_YEAR = 2023
# Oldest first-registration year in the cleaned data (code_04_clean_data.py).
FIRST_YEAR = 1995
# Too few offers to learn from, so they are merged into one "Other" group.
RARE_FUELS = ["Hydrogen", "Ethanol", "Other"]

NUMERIC_FEATURES = ["car_age", "mileage_in_km", "km_per_year", "power_kw"]
CATEGORICAL_FEATURES = ["brand", "model", "fuel_type", "transmission_type", "color"]

# Price model (seller): the car details only.
REGRESSION_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
# Deal model (buyer): the car details plus the asking price, because a good
# deal or an overpriced offer can only be recognised by comparing the price
# with the car. log_price is used because prices are strongly skewed.
CLASSIFIER_NUMERIC_FEATURES = NUMERIC_FEATURES + ["log_price"]
CLASSIFIER_FEATURES = CLASSIFIER_NUMERIC_FEATURES + CATEGORICAL_FEATURES


def add_features(df):
    """Return a copy of df with car_age, km_per_year and grouped fuel types."""
    df = df.copy()
    # Age is easier to read than the year and keeps working when the reference
    # year changes. A car cannot be younger than 0 years.
    df["car_age"] = (REFERENCE_YEAR - df["year"]).clip(lower=0)
    # Mileage per year shows how hard a car was used. Cars from this year
    # count as 1 year old, so there is no division by 0.
    df["km_per_year"] = df["mileage_in_km"] / df["car_age"].clip(lower=1)
    df["fuel_type"] = df["fuel_type"].replace(RARE_FUELS, "Other")
    return df


def build_preprocessor(numeric_features=NUMERIC_FEATURES):
    """Return an unfitted ColumnTransformer for linear models and Naive Bayes.

    Numeric features are scaled, categorical features are one-hot encoded.
    """
    # The median is not pulled by outliers. Scaling puts power (kW) and
    # mileage (km) on the same range, which linear models need.
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    # Categories seen fewer than 20 times are merged into one "infrequent"
    # column, so rare models do not each get their own column. A category the
    # model has never seen (e.g. typed by the user) goes into that column too.
    categorical = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=20)),
    ])
    return ColumnTransformer([
        ("num", numeric, numeric_features),
        ("cat", categorical, CATEGORICAL_FEATURES),
    ])


def build_tree_preprocessor(numeric_features=NUMERIC_FEATURES):
    """Return an unfitted ColumnTransformer for the gradient-boosting models.

    Tree models do not need scaling or one-hot encoding: each category gets a
    number (ordinal encoding) and the model is told that these columns are
    categories. The model can handle at most 255 categories per column, so only
    the 249 most frequent values are kept and all others go into one
    "infrequent" group. Unknown or missing values get -1. Numeric columns are
    passed through unchanged (trees only compare values, scale does not matter).
    """
    categorical = OrdinalEncoder(
        handle_unknown="use_encoded_value", unknown_value=-1, encoded_missing_value=-1,
        min_frequency=20, max_categories=250,
    )
    return ColumnTransformer(
        [("cat", categorical, CATEGORICAL_FEATURES), ("num", "passthrough", numeric_features)],
        verbose_feature_names_out=False,
    ).set_output(transform="pandas")
