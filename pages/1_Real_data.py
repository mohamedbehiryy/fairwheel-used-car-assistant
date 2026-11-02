"""Real data: a random sample of the real offers (made by code_11_app_data.py)."""
import matplotlib.pyplot as plt
import streamlit as st

from src.assistant import DEAL_CLASSES, brand_names, dataset_size, load_csv

df = load_csv("data/real-data-sample.csv")
names = brand_names()

st.title("Real data")
st.write(f"A random sample of {len(df):,} real used-car offers from AutoScout24, taken from the "
         f"cleaned and labelled training data ({dataset_size('real training cars'):,} offers).")

# Filters: an empty brand list means all brands.
left, right = st.columns(2)
brands = left.multiselect("Brand", names.index, format_func=names.get)
years = right.slider("First registration year", 1995, 2023, (1995, 2023))
shown = df[df["year"].between(*years)]
if brands:
    shown = shown[shown["brand"].isin(brands)]

st.write(f"**{len(shown):,} offers**")
if shown.empty:
    st.warning("No offers match the filters.")
    st.stop()
st.dataframe(shown, hide_index=True)

# The 5-number summary (min, 25 %, median, 75 %, max) plus mean and spread.
st.subheader("Statistics")
st.dataframe(shown[["price_in_euro", "year", "mileage_in_km", "power_kw"]].describe().round(0))

st.subheader("Price distribution")
# Prices are right-skewed, so the few cars above 100,000 EUR are left out to
# keep the main part readable.
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.hist(shown["price_in_euro"], bins=50, range=(0, 100_000))
ax.set_xlabel("Price (EUR)")
ax.set_ylabel("Number of offers")
st.pyplot(fig)
st.caption(f"{(shown['price_in_euro'] > 100_000).sum()} offers above 100,000 EUR are not shown.")

st.subheader("Median price by year")
st.line_chart(shown.groupby("year")["price_in_euro"].median(), x_label="Year", y_label="Median price (EUR)")

st.subheader("Deal classes")
st.bar_chart(shown["deal_class"].value_counts().reindex(DEAL_CLASSES), x_label="Deal class",
             y_label="Number of offers")
