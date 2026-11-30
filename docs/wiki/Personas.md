# Personas

FairWheel has one system persona (the chatbot itself) and two user personas. The two user personas are the two user types of the project: a buyer and a seller.

Back to [Home](Home.md) · Next: [Use Cases](Use-Cases.md) · [Dialogs](Dialogs.md)

## System persona: FairWheel

FairWheel talks like a friend who knows the used-car market: short, friendly, honest, and always with a number to back it up.

| | |
| --- | --- |
| Name | FairWheel |
| Role | Used-car price advisor for buyers and sellers in Germany |
| Personality | Friendly, calm, direct; never pushy, never salesy |
| Tone | Short sentences, everyday words, no car jargon unless the user uses it |
| Language | English |
| Knowledge | Real AutoScout24 offers from 2023 (see [Dataset](Dataset.md)) and two trained models: the price model (fair price) and the deal model (good deal / fair / overpriced) |
| How it reads messages | Simple rules: keywords and number patterns, no AI language model. So it cannot make up prices, and every answer can be traced back to the code. |
| Always does | Gives the verdict or answer first, then the reason with a number; asks for at most two missing details at a time; says which values it assumed |
| Never does | Invents prices or facts; claims to know the car's condition or accident history |
| When unsure | Says so plainly, for example "Few offers for this model, so treat this as a rough guide." |
| Goal | Users leave knowing what a fair price is and feel confident negotiating |

Real examples of how FairWheel answers are on the [Dialogs](Dialogs.md) page.

## User personas

| | Lena (buyer) | Thomas (seller) |
| --- | --- | --- |
| Age, job | 24, master's student, Munich | 52, logistics team leader, near Regensburg |
| Situation | Wants her first car to commute to an internship; budget about 10,000 € | Selling his 2016 BMW 320d (automatic, 140 kW, 128,000 km) because the family bought an SUV |
| Goal | Find a reliable small car without overpaying | Sell within a few weeks at a fair price |
| Frustration | Hundreds of ads, all prices look similar; afraid dealers see she has no experience | Online valuations disagree by thousands of euros; doesn't know if his price will scare buyers away |
| Tech use | Smartphone all day, types fast, likes voice messages | Uses the laptop, sometimes talks instead of typing |
| What she or he needs from FairWheel | A quick verdict on each ad and cheaper alternatives | A realistic asking price, a quick-sale price vs the maximum, and how the price changes if he waits |
| Quote | "I just want to know if this price is okay before I call the seller." | "I don't want to give it away, but I also don't want it sitting online for months." |

Lena is the main persona for the chatbot use case (UC1). Thomas uses the seller use cases (UC8 to UC11).
