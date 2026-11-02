"""Fake data: the generated offers (code_08_fake_data.py) compared with the real data."""
import pandas as pd
import streamlit as st

from src.assistant import DEAL_CLASSES, load_csv

st.title("Fake data")
st.write(
    "Every fake offer starts from a real training car, so brand, model, power and fuel type "
    "always fit together. Year (±1), mileage, colour and price (adjusted for age, ±5 % noise) "
    "are changed randomly. The second version of each model is trained on the real plus "
    "these fake offers."
)

fake = load_csv("data/fake-data.csv")
real = load_csv("data/real-data-sample.csv")

st.write(f"**{len(fake):,} fake offers**")
st.dataframe(fake[real.columns], hide_index=True)

# If the fake data is realistic, the typical values should be close to the real ones.
st.subheader("Real vs fake: median values")
cols = ["car_age", "mileage_in_km", "km_per_year", "power_kw", "price_in_euro"]
st.dataframe(pd.DataFrame({"real": real[cols].median(), "fake": fake[cols].median()}))

st.subheader("Deal classes (% of offers)")
shares = pd.DataFrame({
    "real": real["deal_class"].value_counts(normalize=True) * 100,
    "fake": fake["deal_class"].value_counts(normalize=True) * 100,
}).reindex(DEAL_CLASSES)
st.bar_chart(shares, stack=False, x_label="Deal class", y_label="% of offers")

# Cars lose value with age; the fake offers should follow the same curve.
st.subheader("Median price by car age")
by_age = pd.DataFrame({
    "real": real.groupby("car_age")["price_in_euro"].median(),
    "fake": fake.groupby("car_age")["price_in_euro"].median(),
})
st.line_chart(by_age, x_label="Car age (years)", y_label="Median price (EUR)")
