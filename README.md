Behiry, Mohamed

Used-Car Deal Assistant

https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry

https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry/-/wikis/home

# Project description

Course: Assistance Systems, Prof. Dr.-Ing. Udo Garmann, Deggendorf Institute of Technology (THD), WS 26/27

## Problem

Buyers of used cars in Germany often cannot tell whether an offer is fairly priced.
Prices depend on many factors at once (brand, model, age, mileage, power, fuel type),
and comparing hundreds of listings by hand takes a lot of time. Many buyers
therefore overpay or miss good offers.

## User types

- **Buyer:** wants to know if a used car offer is worth its price.
- **Seller:** wants to know what price to ask for their car.

## Expected AI components

- **Price estimation:** a regression model (scikit-learn) trained on real used-car
  listings estimates the fair market price of a car from its features.
- **Deal verdict:** the asking price is compared with the estimated price, and the
  offer is rated as a good deal, fair or overpriced.
- **Similar cars:** a nearest-neighbour search finds comparable cars in the dataset
  that are cheaper, so the user has alternatives.
- **Car condition (planned):** a classification model that rates the condition of
  the car as good, medium or bad. The exact approach is still being checked.
- **Speech:** speech recognition for voice input and text-to-speech for reading
  the result aloud.

## Interaction

The user opens a Streamlit app and enters the details of a car (brand, model, year,
mileage, power, fuel type). A buyer also enters the asking price. This works through
input widgets or by voice. The app shows the estimated fair price, a short verdict on
the offer and a few similar, cheaper cars. A seller gets the fair price as a
suggestion for the asking price. The result can also be read out loud.

## Proposal

The Used-Car Deal Assistant helps people decide if a used car offer in Germany is
worth its price. It uses a regression model trained on real used-car listings to
estimate a fair price and tells the user whether the offer is a good deal, fair or
overpriced. Users can talk to the assistant or use a simple Streamlit interface.

# Installation

## Prerequisites

- Python 3.13 or newer (tested with Python 3.13.16)
- macOS only: PortAudio is needed for PyAudio (`brew install portaudio`)

Python libraries (the exact versions are pinned in `requirements.txt`):

| Library | Version |
|---|---|
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| scikit-learn | 1.9.1 |
| matplotlib | 3.11.2 |
| seaborn | 0.13.2 |
| streamlit | 1.65.0 |
| SpeechRecognition | 3.17.0 |
| pyttsx3 | 2.99 |
| PyAudio | 0.2.14 |

## Setup

```bash
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python code_01_check_env.py        # checks that all libraries are installed
```

# Data

Germany Used Cars Dataset 2023 by *wspirat* on Kaggle:
https://www.kaggle.com/datasets/wspirat/germany-used-cars-dataset-2023

- Used car offers scraped from AutoScout24 (Germany), cars built from 1995 to 2023
- Table-based data (CSV) with 251,079 rows and 14 columns
- Columns include brand, model, color, registration date, year, price in euro,
  power (kW/PS), transmission type, fuel type, fuel consumption, mileage and
  offer description
- Licence: CC0: Public Domain

The dataset is **not** included in this repository because of its size.
Download it from Kaggle and place the CSV file at `data/raw/data.csv`.

# Basic Usage

The Streamlit app is not built yet. At the moment the project contains two scripts:

```bash
python code_01_check_env.py        # checks the environment and tests text-to-speech
python code_02_data_overview.py    # prints an overview and quality check of the dataset
```

## Screencast

A screencast will be added to the Wiki when the app is ready.

## Use case 1: A buyer checks an offer (planned)

1. Start the Streamlit app.
2. Choose "Buyer".
3. Enter the car details and the asking price, or say them.
4. The app shows the fair price, the verdict (good deal / fair / overpriced) and
   cheaper similar cars, and can read the result aloud.

## Use case 2: A seller finds a price (planned)

1. Start the Streamlit app.
2. Choose "Seller".
3. Enter the car details, or say them.
4. The app shows a realistic asking price for the car.

# Project structure

```
data/raw/      original dataset (not in git)
notebooks/     data analysis and experiments
src/           source code of the assistant
models/        trained models (not in git)
docs/          images and diagrams for the Wiki
```

# Status

- [x] Project idea and scope
- [x] Development environment and repository set up
- [x] Dataset selected
- [ ] Data engineering and feature engineering
- [ ] Model development, evaluation and tuning
- [ ] Streamlit app
- [ ] Speech integration
