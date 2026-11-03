"""Shared code for the Streamlit pages: data and models, the car form, predictions.

Every page uses these functions, so a car entered in the app is prepared
exactly like the training data (add_features from src/features.py) and the
page files stay short.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from src.features import (
    CATEGORICAL_FEATURES, CLASSIFIER_FEATURES, FIRST_YEAR, REFERENCE_YEAR, REGRESSION_FEATURES,
    add_features,
)
# Imported, not typed again, so the app uses exactly the label limits.
from src.labels import GOOD_DEAL_MAX_RATIO, OVERPRICED_MIN_RATIO

# Project folder, so the files are found no matter where streamlit is started.
ROOT = Path(__file__).resolve().parent.parent
# Choice in the sidebar -> part of the joblib file name.
TRAINING_DATA = {"Real data": "real", "Real + fake data": "with_fake"}
DEAL_CLASSES = ["good deal", "fair", "overpriced"]
# Shown when the deal model and the price difference give different classes.
MODELS_DISAGREE = "My two models disagree on this offer, so check it carefully."
# One model name covers weak and strong engine versions (Golf: 55-228 kW for
# 98 % of the offers), so a wide range is normal. Outside half to double the
# typical power it is most likely a typo (only 0.9 % of real offers).
POWER_MIN_FACTOR, POWER_MAX_FACTOR = 0.5, 2.0
# A typical car drives about 11,000 km a year, 99 % of the real offers less
# than 36,000 km. More than 60,000 km a year is most likely a typo.
MAX_KM_PER_YEAR = 60_000
# Lookups in the real offers (chatbot). "Similar" cars are the same model, fuel
# and gearbox, at most one year apart and with at most 20 % more or less mileage.
LOOKUP_FILE = "data/lookup-cars.csv.gz"
SIMILAR_YEARS = 1
SIMILAR_MILEAGE = 0.20


@st.cache_data
def load_csv(path):
    """Read a CSV (path relative to the project folder) only once, not on every click."""
    return pd.read_csv(ROOT / path)


@st.cache_resource
def load_model(task, training_data):
    """Load models/<task>_model_<real|with_fake>.joblib once and keep it in memory."""
    return joblib.load(ROOT / "models" / f"{task}_model_{TRAINING_DATA[training_data]}.joblib")


def brand_names():
    """Stored brand value -> normal spelling, e.g. 'land-rover' -> 'Land Rover'."""
    options = load_csv("data/car-options.csv")
    return options.drop_duplicates("brand").set_index("brand")["brand_name"].sort_values()


def known_models(training_data):
    """Car models the trained models can tell apart.

    The tree models keep only the 249 most frequent car models (see
    build_tree_preprocessor in src/features.py); all others share one
    "infrequent" group. Price and deal model learned the same list, so the
    price model is enough to check.
    """
    encoder = load_model("price", training_data).named_steps["prep"].named_transformers_["cat"]
    i = CATEGORICAL_FEATURES.index("model")
    return set(encoder.categories_[i]) - set(encoder.infrequent_categories_[i])


def dataset_size(name):
    """Number of cars in 'real training cars', 'real test cars' or 'fake cars' (made by code_11)."""
    sizes = load_csv("data/dataset-sizes.csv")
    return int(sizes.loc[sizes["data set"] == name, "cars"].iloc[0])


def choose_training_data():
    """Sidebar switch, so both versions of each model (with and without fake data) can be used."""
    return st.sidebar.radio(
        "Model trained on", list(TRAINING_DATA),
        help=f"Real data: {dataset_size('real training cars'):,} real offers. Real + fake data: "
             f"the same offers plus {dataset_size('fake cars'):,} fake ones.",
    )


def car_form(training_data):
    """Input widgets for the car details. Returns one value per input column."""
    options = load_csv("data/car-options.csv")
    sample = load_csv("data/real-data-sample.csv")
    names = brand_names()
    left, right = st.columns(2)

    brand = left.selectbox("Brand", names.index, format_func=names.get,
                           index=list(names.index).index("volkswagen"))
    # Only the models of the chosen brand, the most offered first.
    models = options[options["brand"] == brand].sort_values("offers", ascending=False)
    model = right.selectbox("Model", models["model"])
    typical = models.set_index("model").loc[model]

    # The default values are the typical values of the chosen model. The model
    # name is part of each key, so the defaults change when another model is chosen.
    year = left.number_input("First registration year", FIRST_YEAR, REFERENCE_YEAR,
                             int(typical["year"]), key=f"year {model}")
    mileage = right.number_input("Mileage (km)", 0, 1_000_000, int(typical["mileage_in_km"]),
                                 step=5_000, key=f"mileage {model}")
    power = left.number_input("Power (kW)", 20, 800, int(typical["power_kw"]),
                              help="1 kW = 1.36 PS", key=f"power {model}")
    # The choices are sorted by how often they appear in the real data.
    fuels = sample["fuel_type"].value_counts().index.tolist()
    fuel = right.selectbox("Fuel type", fuels, index=fuels.index(typical["fuel_type"]),
                           key=f"fuel {model}")
    transmissions = sample["transmission_type"].value_counts().index.tolist()
    # Electric cars have no manual gearbox (98 % of the electric offers are
    # "Automatic"), so the choice is fixed. "Electric" is part of the key, so
    # the box switches to "Automatic" even if "Manual" was chosen before.
    electric = fuel == "Electric"
    transmission = left.selectbox(
        "Transmission", transmissions,
        index=transmissions.index("Automatic" if electric else typical["transmission_type"]),
        disabled=electric, key=f"transmission {model} {electric}",
    )
    colour = right.selectbox("Colour", sample["color"].value_counts().index.tolist())

    car = {
        "brand": brand, "model": model, "year": year, "mileage_in_km": mileage,
        "power_kw": power, "fuel_type": fuel, "transmission_type": transmission, "color": colour,
    }

    # Warnings only: the values are possible, so the user still gets a result,
    # but a typo would give a wrong estimate.
    # The model stays selectable, but the user should know that the models
    # only see it as "one of the rare models".
    if model not in known_models(training_data):
        st.warning("Few offers for this model in the data: the estimate is less reliable.")
    if not POWER_MIN_FACTOR * typical["power_kw"] <= power <= POWER_MAX_FACTOR * typical["power_kw"]:
        st.warning("This power is unusual for this model. Please check the value.")
    # km_per_year is calculated by add_features, exactly like for the models.
    if make_input_row(car)["km_per_year"].iloc[0] > MAX_KM_PER_YEAR:
        st.warning("Very high mileage for the car's age. Please check the value.")

    return car


def make_input_row(car, asking_price=None):
    """One-row table prepared exactly like the training data."""
    row = add_features(pd.DataFrame([car]))
    if asking_price is not None:
        # The deal model was trained with log(price), see src/features.py.
        row["log_price"] = np.log(asking_price)
    return row


def estimate_price(car, training_data):
    """Fair price in EUR. The model predicts log(price), exp() turns it back into euros."""
    row = make_input_row(car)
    return float(np.exp(load_model("price", training_data).predict(row[REGRESSION_FEATURES])[0]))


def rate_offer(car, asking_price, training_data):
    """Deal class of the offer: 'good deal', 'fair' or 'overpriced'."""
    row = make_input_row(car, asking_price)
    return load_model("deal", training_data).predict(row[CLASSIFIER_FEATURES])[0]


def class_from_ratio(ratio):
    """Deal class from asking price / fair price, with the same limits as the labels."""
    if ratio <= GOOD_DEAL_MAX_RATIO:
        return "good deal"
    if ratio >= OVERPRICED_MIN_RATIO:
        return "overpriced"
    return "fair"


def final_metric(task, training_data, column):
    """One test score of the final models, e.g. ('deal', 'Real data', 'accuracy').

    Read from docs/models/final_metrics.csv (made by code_10), so the app always
    shows the scores of the models it really uses.
    """
    metrics = load_csv("docs/models/final_metrics.csv")
    data = "real" if training_data == "Real data" else "real + fake"
    row = metrics[(metrics["model"] == task) & (metrics["training data"] == data)]
    return float(row[column].iloc[0])


def median_error(training_data):
    """Median % error of the price model on the real test cars."""
    return final_metric("price", training_data, "median error (%)")


@st.cache_data
def load_lookup():
    """The cleaned real offers for the chatbot lookups (made by code_11), read only once.

    add_features adds car_age and km_per_year exactly like for the models.
    """
    return add_features(pd.read_csv(ROOT / LOOKUP_FILE))


def offers_for(model, year):
    """All real offers of one model and first-registration year."""
    cars = load_lookup()
    return cars[(cars["model"] == model) & (cars["year"] == year)]


def similar_offers(car):
    """Real offers similar to the car (same model, fuel and gearbox, year and mileage close)."""
    cars = load_lookup()
    mileage = car["mileage_in_km"]
    return cars[
        (cars["model"] == car["model"])
        & (cars["fuel_type"] == car["fuel_type"])
        & (cars["transmission_type"] == car["transmission_type"])
        & cars["year"].between(car["year"] - SIMILAR_YEARS, car["year"] + SIMILAR_YEARS)
        & cars["mileage_in_km"].between(mileage * (1 - SIMILAR_MILEAGE), mileage * (1 + SIMILAR_MILEAGE))
    ]


def typical_km_per_year(model):
    """Median km per year of all real offers of a model."""
    cars = load_lookup()
    return float(cars.loc[cars["model"] == model, "km_per_year"].median())
