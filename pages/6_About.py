"""About FairWheel: what the app does and how good the models are."""
import streamlit as st

from src.assistant import dataset_size, final_metric
from src.features import REFERENCE_YEAR

st.title("About FairWheel")
st.caption("Know the fair price before you buy or sell.")
st.write(
    f"Is a used-car offer worth its price? FairWheel estimates the fair price of a car from real "
    f"AutoScout24 offers (Germany, {REFERENCE_YEAR}) and rates an offer as **good deal**, **fair** "
    f"or **overpriced** compared with similar cars."
)

st.subheader("Pages")
st.markdown(
    "- **Chat:** describe a car in your own words and ask if an offer is a good deal or what your car is worth\n"
    "- **Buyer: deal model:** enter a car and its asking price and see if the offer is a good deal\n"
    "- **Seller: price model:** enter your car and get a fair asking price\n"
    "- **Real data:** the real offers the models learned from\n"
    "- **Fake data:** generated offers and how they compare with the real ones"
)

# The results of code_10_tune_evaluate.py, so users can see how far they can
# trust the estimates.
st.subheader("How good are the models?")
left, right = st.columns(2)
left.metric("Price model: median error", f"{final_metric('price', 'Real data', 'median error (%)'):.1f} %")
right.metric("Deal model: correct classes", f"{final_metric('deal', 'Real data', 'accuracy'):.0%}")
st.caption(f"Checked on {dataset_size('real test cars'):,} real test cars the models never saw during "
           f"training (models trained on {dataset_size('real training cars'):,} real offers).")
