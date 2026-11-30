# Use Cases

FairWheel has 16 use cases for two actors, the buyer and the seller. All 16 work in the app. UC1 is the chatbot use case.

Back to [Home](Home.md) · [Personas](Personas.md) · [Dialogs](Dialogs.md)

## Overview

| ID | Use case | Actor | Built on | Status |
| --- | --- | --- | --- | --- |
| UC1 | Check if an offer is a good deal | Buyer | Deal model + price model | Works |
| UC2 | Find cheaper similar cars | Buyer | Data lookup + price model | Works |
| UC3 | Compare two offers | Buyer | Deal model + price model | Works |
| UC4 | See which cars fit my budget | Buyer | Data lookup | Works |
| UC5 | Get a negotiation tip (what to offer) | Buyer | Price model | Works |
| UC6 | Check if the mileage is normal for the age | Buyer | Data lookup | Works |
| UC7 | Paste an advert text and check it | Buyer | Text reading + deal model + price model | Works |
| UC8 | Find a fair asking price for my car | Seller | Price model | Works |
| UC9 | See how much value my car loses if I sell next year | Seller | Price model | Works |
| UC10 | Check whether my price looks too high to buyers | Seller | Deal model + price model | Works |
| UC11 | Get a quick-sale price vs a maximum price | Seller | Price model + deal limits | Works |
| UC12 | See which brand keeps its value best | Buyer, Seller | Data lookup | Works |
| UC13 | Compare diesel and petrol prices for a model | Buyer, Seller | Data lookup | Works |
| UC14 | Ask the average price of a model and year | Buyer, Seller | Data lookup | Works |
| UC15 | Ask how FairWheel works and how reliable it is | Buyer, Seller | Model scores from the evaluation files | Works |
| UC16 | Use FairWheel by voice instead of typing | Buyer, Seller | Speech recognition + text-to-speech | Works |

"Data lookup" means the answer comes straight from the real 2023 offers, without a model.

## UML use-case diagram

![UML use-case diagram of FairWheel](images/use-case-diagram.png)

The chatbot use case UC1 is highlighted.

## Use cases in detail (Cockburn "casual")

Scope for all use cases: the FairWheel app. Level: user goal. The buyer is Lena and the seller is Thomas (see [Personas](Personas.md)).

A few things are the same in every use case that uses a model:

- FairWheel needs the model, year and mileage of the car, and for a buyer also the asking price. If something is missing, it asks for at most two details in one question.
- Power, fuel and gearbox are filled in with the typical values of the model if the user didn't give them. The colour is always the most common colour in the data. FairWheel always says which values it assumed.
- A year from 1990 to 1994 or from 2024 to 2030: FairWheel says it only knows cars from 1995 to 2023 and asks for the year again. A number before 1990 is not read as a year, so FairWheel simply asks for the year.
- More than 60,000 km a year: FairWheel still answers, but adds "This mileage is unusual (more than 60,000 km a year), so please double-check it."
- A rare model or a car older than 13 years: FairWheel adds a warning that the estimate is less precise.
- If the user names another brand or model, FairWheel starts a new car and forgets the details of the old one.

### UC1 Check if an offer is a good deal

Primary actor: buyer.

Main success scenario: Lena tells FairWheel about a car she found, for example "Golf 2014, 110,000 km, automatic, 14,000 €". FairWheel reads the car details and the asking price from her message. The deal model gives the verdict (good deal, fair or overpriced) and the price model gives the fair price. FairWheel answers with the verdict first, then the difference to the fair price in euros. A result card shows the fair price, the asking price and the difference in euros and percent. Buttons offer the next steps: cheaper similar cars (UC2), what to offer (UC5) and comparing with another offer (UC3).

Alternative and error cases:

- The deal model and the price model disagree (the asking price compared with the fair price of the price model gives another class than the deal model): FairWheel adds "My two models disagree on this offer, so check it carefully."
- The message has no car in it ("Is the red one better?"): FairWheel says it didn't catch which car is meant and shows an example message.
- The user answers a question with something FairWheel can't read: it says "Sorry, I didn't get that." and asks the question again.

### UC2 Find cheaper similar cars

Primary actor: buyer.

Main success scenario: after a verdict, Lena asks "Are there cheaper ones?" or clicks the button. FairWheel looks for similar real offers: same model, fuel and gearbox, at most 1 year apart and at most 20 % more or less mileage. It shows up to three of them that are cheaper than her offer, cheapest first, with year, mileage, price and how much cheaper they are.

Alternative and error cases:

- Offers below 70 % of the fair price are left out, because they are most likely damaged cars or data errors. FairWheel says this in the answer.
- No cheaper similar offer exists: FairWheel says her offer is already among the cheapest.
- No similar offer exists at all: FairWheel says it can't tell.

### UC3 Compare two offers

Primary actor: buyer.

Main success scenario: after a verdict, Lena clicks "Compare with another offer" and describes the second car. FairWheel checks both offers like in UC1. The better deal is the offer whose asking price is lower compared with its own fair price, not simply the cheaper car. A table shows both offers with year, mileage, asking price, fair price, the difference in percent and the verdict. Follow-up questions are then about the better offer.

Alternative and error cases:

- No first offer yet: FairWheel asks the user to describe one offer first.
- The two offers are less than 3 percentage points apart: FairWheel says they are about equal.

### UC4 See which cars fit my budget

Primary actor: buyer.

Main success scenario: Lena asks "What can I afford?". FairWheel asks for her budget, and she answers "12,000". FairWheel takes the real offers that cost from 80 % to 100 % of the budget, so the budget is used well. It says how many offers there are and which model is offered most. A table shows the 5 most offered models with the number of offers, the typical year, the typical mileage and the median price.

Alternative and error cases:

- The user also names a brand, model, fuel or gearbox in the budget question, for example "My budget is 15000, I want an automatic BMW": only these cars count, and the answer names the filters it used.
- No offer fits: FairWheel says it can't tell.

### UC5 Get a negotiation tip

Primary actor: buyer.

Main success scenario: after a verdict, Lena asks "What should I offer?". FairWheel uses a realistic range around the fair price: plus and minus the price model's median error on the test cars. It suggests the lower end as a first offer and the upper end as the maximum (or the asking price, if that is lower). Both are rounded to 100 €.

Alternative and error cases:

- The asking price is already at or below the lower end: FairWheel advises not to push hard on the price and to check the car's condition instead (service history, accident damage, tyres).

### UC6 Check if the mileage is normal for the age

Primary actor: buyer.

Main success scenario: Lena asks "Is 110,000 km normal for a 2014 Golf?". FairWheel works out the km per year and compares them with the real offers of the same model and year. Below the lowest quarter of the offers it answers "low", above the highest quarter "high", otherwise "normal". It also shows the typical km per year.

Alternative and error cases:

- No offers of this model and year: FairWheel says it can't tell.
- Fewer than 10 offers: FairWheel answers but calls it a rough guide.

### UC7 Paste an advert text and check it

Primary actor: buyer.

Main success scenario: Lena copies the text of an advert into the chat. The text contains a word like "advert", "Inserat", "Anzeige", "Erstzulassung" or "EZ". FairWheel reads the car details from the text, also in German: numbers like "60.000 km" and "16.900 €", words like "Benzin", "Automatik", "Preis" and "Kilometerstand", and the power in kW or PS. A date like "EZ 03/2018" gives the year. If the text has several dates, the earliest one is the first registration, so a later date like the HU date is ignored. FairWheel first lists what it read and then checks the offer like in UC1.

Alternative and error cases:

- A detail is missing in the advert: FairWheel asks for it, like in UC1.
- The text has none of these words: FairWheel checks it as a normal offer (UC1), without the list of what it read.

### UC8 Find a fair asking price for my car

Primary actor: seller.

Main success scenario: Thomas says he wants to sell and describes his car, for example "I want to sell my BMW 320d, 2016, automatic, 128,000 km". FairWheel runs the price model and answers with the fair price and a realistic range (plus and minus the model's median error). It suggests asking for the upper end to leave room to negotiate. Buttons offer the seller's next steps: UC9, UC10 and UC11.

Alternative and error cases: the general cases above (missing details, year outside the data, unusual mileage, rare or old car).

### UC9 See how much value my car loses next year

Primary actor: seller.

Main success scenario: Thomas asks "How much will it lose if I sell next year?". FairWheel runs the price model again for the same car, one year older and with a typical year of km added for this model. It shows today's value, next year's value and the loss in euros and percent.

Alternative and error cases:

- The difference is less than 100 €: FairWheel says the car will be worth about the same.

### UC10 Check whether my price looks too high to buyers

Primary actor: seller.

Main success scenario: Thomas asks "I want to ask 25,000, is that too much?". FairWheel uses the deal model to judge his price the way it judges a buyer's offer. If it is overpriced, FairWheel says so. If it is fair or a good deal, FairWheel says the price is fine or even low. In every case it also gives the highest price that still counts as fair and its own fair price.

### UC11 Get a quick-sale price vs a maximum price

Primary actor: seller.

Main success scenario: Thomas asks "Quick sale vs max price". The quick-sale price is the highest price that still counts as a good deal. The maximum is the highest price that still counts as fair. Both come from the fair price and the deal-class limits (see [Variables, features and target](Variables-and-Target.md)).

Alternative and error cases:

- The data has no selling times, so FairWheel says that "a lower price sells faster" is not measured.

### UC12 See which brand keeps its value best

Primary actor: buyer or seller.

Main success scenario: the user asks "Which brand keeps its value best?". For every model, FairWheel divides the median price of the 5-year-old offers by the median price of the almost new offers (at most 1 year old). Only models with at least 10 offers at both ages count. A brand gets the median of its models, so each brand is compared with its own models. FairWheel names the brand that keeps its value best and the one that keeps the least. A table shows the top 5 brands with the share of the value they keep and the number of models compared.

Alternative and error cases:

- The user names a brand, for example "Does BMW keep its value?": FairWheel also gives the share and the place of this brand.
- The named brand has too few offers at both ages: FairWheel says it can't rate it.

### UC13 Compare diesel and petrol prices for a model

Primary actor: buyer or seller.

Main success scenario: the user asks "Is a 2018 Golf cheaper as diesel or petrol?". FairWheel takes the real offers of this model and year and compares the median price of the diesel and the petrol offers. It says which one is cheaper and by how much. It also gives the median mileage of both, because more km also lowers the price. A table shows the number of offers, the median price and the median mileage per fuel.

Alternative and error cases:

- The year is missing: FairWheel asks for it.
- There are no diesel or no petrol offers of this model and year: FairWheel says it can't compare.
- Fewer than 10 offers of one fuel: FairWheel calls the answer a rough guide.

### UC14 Ask the average price of a model and year

Primary actor: buyer or seller.

Main success scenario: the user asks "What does a 2018 Golf cost on average?". FairWheel answers with the median price of the real offers of that model and year, the price range of the middle half and the number of offers.

Alternative and error cases:

- No offers: FairWheel says it can't tell.
- Fewer than 10 offers: FairWheel calls the answer a rough guide.

### UC15 Ask how FairWheel works and how reliable it is

Primary actor: buyer or seller.

Main success scenario: the user asks "How does this work?" or "How sure are you?". FairWheel explains in a few sentences that it compares the car with real offers from 2023. It gives the real test scores of its models, which are read from the evaluation files and never typed into the code. It also says that prices may have changed since 2023.

### UC16 Use FairWheel by voice instead of typing

Primary actor: buyer or seller.

Main success scenario: Thomas clicks the microphone under the chat ("Speak your question") and says "What does a 2018 Golf cost on average?". FairWheel sends the recording to Google speech recognition (US English), which needs an internet connection. The words that come back go through the same steps as a typed message, so every use case also works by voice. The words appear as the user's message in the chat. If "Read answers aloud" is switched on in the sidebar, FairWheel turns the text of its answer into speech with pyttsx3 and plays it once.

Alternative and error cases:

- The recording can't be understood or there is no internet: FairWheel shows "Sorry, I couldn't understand that – please type it." Typing always works.
- Streamlit runs the page again after every click, but each recording is used only once, so the same question is not sent twice.
- The answer can't be turned into sound: FairWheel shows the answer as text only.
- Only the text of the answer is read aloud, not the cards and tables.
- The browser blocks sound that starts by itself: the user can press play on the audio player.
