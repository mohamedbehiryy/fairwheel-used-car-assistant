# Used-Car Deal Assistant

**Student:** Mohamed Behiry
**Course:** Assistance Systems, Prof. Dr.-Ing. Udo Garmann, Deggendorf Institute of Technology (THD), WS 26/27

- **Repository:** https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry
- **Wiki:** https://mygit.th-deg.de/mb06986/assistant-project-mohamedbehiry/-/wikis/home

## Problem

Buyers of used cars in Germany often cannot tell whether an offer is fairly priced.
Prices depend on many factors at once (brand, model, age, mileage, power, fuel type),
and comparing hundreds of listings by hand takes a lot of time. Many buyers
therefore overpay or miss good offers.

## Expected AI components

- **Price estimation:** a regression model (scikit-learn) trained on real used-car
  listings estimates the fair market price of a car from its features.
- **Deal verdict:** the asking price is compared with the estimated price, and the
  offer is rated as a good deal, fair or overpriced.
- **Similar cars:** a nearest-neighbour search finds comparable cars in the dataset
  that are cheaper, so the user has alternatives.
- **Speech:** speech recognition for voice input and text-to-speech for reading
  the result aloud.

## Interaction

The user opens a Streamlit app and enters the details of a car they are
interested in (brand, model, year, mileage, power, fuel type) together with the
asking price. This works through input widgets or by voice. The app then shows the
estimated fair price, a short verdict on the offer and a few similar, cheaper cars.
The result can also be read out loud.

## Proposal

The Used-Car Deal Assistant helps people decide if a used car offer in Germany is
worth its price. It uses a regression model trained on real used-car listings to
estimate a fair price and tells the user whether the offer is a good deal, fair or
overpriced. Users can talk to the assistant or use a simple Streamlit interface.

## Dataset

**Germany Used Cars Dataset 2023** by *wspirat* on Kaggle:
https://www.kaggle.com/datasets/wspirat/germany-used-cars-dataset-2023

- Used car offers scraped from AutoScout24 (Germany), cars built from 1995 to 2023
- Table-based data (CSV) with more than 200,000 rows
- Columns include brand, model, color, registration date, year, price in euro,
  power (kW/PS), transmission type, fuel type, fuel consumption, mileage and
  offer description
- Licence: CC0: Public Domain

The dataset is **not** included in this repository because of its size.
Download it from Kaggle and place the CSV file at `data/raw/data.csv`.

## Project structure

```
data/raw/      original dataset (not in git)
notebooks/     data analysis and experiments
src/           source code of the assistant
models/        trained models (not in git)
docs/          images and diagrams for the Wiki
```

## Setup

Requires Python 3.13 or newer.

macOS: run `brew install portaudio` before installing the requirements (needed for PyAudio).

```bash
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python code_01_check_env.py        # checks that all libraries are installed
```

## Status

- [x] Project idea and scope
- [x] Development environment and repository set up
- [x] Dataset selected
- [ ] Data engineering and feature engineering
- [ ] Model development, evaluation and tuning
- [ ] Streamlit app
- [ ] Speech integration