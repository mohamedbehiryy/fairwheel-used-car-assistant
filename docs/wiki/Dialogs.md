# Dialogs

These are example dialogs with FairWheel. D1 to D11 are for the chatbot use case UC1 (check if an offer is a good deal). D12 to D24 show the other use cases. The answers are the real answers of the bot, not made-up examples.

Back to [Home](Home.md) · [Personas](Personas.md) · [Use Cases](Use-Cases.md)

## Chatbot use case UC1

### D1 Everything in one message

**User:** Golf 2014, 110,000 km, automatic, they want 14,000

**FairWheel:** That's a fair price. Similar Golfs cost about 13,700 €, so you'd pay around 300 € more. Assumed: 90 kW, Petrol (typical for this model), colour black (the most common).

### D2 Step by step

**User:** I want to buy a car

**FairWheel:** Sure! Could you tell me which car it is (brand and model) and the year of first registration?

**User:** Opel Corsa 2017

**FairWheel:** Got it: Opel Corsa, 2017. Could you tell me the mileage in km and the asking price?

**User:** 80,000 km, 8,500 €

**FairWheel:** That's a good deal. Similar Corsas cost about 10,000 €, so you'd save around 1,500 €. Assumed: 66 kW, Petrol, Manual (typical for this model), colour black (the most common).

### D3 Overpriced offer

**User:** BMW 320d from 2016, 130,000 km, 24,000 €

**FairWheel:** That's overpriced. Similar 320s cost about 20,100 €, so you'd pay around 3,900 € more. Assumed: 135 kW, Automatic (typical for this model), colour black (the most common).

### D4 Missing price

**User:** Is a 2019 Skoda Octavia with 60,000 km a good deal?

**FairWheel:** Got it: Skoda Octavia, 2019, 60,000 km. Could you tell me the asking price?

**User:** 17,900 €

**FairWheel:** That's a good deal. Similar Octavias cost about 22,300 €, so you'd save around 4,400 €. Assumed: 110 kW, Diesel, Automatic (typical for this model), colour black (the most common).

### D5 The two models disagree

**User:** Astra 2015, 95,000 km, 12,500 €

**FairWheel:** That's a fair price. Similar Astras cost about 11,100 €, so you'd pay around 1,400 € more. My two models disagree on this offer, so check it carefully. Assumed: 92 kW, Petrol, Manual (typical for this model), colour black (the most common).

### D6 Rare model

**User:** Skoda Yeti 2015, 80,000 km, 11,000 €

**FairWheel:** That's a good deal. Similar Yetis cost about 14,100 €, so you'd save around 3,100 €. Few offers for this model, so treat this as a rough guide. Assumed: 81 kW, Petrol, Manual (typical for this model), colour black (the most common).

### D7 Unusual mileage

**User:** Golf 2023 with 200,000 km for 19,000

**FairWheel:** That's a good deal. Similar Golfs cost about 19,600 €, so you'd save around 600 €. My two models disagree on this offer, so check it carefully. This mileage is unusual (more than 60,000 km a year), so please double-check it. Assumed: 90 kW, Petrol, Manual (typical for this model), colour black (the most common).

*The deal model says good deal, although the asking price is only 600 € (3 %) below the price model's fair price of 19,600 €, so the two models disagree.*

### D8 Year outside the data

**User:** Golf 1992, 200,000 km, 1,500 €

**FairWheel:** Sorry, my data only has cars first registered from 1995 to 2023. Could you tell me the year of first registration?

**User:** 1996

**FairWheel:** That's a fair price. Similar Golfs cost about 3,000 €, so you'd save around 1,500 €. My two models disagree on this offer, so check it carefully. For cars older than 13 years my estimates are less precise. Assumed: 90 kW, Petrol, Manual (typical for this model), colour black (the most common).

*The deal model says fair, but the price model's fair price of 3,000 € is much higher than the asking price of 1,500 € (50 % lower), so the two models disagree. For cars older than 13 years the estimates are less precise.*

### D9 No car in the message

**User:** Is the red one better?

**FairWheel:** Sorry, I didn't catch which car you mean. Tell me the brand, model, year, mileage and price, like: Golf 2018, 60,000 km, 16,000 €

### D10 Unclear reply

**User:** I want to buy a car

**FairWheel:** Sure! Could you tell me which car it is (brand and model) and the year of first registration?

**User:** no idea

**FairWheel:** Sorry, I didn't get that. Could you tell me which car it is (brand and model) and the year of first registration?

### D11 Another car

**User:** Golf 2014, 110,000 km, automatic, 14,000

**FairWheel:** That's a fair price. Similar Golfs cost about 13,700 €, so you'd pay around 300 € more. Assumed: 90 kW, Petrol (typical for this model), colour black (the most common).

**User:** What about an Astra 2016?

**FairWheel:** Got it: Opel Astra, 2016. Could you tell me the mileage in km and the asking price?

**User:** 70,000 km, 11,500 €

**FairWheel:** That's a good deal. Similar Astras cost about 12,900 €, so you'd save around 1,400 €. Assumed: 92 kW, Petrol, Manual (typical for this model), colour black (the most common).

## Other use cases

### D12 Cheaper similar cars (UC1, then UC2)

**User:** Golf 2014, 110,000 km, automatic, 14,000

**FairWheel:** That's a fair price. Similar Golfs cost about 13,700 €, so you'd pay around 300 € more. Assumed: 90 kW, Petrol (typical for this model), colour black (the most common).

**User:** Are there cheaper ones?

**FairWheel:** Yes: 31 of 102 similar Golfs in my data are cheaper. The cheapest costs 10,400 €, about 3,600 € less than your offer. Similar means: same model, fuel and gearbox, at most 1 year apart and 20 % more or less mileage. Offers below 70 % of the fair price are left out (most likely damage or errors). These are 2023 offers. Assumed: 90 kW, Petrol (typical for this model), colour black (the most common). (shows a table with 3 offers)

### D13 Negotiation tip (UC1, then UC5)

**User:** BMW 320d, 2016, 130,000 km, 24,000 €

**FairWheel:** That's overpriced. Similar 320s cost about 20,100 €, so you'd pay around 3,900 € more. Assumed: 135 kW, Automatic (typical for this model), colour black (the most common).

**User:** What should I offer?

**FairWheel:** Offer about 18,600 € first and don't go above 21,500 €. My fair price is about 20,100 €, the realistic range is 18,600 € to 21,500 €. Assumed: 135 kW, Automatic (typical for this model), colour black (the most common).

### D14 Compare two offers (UC1, then UC3)

**User:** Golf 2014, 110,000 km, automatic, 14,000

**FairWheel:** That's a fair price. Similar Golfs cost about 13,700 €, so you'd pay around 300 € more. Assumed: 90 kW, Petrol (typical for this model), colour black (the most common).

**User:** Compare with another offer

**FairWheel:** Sure! Could you tell me which car it is (brand and model) and the year of first registration?

**User:** Astra 2015, 95,000 km, 12,500 €

**FairWheel:** The Golf is the better deal compared with the fair price: Golf +3 %, Astra +12 %. Golf: Assumed: 90 kW, Petrol (typical for this model), colour black (the most common). Astra: My two models disagree on this offer, so check it carefully. Astra: Assumed: 92 kW, Petrol, Manual (typical for this model), colour black (the most common). (shows a table with 2 offers)

### D15 Is the mileage normal? (UC6)

**User:** Is 110,000 km normal for a 2014 Golf?

**FairWheel:** That's normal for a 2014 Golf: 110,000 km is about 12,200 km a year. Typical is about 12,700 km a year (114,000 km in total). The middle half of the 533 offers in my data have 9,600 km to 16,800 km a year.

### D16 Fair asking price and value next year (UC8, then UC9)

**User:** I want to sell my BMW 320d, 2016, automatic, 140 kW, 128,000 km

**FairWheel:** Your BMW 320 is worth about 20,600 €. A realistic asking price is 19,100 € to 22,100 €, so I'd ask for about 22,100 € and leave room to negotiate. Assumed: colour black (the most common).

**User:** How much will it lose if I sell next year?

**FairWheel:** Next year your BMW 320 will be worth about 19,000 €: about 1,600 € (8 %) less than today's 20,600 €. I assumed it is one year older and you drive about 15,000 km in that year (typical for a 320). Both prices are at 2023 levels. Assumed: colour black (the most common).

### D17 Is my price too high? (UC8, then UC10)

**User:** I want to sell my BMW 320d, 2016, automatic, 140 kW, 128,000 km

**FairWheel:** Your BMW 320 is worth about 20,600 €. A realistic asking price is 19,100 € to 22,100 €, so I'd ask for about 22,100 € and leave room to negotiate. Assumed: colour black (the most common).

**User:** I want to ask 25,000, is that too much?

**FairWheel:** Yes, that's probably too high: buyers will likely see 25,000 € as 'overpriced'. The highest price that still counts as fair is about 22,600 €. My fair price for your 320 is about 20,600 €. Assumed: colour black (the most common).

### D18 Quick sale vs max price (UC8, then UC11)

**User:** I want to sell my Golf 2018 with 60,000 km

**FairWheel:** Your Volkswagen Golf is worth about 17,500 €. A realistic asking price is 16,200 € to 18,800 €, so I'd ask for about 18,800 € and leave room to negotiate. Assumed: 90 kW, Petrol, Manual (typical for this model), colour black (the most common).

**User:** Quick sale vs max price

**FairWheel:** For a quick sale, ask about 15,700 €: buyers would still see that as a good deal. The most you can ask while it still counts as fair is about 19,200 €. Both come from my fair price of about 17,500 € and the deal limits (90 % and 110 % of the fair price). My data has no selling times, so I can't measure how fast a car sells. A lower price usually sells faster, but that is not measured. Assumed: 90 kW, Petrol, Manual (typical for this model), colour black (the most common).

### D19 Average price (UC14)

**User:** What does a 2018 Golf cost on average?

**FairWheel:** A 2018 Golf cost about 18,500 € on average in my 2023 data (median of 580 offers). The middle half of them cost 16,900 € to 21,000 €.

### D20 How does it work? (UC15)

**User:** How do you know what's fair?

**FairWheel:** I learned prices from 128,916 real AutoScout24 offers from 2023. An offer counts as a good deal or overpriced when it is at least 10 % cheaper or 10 % more expensive than similar cars (same model, year, mileage, fuel, gearbox and power). On 32,229 test cars I had never seen, half of my price estimates were within 7.2 % and 86 % of my verdicts were right, but prices today may differ from 2023.

### D21 Cars that fit my budget (UC4)

**User:** What can I afford?

**FairWheel:** Sure! Could you tell me your budget?

**User:** 12,000

**FairWheel:** For 9,600 € to 12,000 € my 2023 data has 16,655 offers. The most offered model is the Volkswagen Golf: 846 offers, typically from 2013 with 122,800 km. (shows a table with 5 models)

### D22 Paste an advert (UC7)

**User:** Here is an advert: VW Golf 1.5 TSI Highline, EZ 03/2018, HU 05/2025, 60.000 km, Benzin, Automatik (DSG), 110 kW (150 PS), 1. Hand, scheckheftgepflegt, Euro 6. Preis: 16.900 € VB

**FairWheel:** From the advert I read: Volkswagen Golf, 2018, 60,000 km, 16,900 €, Petrol, Automatic, 110 kW. That's a good deal. Similar Golfs cost about 20,300 €, so you'd save around 3,400 €. Assumed: colour black (the most common).

### D23 Brand that keeps its value best (UC12)

**User:** Does BMW keep its value?

**FairWheel:** In my 2023 data, smart keeps its value best: a 5-year-old smart costs about 72 % of an almost new one of the same model. Jaguar keeps the least (49 %). I compared 245 models with at least 10 offers at both ages, so each brand is compared with its own models. BMW: about 57 %, place 21 of 31. (shows a table with 5 brands)

### D24 Diesel or petrol (UC13)

**User:** Is a 2018 Golf cheaper as diesel or petrol?

**FairWheel:** A diesel 2018 Golf costs about 17,000 € and a petrol one about 18,700 € (medians), so the diesel is about 1,700 € cheaper. Diesels have a median of 92,000 km, petrol cars 54,700 km. More km also lowers the price. (shows a table with 2 fuel types)
