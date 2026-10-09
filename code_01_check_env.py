"""Environment check for the Assistance Systems project.

Prints the versions of the core libraries and runs a short text-to-speech test.
Run with: .venv/bin/python code_01_check_env.py
"""

import sys

import pandas as pd
import numpy as np
import sklearn
import streamlit as st
import speech_recognition as sr

print("Python version:", sys.version.split()[0])
print("pandas version:", pd.__version__)
print("numpy version:", np.__version__)
print("scikit-learn version:", sklearn.__version__)
print("streamlit version:", st.__version__)
print("SpeechRecognition version:", sr.__version__)

# Text-to-speech test: should be audible through the speakers
try:
    import pyttsx3

    engine = pyttsx3.init()
    engine.say("Environment setup complete. Ready for AI assistance systems.")
    engine.runAndWait()
    print("Text-to-speech test: OK")
except Exception as e:
    print("Text-to-speech test FAILED:", e)
