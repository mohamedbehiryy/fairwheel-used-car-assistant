"""Tests for the FairWheel chatbot: one example dialog per use case.

Exact prices are not checked, because they come from the models.
Run with: .venv/bin/python code_12_test_chat.py
"""
import logging

from src.chat_bot import SORRY, new_state, reply
from src.voice import text_to_speech

# Without a running app Streamlit warns about its cache; not important here.
logging.getLogger("streamlit").setLevel(logging.ERROR)
passed = 0


def check(condition, message):
    """assert that also counts the passed checks."""
    global passed
    assert condition, message
    passed += 1


def run_dialog(name, messages):
    """Send the messages one after another, print the dialog and return the answers."""
    state = new_state()
    answers = []
    print(f"\n=== {name}")
    for text in messages:
        answer = reply(state, text)
        print(f"User: {text}\nBot ({answer['kind']}): {answer['text']}")
        answers.append(answer)
    return answers


def kinds(answers):
    """The kind of each answer: ask, check, answer, help or sorry."""
    return [answer["kind"] for answer in answers]


def euros(card, label):
    """The number with this label on the card: '18,600 €' -> 18600."""
    for name, value in card["numbers"]:
        if name == label:
            return int(value.split(" ")[0].replace(",", ""))
    return None


GOLF = "Golf 2014, 110,000 km, automatic, 14,000"
SELLER = "I want to sell my BMW 320d, 2016, automatic, 128,000 km"

# UC1: check an offer, all details in one message
answers = run_dialog("UC1 check an offer", [GOLF])
check(kinds(answers) == ["answer"], "UC1 answers directly")
check(answers[0]["card"]["verdict"] in ("good deal", "fair", "overpriced"), "UC1 verdict on the card")
check(answers[0]["follow_ups"] == ["Cheaper similar cars", "What should I offer?", "Compare with another offer"],
      "UC1 buyer buttons")

# UC1: slot filling, at most two details per question
answers = run_dialog("UC1 slot filling", ["I want to buy a car", "Opel Corsa", "2017, 80,000", "8,500"])
check(kinds(answers) == ["ask", "ask", "ask", "answer"], "UC1 asks three times, then answers")

# UC2: cheaper similar cars
answers = run_dialog("UC2 cheaper similar cars", [GOLF, "Cheaper similar cars"])
prices = [int(row["Price"][:-2].replace(",", "")) for row in answers[1]["table"]]
check(len(prices) <= 3 and prices == sorted(prices) and all(p < 14_000 for p in prices),
      "UC2 at most 3 offers, cheaper than 14,000 €, cheapest first")

# UC3: compare with a second offer (button), only the missing details are asked for
answers = run_dialog("UC3 compare", [GOLF, "Compare with another offer", "Astra 2015, 95,000 km", "12,500 €"])
check(kinds(answers) == ["answer", "ask", "ask", "answer"], "UC3 asks for the other offer, then compares")
check(len(answers[3]["table"]) == 2, "UC3 table with both offers")
check("better deal" in answers[3]["text"] or "about equal" in answers[3]["text"], "UC3 says which is better")

# UC5: what should I offer?
answers = run_dialog("UC5 negotiate", ["BMW 320d, 2016, 130,000 km, 24,000 €", "What should I offer?"])
card = answers[1]["card"]
if card:
    check(euros(card, "First offer") < euros(card, "Fair price") and euros(card, "Maximum") <= 24_000,
          "UC5 first offer below the fair price, maximum not above the asking price")
else:
    check("wouldn't push hard" in answers[1]["text"], "UC5 already cheap: no lower offer")

# UC6: is the mileage normal?
answers = run_dialog("UC6 mileage", ["Is 110,000 km normal for a 2014 Golf?"])
check(answers[0]["text"].startswith("That's ") and "km a year" in answers[0]["text"], "UC6 level and km per year")

# UC8: price my car
answers = run_dialog("UC8 sell", [SELLER])
card = answers[0]["card"]
check(card["verdict"] is None and "ask for about" in answers[0]["text"], "UC8 fair price and suggestion")

# UC9, UC10, UC11: seller follow-ups without repeating the car
answers = run_dialog("UC9-11 seller follow-ups", [SELLER, "Value next year", "Is my price too high?", "25,000",
                                                  "Quick sale vs max price"])
check(kinds(answers) == ["answer", "answer", "ask", "answer", "answer"], "UC9-11 asks only for the planned price")
check(euros(answers[1]["card"], "Next year") < euros(answers[1]["card"], "Today"), "UC9 worth less next year")
check(answers[3]["text"].startswith(("Yes", "No")), "UC10 answers yes or no first")
card = answers[4]["card"]
check(euros(card, "Quick sale") < euros(card, "Fair price") < euros(card, "Max price"), "UC11 quick < fair < max")

# UC14: average price
answers = run_dialog("UC14 average", ["What does a 2018 Golf cost on average?"])
check("median of" in answers[0]["text"], "UC14 median of the real offers")

# UC15: how does it work?
answers = run_dialog("UC15 help", ["How does this work?"])
check(kinds(answers) == ["help"] and "2023" in answers[0]["text"], "UC15 help with the data year")

# Error cases
answers = run_dialog("No car", ["Is the red one better?"])
check(answers[0]["text"] == SORRY, "no car -> sorry message")
answers = run_dialog("Year outside the data", ["Golf 1992, 200,000 km, 1,500 €", "1996"])
check(kinds(answers) == ["ask", "answer"] and "1995 to 2023" in answers[0]["text"], "year outside the data -> ask again")
answers = run_dialog("Unusual mileage", ["Golf 2023 with 200,000 km for 19,000"])
check(kinds(answers) == ["answer"] and "This mileage is unusual" in answers[0]["text"], "too many km a year -> answer + note")
answers = run_dialog("Unclear reply", ["I want to buy a car", "no idea"])
check(answers[1]["text"].startswith("Sorry, I didn't get that."), "unclear reply -> the question again")
answers = run_dialog("Another model", [GOLF, "What about an Astra 2016?"])
check(kinds(answers) == ["answer", "ask"], "another model -> new car, the Golf's mileage and price are not kept")
answers = run_dialog("Another brand", [GOLF, "I want to sell my BMW"])
check(kinds(answers) == ["answer", "ask"] and "Golf" not in answers[1]["text"], "another brand -> new car, the Golf is not kept")

# UC4: cars that fit my budget
answers = run_dialog("UC4 budget", ["What can I buy for 10,000 €?"])
check(kinds(answers) == ["answer"] and 1 <= len(answers[0]["table"]) <= 5, "UC4 table of the most offered models")
answers = run_dialog("UC4 asks for the budget", ["What can I afford?", "12,000"])
check(kinds(answers) == ["ask", "answer"] and "your budget" in answers[0]["text"], "UC4 asks for the budget")
answers = run_dialog("UC4 after a Golf check", [GOLF, "What can I buy for 10,000 €?"])
models = [row["Model"] for row in answers[1]["table"]]
check(len(models) > 1 and "(" not in answers[1]["text"], "UC4 ignores the Golf from before: many models, no filter")

# UC7: paste an advert text (German style: "EZ 03/2018", "60.000 km", "Preis: 16.900 €")
ADVERT = ("Here is an advert: VW Golf 1.5 TSI, EZ 03/2018, HU 05/2025, 60.000 km, Benzin, Automatik, "
          "110 kW (150 PS), Preis: 16.900 € VB")
answers = run_dialog("UC7 advert", [ADVERT])
check(kinds(answers) == ["answer"] and answers[0]["card"]["verdict"] is not None, "UC7 verdict from one advert")
check("2018, 60,000 km, 16,900 €" in answers[0]["text"], "UC7 reads the first registration, not the HU date")
# "listing my car for sale" is a seller (UC8), not an advert to check (UC7).
answers = run_dialog("Seller, not advert", ["I'm listing my car for sale, BMW 320d 2016, 128,000 km"])
check(kinds(answers) == ["answer"] and "Fair price" in dict(answers[0]["card"]["numbers"]), "for sale -> sell answer")

# UC12: brand that keeps its value best
answers = run_dialog("UC12 best brand", ["Which brand keeps its value best?"])
check(kinds(answers) == ["answer"] and len(answers[0]["table"]) == 5, "UC12 table of the best brands")
answers = run_dialog("UC12 one brand", ["Does BMW keep its value?"])
check("BMW: about" in answers[0]["text"], "UC12 place of the named brand")

# UC13: diesel vs petrol prices
answers = run_dialog("UC13 fuel", ["Is a 2018 Golf cheaper as diesel or petrol?"])
fuels = [row["Fuel"] for row in answers[0]["table"]]
check(kinds(answers) == ["answer"] and fuels == ["Diesel", "Petrol"], "UC13 one row per fuel")
answers = run_dialog("UC13 asks for the year", ["Diesel or petrol for a BMW 320?", "2016"])
check(kinds(answers) == ["ask", "answer"], "UC13 asks for the year")

# UC16: voice. A transcript goes through the same reply() as typed text. Google writes
# it without commas ("128000 km"), so this is the real form of a spoken message.
typed = run_dialog("UC16 typed", [SELLER])
heard = run_dialog("UC16 transcript", ["I want to sell my BMW 320d 2016 automatic 128000 km"])
check(typed[0]["text"] == heard[0]["text"], "UC16 transcript -> same answer as typed text")
check(len(text_to_speech("hello") or b"") > 0, "UC16 text_to_speech gives audio bytes")

print(f"\nAll {passed} checks passed.")
