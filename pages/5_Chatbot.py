"""FairWheel chat: shows the messages, result cards and buttons; the dialog logic is in src/chat_bot.py."""
import streamlit as st

from src.chat_bot import EXAMPLE, new_state, reply
from src.voice import speech_to_text, text_to_speech

QUICK_STARTS = ["Check an offer", "Price my car", "How does this work?"]
SHOW = {"good deal": st.success, "fair": st.info, "overpriced": st.warning}


def show_card(card):
    """Coloured box with verdict and title, one metric per number, the assumed values below."""
    box = SHOW.get(card["verdict"], st.info)
    if card["verdict"]:
        box(f"**{card['verdict'].capitalize()}** · {card['title']}")
    else:
        box(card["title"])
    columns = st.columns(len(card["numbers"]))
    for column, (label, value) in zip(columns, card["numbers"]):
        column.metric(label, value)
    if card["assumed"]:
        st.caption(card["assumed"])


st.title("FairWheel")
st.caption("Know the fair price before you buy or sell.")

# The conversation lives in st.session_state, so it survives Streamlit's reruns.
start_over = st.sidebar.button("Start over")
read_aloud = st.sidebar.toggle("Read answers aloud")
if start_over or "chat" not in st.session_state:
    st.session_state.chat = new_state()
state = st.session_state.chat

for message in state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message.get("card"):
            show_card(message["card"])
        if message.get("table"):
            st.dataframe(message["table"], hide_index=True)

# UC16: read the newest answer aloud once (it was remembered before st.rerun()).
to_speak = st.session_state.pop("to_speak", None)
if read_aloud and to_speak:
    sound = text_to_speech(to_speak)
    if sound:
        st.audio(sound, format="audio/wav", autoplay=True)

# Buttons send their text like a typed message: quick starts first, then follow-ups.
if len(state["messages"]) == 1:
    buttons = QUICK_STARTS
else:
    buttons = state["messages"][-1].get("follow_ups", [])
clicked = None
if buttons:
    for column, label in zip(st.columns(len(buttons)), buttons):
        # The message number is in the key, so each answer gets its own buttons.
        if column.button(label, key=f"button {len(state['messages'])} {label}"):
            clicked = label

# UC16: a spoken question. Each recording is used only once, not again on every rerun.
recording = st.audio_input("Speak your question")
heard = None
if recording and recording.file_id != st.session_state.get("last_recording"):
    st.session_state.last_recording = recording.file_id
    heard = speech_to_text(recording.getvalue())
    if heard is None:
        st.warning("Sorry, I couldn't understand that – please type it.")

# Typed text, a button and a transcript all go through the same reply().
text = st.chat_input(f"Describe a car, e.g. {EXAMPLE}") or clicked or heard
if text:
    answer = reply(state, text)
    st.session_state.to_speak = answer["text"]
    st.rerun()
