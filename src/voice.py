"""Voice for the FairWheel chat (UC16): speech -> text with SpeechRecognition, text -> speech with pyttsx3."""
import io
import os
import tempfile
import time

import pyttsx3
import speech_recognition as sr

LANG = "en-US"


def speech_to_text(wav_bytes):
    """The words in a WAV recording (Google speech recognition), or None if that does not work."""
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(io.BytesIO(wav_bytes)) as source:
            audio = recognizer.record(source)
        return recognizer.recognize_google(audio, language=LANG)
    except (sr.UnknownValueError, sr.RequestError, ValueError):   # not understood, no internet, bad file
        return None


def text_to_speech(text):
    """The text spoken by pyttsx3 as WAV bytes, or None if that does not work."""
    handle, path = tempfile.mkstemp(suffix=".wav")
    os.close(handle)                               # pyttsx3 opens the file itself
    try:
        engine = pyttsx3.init()
        engine.save_to_file(text, path)
        engine.runAndWait()
        # In a thread (Streamlit) macOS keeps writing after runAndWait(), so wait until the size
        # stops changing. 4096 bytes is only the empty file header.
        size = -1
        for _ in range(50):
            time.sleep(0.2)
            if os.path.getsize(path) == size and size > 4096:
                break
            size = os.path.getsize(path)
        data = open(path, "rb").read()
        # macOS writes AIFF with the type "twos"; it means the same as "NONE", which SpeechRecognition can read.
        if data.startswith(b"FORM"):
            open(path, "wb").write(data.replace(b"twos", b"NONE", 1))
        with sr.AudioFile(path) as source:
            return sr.Recognizer().record(source).get_wav_data()   # WAV plays in every browser
    except Exception:
        return None
    finally:
        if os.path.exists(path):
            os.remove(path)
