"""Seller: enter the car details and get a fair asking price (price model)."""
import streamlit as st

from src.assistant import car_form, choose_training_data, estimate_price, median_error

st.title("Seller: what is my car worth?")
training_data = choose_training_data()
car = car_form(training_data)

price = estimate_price(car, training_data)
st.metric("Fair price", f"{price:,.0f} EUR")

# Half of the real test cars were estimated within the median error, so this
# range is a realistic asking price, not an exact value.
error = median_error(training_data) / 100
st.write(f"Realistic asking price: **{price * (1 - error):,.0f} – {price * (1 + error):,.0f} EUR**")
st.caption(f"Price model trained on {training_data.lower()}. For half of the real test cars "
           f"the estimate was less than {error:.1%} off.")
