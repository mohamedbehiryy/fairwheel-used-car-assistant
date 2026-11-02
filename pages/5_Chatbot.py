"""FairWheel chat: the rule-based chatbot, the first page of the app.

The dialog logic is in src/chat_bot.py, this page only shows the messages
and the result cards.
"""
import html

import streamlit as st

from src.chat_bot import EXAMPLE, euro, new_state, reply
from src.labels import GOOD_DEAL_MAX_RATIO, OVERPRICED_MIN_RATIO

# FairWheel colours: no red, so "overpriced" is a warning, not an alarm.
COLOURS = {"good deal": "#22C55E", "fair": "#3B82F6", "overpriced": "#F59E0B"}
TEAL = "#14B8A6"
QUICK_STARTS = ["Check an offer", "Price my car", "How does this work?"]
# The price scale shows asking price / fair price from 0.6 to 1.4; offers
# outside that range are drawn at the edge.
SCALE_MIN, SCALE_MAX = 0.6, 1.4
CSS = """<style>
.fw-card {background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:14px 18px; margin:4px 0 8px;}
.fw-title {color:#64748B; font-size:0.85rem; margin-bottom:8px;}
.fw-badge {display:inline-block; color:#FFFFFF; font-weight:600; border-radius:999px; padding:2px 12px; font-size:0.85rem;}
.fw-numbers {display:flex; flex-wrap:wrap; gap:28px; margin:12px 0 4px;}
.fw-numbers small {display:block; color:#64748B; font-size:0.75rem;}
.fw-numbers b {font-size:1.15rem; color:#1E2A44;}
.fw-scale {position:relative; display:flex; height:10px; margin:32px 0 4px;}
.fw-scale div {opacity:0.45;}
.fw-scale div:first-child {border-radius:5px 0 0 5px;}
.fw-scale div:nth-child(3) {border-radius:0 5px 5px 0;}
.fw-marker {position:absolute; top:-6px; width:4px; height:22px; margin-left:-2px; background:#1E2A44; border-radius:2px;}
.fw-marker-label {position:absolute; top:-28px; transform:translateX(-50%); font-size:0.75rem; color:#1E2A44; white-space:nowrap;}
.fw-labels {display:flex; font-size:0.75rem; color:#64748B;}
.fw-assumed {color:#64748B; font-size:0.8rem; margin-top:10px;}
</style>"""


def price_scale(ratio):
    """Coloured bar good deal | fair | overpriced with a marker at the asking price."""
    def position(value):
        return (min(max(value, SCALE_MIN), SCALE_MAX) - SCALE_MIN) / (SCALE_MAX - SCALE_MIN) * 100
    # The zone borders are the label limits, so the bar matches the verdicts.
    good, over = position(GOOD_DEAL_MAX_RATIO), 100 - position(OVERPRICED_MIN_RATIO)
    fair = 100 - good - over
    marker = position(ratio)
    return (
        f'<div class="fw-scale"><div style="width:{good}%; background:{COLOURS["good deal"]}"></div>'
        f'<div style="width:{fair}%; background:{COLOURS["fair"]}"></div>'
        f'<div style="width:{over}%; background:{COLOURS["overpriced"]}"></div>'
        f'<span class="fw-marker" style="left:{marker}%"></span>'
        f'<span class="fw-marker-label" style="left:{marker}%">asking price</span></div>'
        f'<div class="fw-labels"><span style="width:{good}%">good deal</span>'
        f'<span style="width:{fair}%; text-align:center">fair</span>'
        f'<span style="width:{over}%; text-align:right">overpriced</span></div>'
    )


def card_html(card):
    """The result card under an answer. One line of HTML, so Markdown does not change it."""
    if card["type"] == "buy":
        difference = card["asking"] - card["fair"]
        badge, colour = card["verdict"].capitalize(), COLOURS[card["verdict"]]
        numbers = [("Fair price", euro(card["fair"])), ("Asking price", f"{card['asking']:,} €"),
                   ("Difference", f"{round(difference, -2):+,.0f} € ({difference / card['fair']:+.0%})")]
        scale = price_scale(card["asking"] / card["fair"])
    else:
        badge, colour = "Fair price", TEAL
        numbers = [("Fair price", euro(card["fair"])),
                   ("Realistic range", f"{euro(card['low'])} – {euro(card['high'])}"),
                   ("Suggested asking price", euro(card["high"]))]
        scale = ""
    boxes = "".join(f"<div><small>{label}</small><b>{value}</b></div>" for label, value in numbers)
    return (
        f'<div class="fw-card"><div class="fw-title">{html.escape(card["title"])}</div>'
        f'<span class="fw-badge" style="background:{colour}">{badge}</span>'
        f'<div class="fw-numbers">{boxes}</div>{scale}'
        f'<div class="fw-assumed">{html.escape(card["assumed"])}</div></div>'
    )


st.markdown(CSS, unsafe_allow_html=True)
st.title("FairWheel")
st.caption("Know the fair price before you buy or sell.")

# The whole conversation (car details, last question, messages) lives in
# st.session_state, so it survives the reruns Streamlit does on every input.
start_over = st.sidebar.button("Start over")
if start_over or "chat" not in st.session_state:
    st.session_state.chat = new_state()
state = st.session_state.chat

for message in state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message.get("card"):
            st.markdown(card_html(message["card"]), unsafe_allow_html=True)

# Quick-start buttons only before the first question; they send their text
# like a typed message, so the bot handles them the same way.
clicked = None
if len(state["messages"]) == 1:
    for column, label in zip(st.columns(len(QUICK_STARTS)), QUICK_STARTS):
        if column.button(label):
            clicked = label
text = st.chat_input(f"Describe a car, e.g. {EXAMPLE}") or clicked
if text:
    reply(state, text)
    st.rerun()
