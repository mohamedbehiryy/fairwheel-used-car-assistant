# Streamlit app

The app is started with `streamlit run app.py`.
`app.py` lists the pages with `st.navigation` and opens the Chat page first.
The app has six pages: the five pages the course asks for (one chatbot page, two model pages, two data pages) and an About page.

| Group in the sidebar | Page | File |
|---|---|---|
| FairWheel | Chat | `pages/5_Chatbot.py` |
| Models | Buyer: deal model | `pages/4_Buyer.py` |
| Models | Seller: price model | `pages/3_Seller.py` |
| Data | Real data | `pages/1_Real_data.py` |
| Data | Fake data | `pages/2_Fake_data.py` |
| Info | About | `pages/6_About.py` |

## Chat

A rule-based chatbot (no language model) for buyers and sellers.
The user types a car in normal words, for example "Golf 2018, 60,000 km, 16,000 €".
The bot asks for missing details and then answers with the trained models (real data) or with real offers from `data/lookup-cars.csv.gz`.

- Text input: `st.chat_input`
- Buttons: "Check an offer", "Price my car" and "How does this work?" at the start; after an answer, buttons for the next question (for example "Cheaper similar cars")
- Result cards: a coloured box (`st.success` good deal, `st.info` fair, `st.warning` overpriced) and one `st.metric` per number
- Tables (`st.dataframe`) for cheaper similar cars and for comparing two offers
- "Start over" in the sidebar
- Voice input: `st.audio_input` ("Speak your question") under the chat
- Voice output: `st.sidebar.toggle` "Read answers aloud" (off at the start) and `st.audio` to play the answer

The dialog logic is in `src/chat_bot.py`, `src/chat_parser.py` and `src/chat_answers.py`.

### Voice (UC16)

The recording from `st.audio_input` goes to Google speech recognition (US English), so this needs an internet connection.
The recognised words go through the same `reply()` function as typed text, so every use case works by voice, and typing always works as a fallback.
If "Read answers aloud" is on, pyttsx3 turns the text of the answer into a WAV file that the page plays once.
The code is in `src/voice.py`. `code_14_voice_test.py` tests the microphone without the app.

pyttsx3 needs two fixes on macOS:

- In Streamlit, pyttsx3 runs in a thread, and there macOS keeps writing the sound file after `runAndWait()` returns, so `text_to_speech` waits until the file size stops changing.
- macOS writes an AIFF file, even though the file name ends in `.wav`, and its header gives the type "twos", which means plain uncompressed 16-bit sound, the same as the type "NONE". The `aifc` module that SpeechRecognition uses to read AIFF does not accept "twos" and stops with "unsupported compression type", so `src/voice.py` changes only this type in the file header to "NONE" (the file name stays the same) and then lets SpeechRecognition turn the sound into WAV, which every browser can play.

## Buyer: deal model

The buyer enters a car and its asking price. The page shows the deal class from the deal model, and the fair price from the price model as a second opinion.
If the two models disagree, a note says so.

## Seller: price model

The seller enters a car. The page shows the fair price and a realistic asking price range (fair price ± the median error of the price model on the test cars, 7.2 % for the real-data model).

## Input widgets (Buyer and Seller pages)

| Value | Widget |
|---|---|
| Model trained on (real data / real + fake data) | `st.sidebar.radio` |
| Brand, model, fuel type, transmission, colour | `st.selectbox` |
| First registration year, mileage, power, asking price | `st.number_input` |

- The model list only shows the models of the chosen brand, the most offered first.
- The default values are the typical values of the chosen model (`data/car-options.csv`).
- For electric cars the transmission is fixed to "Automatic".
- Warnings: for a rare model, for a power outside half to double the typical power, and for more than 60,000 km a year.

## Real data

5,000 random real training offers (`data/real-data-sample.csv`).

- Filters: brands (`st.multiselect`) and first registration years (`st.slider`)
- The offers as a table
- Statistics: `describe()` of price, year, mileage and power (5-number summary, mean and standard deviation)
- Histogram of the price, line chart of the median price by year, bar chart of the deal classes

## Fake data

The 14,653 fake offers (`data/fake-data.csv`) as a table, compared with the real sample:

- Median values (real vs fake)
- Deal class shares (bar chart)
- Median price by car age (line chart)

## About

What the app does, the list of pages, and the test results of the models (median error of the price model, share of correct classes of the deal model).
