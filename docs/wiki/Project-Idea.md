# Project Idea

## Problem

Buying a used car in Germany is hard because it is not easy to know if an offer has a fair price.
The price depends on many things at the same time, like brand, model, age, mileage, power and fuel type.
Comparing hundreds of listings by hand takes a lot of time.
Because of this, many buyers pay too much or miss good offers.

## User types

- **Buyer:** Wants to know if an offer is worth its price.
- **Seller:** Wants to know what price they should ask for their car.

## Assistance function

The assistant helps the user decide if a car offer is worth its price.
It works in three steps:

1. **Fair price:** The assistant estimates the fair market price of the car.
2. **Verdict:** It rates the offer as a good deal, fair or overpriced compared with similar cars.
3. **Alternatives:** In the chat, it shows similar real offers that are cheaper.

A seller gets the fair price and a realistic asking price range.

In the chat, buyers and sellers can also ask questions about the market: which cars fit a budget, which brand keeps its value best, whether a model is cheaper as diesel or petrol, the average price of a model and whether the mileage of a car is normal. These answers come straight from the real offers.
A buyer can also paste the text of an advert, and FairWheel checks it.
All use cases are on the [Use Cases](Use-Cases.md) page.

## Interaction

The user opens the Streamlit app FairWheel.
The user enters the car details (brand, model, year, mileage, power, fuel type, transmission) and the asking price, either with input widgets on the Buyer and Seller pages or in normal words in the chat.
The app shows the fair price and the verdict. In the chat, the user can also paste an advert, ask for cheaper similar cars and ask other follow-up and market questions.
The user can also speak a question in the chat, and FairWheel can read its answers aloud.

## AI components

| Component | Status |
|---|---|
| **Price estimation:** a regression model (scikit-learn gradient boosting) trained on real used-car offers | done, see [Models](Models.md) |
| **Deal class:** a classification model rates an offer as good deal, fair or overpriced compared with similar cars (agreed with Prof. Garmann on 27 Oct 2026) | done, see [Models](Models.md) |
| **Similar cars:** real offers with the same model, fuel type and transmission, at most 1 year apart and with at most 20 % more or less mileage | done (in the chat) |
| **Chatbot:** a rule-based chatbot that understands car details in normal words | done, see [Streamlit app](Streamlit-App.md) |
| **Advert reading:** reads the car details from a pasted advert text, also German ("EZ 03/2018", "60.000 km", "Preis") | done (in the chat) |
| **Speech:** speech recognition for voice input and text-to-speech for the answer | done (in the chat), see [Streamlit app](Streamlit-App.md) |

## System type

The Used-Car Deal Assistant is a decision support system.
It does not make the decision for the user.
It gives the user information so they can decide for themselves.
