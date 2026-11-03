"""Buyer: car details + asking price -> deal class (deal model), plus the fair price."""
import streamlit as st

from src.assistant import (
    MODELS_DISAGREE, car_form, choose_training_data, class_from_ratio, estimate_price, rate_offer,
)

SHOW = {"good deal": st.success, "fair": st.info, "overpriced": st.warning}

st.title("Buyer: is this offer a good deal?")
training_data = choose_training_data()
car = car_form(training_data)
asking_price = st.number_input("Asking price (EUR)", 500, 300_000, 15_000, step=500)

deal_class = rate_offer(car, asking_price, training_data)
SHOW[deal_class](f"This offer is **{deal_class}**.")

# Second opinion: the price model estimates the fair price without knowing the asking price.
fair_price = estimate_price(car, training_data)
ratio = asking_price / fair_price
st.metric("Estimated fair price", f"{fair_price:,.0f} EUR",
          delta=f"asking price {ratio - 1:+.0%}", delta_color="off")

# The two models are trained separately and can disagree near the limits.
if class_from_ratio(ratio) != deal_class:
    st.caption(f"Note: compared with the estimated fair price alone the offer would be "
               f"'{class_from_ratio(ratio)}'. {MODELS_DISAGREE}")
st.caption(f"Both models trained on {training_data.lower()}.")
