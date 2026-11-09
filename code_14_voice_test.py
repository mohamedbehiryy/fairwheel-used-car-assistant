"""Voice test for FairWheel (UC16): records 5 seconds from the microphone, prints the
text and speaks the chatbot's answer.

Run with: .venv/bin/python code_14_voice_test.py
"""
import logging

import pyttsx3
import speech_recognition as sr

from src.chat_bot import new_state, reply
from src.voice import speech_to_text

# Without a running app Streamlit warns about its cache; not important here.
logging.getLogger("streamlit").setLevel(logging.ERROR)

recognizer = sr.Recognizer()
with sr.Microphone() as source:
    recognizer.adjust_for_ambient_noise(source, duration=0.5)
    print("Speak now (5 seconds), for example: What does a 2018 Golf cost on average?")
    audio = recognizer.record(source, duration=5)

text = speech_to_text(audio.get_wav_data())
print("You said:", text)
if text is None:
    answer = "Sorry, I couldn't understand that. Please try again."
else:
    answer = reply(new_state(), text)["text"]
print("FairWheel:", answer)

engine = pyttsx3.init()
engine.say(answer)
engine.runAndWait()
