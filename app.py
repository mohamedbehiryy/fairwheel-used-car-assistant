"""FairWheel: entry file of the Streamlit app.

Start with: streamlit run app.py
st.navigation lists the pages and opens the chat first. (When st.navigation
is used, Streamlit no longer adds the files in pages/ by itself.)
"""
import streamlit as st

st.set_page_config(page_title="FairWheel", page_icon=":material/directions_car:")

pages = {
    "FairWheel": [st.Page("pages/5_Chatbot.py", title="Chat", icon=":material/chat:", default=True)],
    "Models": [
        st.Page("pages/4_Buyer.py", title="Buyer: deal model", icon=":material/sell:"),
        st.Page("pages/3_Seller.py", title="Seller: price model", icon=":material/euro:"),
    ],
    "Data": [
        st.Page("pages/1_Real_data.py", title="Real data", icon=":material/table:"),
        st.Page("pages/2_Fake_data.py", title="Fake data", icon=":material/science:"),
    ],
    "Info": [st.Page("pages/6_About.py", title="About", icon=":material/info:")],
}
st.navigation(pages).run()
