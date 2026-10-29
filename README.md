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
therefore overpay or miss good offers, and sellers do not know what price to ask.

## User types

- **Buyer:** wants to know if a used-car offer is worth its price.
- **Seller:** wants to know what price to ask for their car.

## AI components

- **Price estimation (regression, next step):** a scikit-learn regression model will be
  trained on real used-car listings to estimate the fair price of a car. It will predict
  the logarithm of the price, because prices are strongly right-skewed (skewness 4.75,
  after the logarithm -0.42).
- **Deal class (classification, next step):** a classifier will rate an offer as
  *good deal*, *fair* or *overpriced*. The labels already exist: they compare the price
  of each offer with the median price of similar cars (same brand, model, year,
  mileage band and fuel type).
- **Similar cars (planned):** a nearest-neighbour search shows comparable cars that
  are cheaper, so the user has alternatives.
- **Speech:** speech recognition for voice input and text-to-speech to read the
  result aloud.

A classification by car condition (good / medium / bad) was checked first, but the
dataset cannot support it: only 124 of 251,079 offers mention damage, and the offer
descriptions are short titles (median 38 characters). The deal class replaces it
(agreed with Prof. Garmann on 27 Oct 2026). Details are on the Wiki page
*Data Engineering*.

## Interaction

The user opens a Streamlit app and enters the details of a car (brand, model, year,
mileage, power, fuel type, transmission), either with input widgets or by voice.
A buyer also enters the asking price and gets the deal class (good deal, fair or
overpriced), the estimated fair price and a few similar cars. A seller gets the
estimated fair price as a suggestion for the asking price. The result can also be
read aloud.

## Proposal

The Used-Car Deal Assistant helps buyers and sellers judge used-car prices in Germany.
A regression model trained on real AutoScout24 offers estimates a fair price, and a
classifier rates an offer as a good deal, fair or overpriced compared with similar cars.
Users can type or talk to the assistant in a Streamlit app.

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
git clone https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry.git
cd assistant-project-mohamedbehiry
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python code_01_check_env.py        # checks the main libraries and tests text-to-speech
```

Then download the dataset (see *Data*) and save it as `data/raw/data.csv`.

# Data

Original source: Germany Used Cars Dataset 2023 by *wspirat* on Kaggle:
https://www.kaggle.com/datasets/wspirat/germany-used-cars-dataset-2023

- Used-car offers scraped from AutoScout24 (Germany), registration years 1995–2023
- Table-based data (CSV) with 251,079 rows and 14 columns: brand, model, color,
  registration date, year, price, power (kW and PS), transmission type, fuel type,
  fuel consumption (two columns), mileage and offer description
- Licence: CC0: Public Domain

The dataset is **not** included in this repository because of its size (about 36 MB).
Download it from Kaggle and place the CSV file at `data/raw/data.csv`.

## Data processing

The scripts turn the raw data into the files used for the models. The processed
files are created in `data/processed/` and are not stored in git.

| Step | Script | Result |
|---|---|---|
| Cleaning: duplicates, values in the wrong column, missing power or mileage, implausible price, mileage, year and power, model names that are only the brand | `code_04_clean_data.py` | `cars_clean.csv`, 241,526 offers |
| Deal-class label | `code_06_create_label.py` | `cars_labeled.csv`, 198,001 offers |
| New features, train/test split (80/20, stratified by deal class) | `code_07_features.py` | `train.csv` 158,400 · `test.csv` 39,601 |

**Deal class:** ratio = price ÷ median price of similar cars (groups with at least
5 cars). Good deal: ratio ≤ 0.90 · fair: between 0.90 and 1.10 · overpriced:
ratio ≥ 1.10. Ratios below 0.5 or above 2.0 are removed as likely errors.
Shares: fair 53.7 %, overpriced 24.4 %, good deal 21.9 %.

**Features:** numeric `car_age`, `mileage_in_km`, `km_per_year`, `power_kw`
(missing values filled with the median, then scaled with StandardScaler);
categorical `brand`, `model`, `fuel_type`, `transmission_type`, `color`
(missing values filled with the most frequent value, then one-hot encoded).
**Targets:** `log_price` (regression) and `deal_class` (classification).

# Basic Usage

The Streamlit app is not built yet. At the moment the project consists of the data
pipeline. Run the scripts in this order from the project folder, with the virtual
environment active:

```bash
python code_01_check_env.py           # checks the environment and tests text-to-speech
python code_02_data_overview.py       # overview and quality check of the raw data
python code_03_condition_keywords.py  # feasibility check for a condition class
python code_04_clean_data.py          # cleaning -> data/processed/cars_clean.csv
python code_05_eda.py                 # charts -> docs/eda/
python code_06_create_label.py        # deal class -> data/processed/cars_labeled.csv
python code_07_features.py            # features and split -> data/processed/train.csv, test.csv
```

## Screencast

A screencast will be added to the Wiki when the app is ready.

## Use case 1: A buyer checks an offer (planned)

1. Start the Streamlit app.
2. Choose "Buyer".
3. Enter the car details and the asking price, or say them.
4. The app shows the deal class (good deal, fair or overpriced), the estimated
   fair price and cheaper similar cars, and can read the result aloud.

## Use case 2: A seller finds a price (planned)

1. Start the Streamlit app.
2. Choose "Seller".
3. Enter the car details, or say them.
4. The app shows a realistic asking price for the car.

# Project structure

```
code_0X_*.py      pipeline scripts, run in order (see Basic Usage)
src/              shared code (features.py: features for training and the app)
data/raw/         original dataset (not in git)
data/processed/   cleaned and labelled data, train/test split (not in git)
docs/eda/         charts from the exploratory analysis
models/           trained models (not in git)
notebooks/        experiments
```

# Status

- [x] Project idea and scope
- [x] Development environment and repository set up
- [x] Dataset selected
- [x] Data engineering: cleaning, exploratory analysis, deal-class label
- [x] Feature engineering and train/test split
- [ ] Fake data, model development, evaluation and tuning
- [ ] Streamlit app
- [ ] Speech integration
