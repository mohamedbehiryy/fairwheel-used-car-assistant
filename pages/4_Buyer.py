"""Buyer: car details + asking price -> deal class (deal model), plus the fair price."""
import streamlit as st

from src.assistant import car_form, choose_training_data, class_from_ratio, estimate_price, rate_offer

# A colour for each answer, so the result can be seen at a glance.
SHOW = {"good deal": st.success, "fair": st.info, "overpriced": st.error}

st.title("Buyer: is this offer a good deal?")
training_data = choose_training_data()
car = car_form(training_data)
asking_price = st.number_input("Asking price (EUR)", 500, 300_000, 15_000, step=500)

deal_class = rate_offer(car, asking_price, training_data)
SHOW[deal_class](f"This offer is **{deal_class}**.")

# Second opinion: the price model estimates the fair price without knowing the
# asking price, so the buyer sees how big the difference is in euros.
fair_price = estimate_price(car, training_data)
ratio = asking_price / fair_price
st.metric("Estimated fair price", f"{fair_price:,.0f} EUR",
          delta=f"asking price {ratio - 1:+.0%}", delta_color="inverse")

# The two models are trained separately and can disagree near the limits.
if class_from_ratio(ratio) != deal_class:
    st.caption(f"Note: compared with the estimated fair price alone the offer would be "
               f"'{class_from_ratio(ratio)}'. The offer is close to a limit, so check it carefully.")
st.caption(f"Both models trained on {training_data.lower()}.")
