Behiry, Mohamed

FairWheel – Used-Car Deal Assistant

https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry

https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry/-/wikis/home

# Project description

Buyers of used cars in Germany often cannot tell if an offer has a fair price, and sellers do not know what price to ask.
FairWheel helps both: a regression model estimates the fair price of a car, and a classification model rates an offer as good deal, fair or overpriced compared with similar cars.
Both models are trained on 128,916 real AutoScout24 offers from 2023.
The Streamlit app has six pages: a rule-based chatbot, a buyer page, a seller page, a real-data page, a fake-data page and an About page.
The chatbot answers 15 kinds of questions for buyers and sellers, for example if an offer is a good deal, what to ask for a car, which cars fit a budget or which brand keeps its value best.
The user can also speak to the chatbot, and it can read its answers aloud.

Course: Assistance Systems, Prof. Dr.-Ing. Udo Garmann, Deggendorf Institute of Technology (THD), WS 26/27

# Installation

## Prerequisites

- Python 3.13.16
- macOS only: PyAudio needs PortAudio, so install it first with `brew install portaudio`

Python libraries (the same versions are pinned in `requirements.txt`):

| Library | Version |
|---|---|
| Faker | 40.44.0 |
| joblib | 1.6.0 |
| matplotlib | 3.11.2 |
| numpy | 2.5.3 |
| pandas | 3.0.6 |
| PyAudio | 0.2.14 |
| pyttsx3 | 2.99 |
| scikit-learn | 1.9.1 |
| seaborn | 0.13.2 |
| SpeechRecognition | 3.17.0 |
| streamlit | 1.65.0 |

## Setup

```bash
git clone https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry.git
cd assistant-project-mohamedbehiry
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

All data files, including the original Kaggle file, are in the repository, so the app and the data scripts work without a download.

# Data

Original source: Germany Used Cars Dataset 2023 by *wspirat* on Kaggle:
https://www.kaggle.com/datasets/wspirat/germany-used-cars-dataset-2023

Licence: CC0: Public Domain

Files in `data/`, in the order they are made:

| File | Rows | What it contains | Made by |
|---|---|---|---|
| `original-data.csv` | 251,079 | the original Kaggle file, unchanged | download from Kaggle |
| `cleaned-data.csv` | 241,526 | the offers after cleaning (no duplicates, no shifted rows, plausible values) | `code_04_clean_data.py` |
| `labelled-data.csv` | 161,145 | the cleaned offers that have a deal class (good deal, fair, overpriced), with the mileage and power bands | `code_06_create_label.py` |
| `transformed-data.csv` | 161,145 | the labelled offers plus `car_age`, `km_per_year` and `log_price`, and a column `split` (128,916 train, 32,229 test) | `code_07_features.py` |
| `fake-data.csv` | 14,653 | generated (fake) offers made from the real training offers | `code_08_fake_data.py` |
| `augmented-data.csv` | 143,569 | the real training offers plus the fake offers (column `is_fake`), the data the "with fake" models are trained on | `code_08_fake_data.py` |
| `real-data-sample.csv` | 5,000 | random real training offers for the real-data page | `code_11_app_data.py` |
| `car-options.csv` | 486 | the brand/model combinations with at least 20 training offers and their typical values, for the input widgets and the chatbot | `code_11_app_data.py` |
| `lookup-cars.csv.gz` | 226,164 | the cleaned real offers of these models, for the chatbot lookups | `code_11_app_data.py` |
| `dataset-sizes.csv` | 3 | the number of real training, real test and fake cars, shown in the app | `code_11_app_data.py` |

The one-hot encoding and scaling are not stored as a file: they are done inside the scikit-learn pipeline and saved with the models in `models/`.

# Basic Usage

Start the app from the project folder, with the virtual environment active:

```bash
streamlit run app.py
```

The app opens in the browser on the Chat page.

## Screencast

Will be added for the final submission.

## What you can ask the chatbot

Type a message or click a button. The details of each use case are on the [Use Cases](https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry/-/wikis/Use-Cases) page of the Wiki.

| Use case | Example |
|---|---|
| UC1 Check an offer | `Golf 2014, 110,000 km, automatic, 14,000` |
| UC2 Cheaper similar cars | button "Cheaper similar cars" after a check |
| UC3 Compare two offers | button "Compare with another offer" after a check |
| UC4 Cars that fit my budget | `What can I buy for 10,000 €?` |
| UC5 What to offer | button "What should I offer?" after a check |
| UC6 Is the mileage normal? | `Is 110,000 km normal for a 2014 Golf?` |
| UC7 Check a pasted advert | paste the advert text, for example with `EZ 03/2018, 60.000 km, Preis: 16.900 €` |
| UC8 Fair price for my car | `I want to sell my BMW 320d, 2016, automatic, 128,000 km` |
| UC9 Value next year | button "Value next year" after UC8 |
| UC10 Is my price too high? | button "Is my price too high?" after UC8 |
| UC11 Quick sale vs max price | button "Quick sale vs max price" after UC8 |
| UC12 Brand that keeps its value | `Which brand keeps its value best?` |
| UC13 Diesel or petrol | `Is a 2018 Golf cheaper as diesel or petrol?` |
| UC14 Average price | `What does a 2018 Golf cost on average?` |
| UC15 How FairWheel works | button "How does this work?" |
| UC16 Voice | click the microphone under the chat and say, for example, "What does a 2018 Golf cost on average?" |

## Voice

1. Click the microphone under the chat ("Speak your question"). The first time, the browser asks for access to the microphone: click "Allow".
2. Speak, then stop the recording. Your words appear in the chat and the bot answers.
3. Switch on "Read answers aloud" in the sidebar to hear the answers.

The recording goes to Google speech recognition, so voice input needs an internet connection.
The recognised words go through the same `reply()` function as typed text, so every use case works by voice, and typing always works as a fallback.
pyttsx3 reads the answers aloud (`src/voice.py`). On macOS it needs two small fixes, which are explained on the [Streamlit app](https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry/-/wikis/Streamlit-App) page of the Wiki.

## Lena, the buyer: check an offer and find cheaper cars (UC1 -> UC2)

1. Start the app. The Chat page opens.
2. Click "Check an offer".
3. Type the car and the asking price, for example `Volkswagen Golf 2018, 60,000 km, 16,000 €`.
4. The bot says if the offer is a good deal, fair or overpriced. A card shows the fair price, the asking price and the difference.
5. Click "Cheaper similar cars". The bot shows up to 3 real offers of similar cars that cost less, in a table.

## Thomas, the seller: price a car (UC8 -> UC11)

1. Start the app. The Chat page opens.
2. Click "Price my car".
3. Type the car, for example `BMW 320d 2016`, and then the mileage when the bot asks, for example `128,000 km`.
4. The bot shows the fair price and a realistic asking price range.
5. Click "Quick sale vs max price". The bot shows a price for a quick sale and the highest price that still counts as fair.

## Model and data pages

1. In the sidebar, choose a page under *Models* or *Data*.
2. On "Buyer: deal model" and "Seller: price model", choose the car with the input widgets (brand, model, year, mileage, power, fuel type, transmission, colour). The buyer page also needs the asking price.
3. In the sidebar, choose "Real data" or "Real + fake data" to switch between the two versions of each model.
4. "Real data" shows the 5,000 sample offers with filters for brand and year, statistics and charts.
5. "Fake data" shows the 14,653 fake offers and compares them with the real offers.

# Data processing

The scripts are run in this order from the project folder:

```bash
python code_01_check_env.py           # checks the environment and tests text-to-speech
python code_02_data_overview.py       # overview and quality check of the raw data
python code_03_condition_keywords.py  # feasibility check for a condition class
python code_04_clean_data.py          # cleaning -> data/cleaned-data.csv
python code_05_eda.py                 # charts -> docs/eda/
python code_06_create_label.py        # deal class -> data/labelled-data.csv
python code_07_features.py            # new attributes and split -> data/transformed-data.csv
python code_08_fake_data.py           # fake data -> data/fake-data.csv, data/augmented-data.csv
python code_09_train_models.py        # baselines and first models -> docs/models/model_comparison.csv
python code_10_tune_evaluate.py       # tuning, final models -> models/*.joblib, docs/models/
python code_11_app_data.py            # small data files for the app -> data/
python code_12_test_chat.py           # tests of the chatbot dialogs
python code_14_voice_test.py          # microphone test: speak for 5 seconds, see the text, hear the answer
```

| Step | Result |
|---|---|
| Cleaning | 241,526 offers |
| Deal class label | 161,145 offers: fair 66.2 %, overpriced 18.2 %, good deal 15.6 % |
| Train/test split (80/20, stratified by deal class) | 128,916 train, 32,229 test |
| Fake data | 14,653 offers |

The details are in the Wiki.

# Project structure

```
app.py            entry file of the Streamlit app
pages/            the six app pages
src/              shared code: features, label limits, models (assistant.py), chatbot (chat_*.py)
code_0X_*.py      data and model scripts, run in order (see Data processing)
data/             data files (see Data)
docs/eda/         charts from the exploratory analysis
docs/models/      model metrics and charts
models/           the 4 trained models as joblib files
```
