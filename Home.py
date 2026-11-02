"""Home page of the Used-Car Deal Assistant.

Start with: streamlit run Home.py
The other pages are in pages/; Streamlit lists them in the sidebar automatically.
"""
import streamlit as st

from src.assistant import load_csv

st.set_page_config(page_title="Used-Car Deal Assistant")
st.title("Used-Car Deal Assistant")
st.write(
    "Is a used-car offer worth its price? The assistant estimates the fair price of a car "
    "from real AutoScout24 offers (Germany) and rates an offer as **good deal**, **fair** "
    "or **overpriced** compared with similar cars."
)

st.subheader("Pages")
st.markdown(
    "- **Real data:** the real offers the models learned from\n"
    "- **Fake data:** generated offers and how they compare with the real ones\n"
    "- **Seller:** enter your car and get a fair asking price\n"
    "- **Buyer:** enter a car and its asking price and see if the offer is a good deal\n"
    "- **Chatbot:** ask questions by voice (coming soon)"
)

# The results of code_10_tune_evaluate.py, so users can see how far they can
# trust the estimates.
st.subheader("How good are the models?")
metrics = load_csv("docs/models/final_metrics.csv")
price = metrics[(metrics["model"] == "price") & (metrics["training data"] == "real")].iloc[0]
deal = metrics[(metrics["model"] == "deal") & (metrics["training data"] == "real")].iloc[0]
left, right = st.columns(2)
left.metric("Price model: median error", f"{price['median error (%)']:.1f} %")
right.metric("Deal model: correct classes", f"{deal['accuracy']:.0%}")
st.caption("Checked on 39,601 real test cars the models never saw during training "
           "(models trained on real data).")
