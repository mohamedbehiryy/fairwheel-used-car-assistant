"""Tests for the FairWheel chatbot (src/chat_parser.py and src/chat_bot.py).

Feeds the user messages of the example dialogs into the parser and the bot
and checks what was understood and how the bot behaves (asks, answers, warns).
Exact prices are not checked, because they come from the models.
Run with: .venv/bin/python code_12_test_chat.py
"""
import logging

import pandas as pd

from src.chat_bot import SORRY, new_state, reply
from src.chat_parser import detect_intent, extract_car

# The bot uses Streamlit's caching; without a running app Streamlit prints
# warnings about that, which are not important here.
logging.getLogger("streamlit").setLevel(logging.ERROR)

passed = 0


def check(condition, message):
    """assert that also counts the passed checks."""
    global passed
    assert condition, message
    passed += 1


def run_dialog(name, messages):
    """Send the messages one after another, print the dialog, return state and answers.

    Each answer also gets "asked_slots": the details the bot asked for in it.
    """
    state, answers = new_state(), []
    print(f"\n=== {name}")
    for text in messages:
        answer = dict(reply(state, text), asked_slots=list(state["asked"]))
        print(f"User: {text}\nBot ({answer['kind']}): {answer['text']}")
        answers.append(answer)
    return state, answers


def kinds(answers):
    return [answer["kind"] for answer in answers]


# D1: everything in one message -> direct answer with assumed values
text = "Golf 2014, 110,000 km, automatic, they want 14,000"
car = extract_car(text)
check(car["model"] == "Volkswagen Golf" and car["brand"] == "volkswagen", "D1 model")
check((car["year"], car["mileage"], car["price"]) == (2014, 110_000, 14_000), "D1 numbers")
check(car["transmission"] == "Automatic" and car["fuel"] is None, "D1 transmission / fuel")
check(detect_intent(text) == "buy", "D1 intent")
state, answers = run_dialog("D1", [text])
check(kinds(answers) == ["answer"], "D1 answers directly")
check(answers[0]["card"]["verdict"] in ("good deal", "fair", "overpriced"), "D1 verdict")
check("Assumed:" in answers[0]["text"] and "Petrol" in answers[0]["text"], "D1 says the assumed fuel")

# D2: slot filling over four messages, at most two details per question
state, answers = run_dialog("D2", ["I want to buy a car", "Opel Corsa", "2017, 80,000", "8,500"])
check(kinds(answers) == ["ask", "ask", "ask", "answer"], "D2 asks three times, then answers")
check(all(len(a["asked_slots"]) <= 2 for a in answers), "D2 asks for at most two details at a time")
check(answers[0]["asked_slots"] == ["model", "year"] and answers[2]["asked_slots"] == ["price"], "D2 asks the right slots")
check(state["car"]["model"] == "Opel Corsa", "D2 model")
check((state["car"]["year"], state["car"]["mileage"], state["car"]["price"]) == (2017, 80_000, 8_500),
      "D2 '2017, 80,000' -> year + mileage, '8,500' -> price (the asked slot)")

# D3: "320d" = BMW 320 with a diesel engine
text = "BMW 320d from 2016, 130,000 km, 24,000 €"
car = extract_car(text)
check(car["model"] == "BMW 320" and car["fuel"] == "Diesel", "D3 320d -> BMW 320, Diesel")
check((car["year"], car["mileage"], car["price"]) == (2016, 130_000, 24_000), "D3 numbers")
state, answers = run_dialog("D3", [text])
check(kinds(answers) == ["answer"], "D3 answers directly")
check("Diesel" not in answers[0]["card"]["assumed"], "D3 fuel was given, so it is not assumed")

# D4: question without a price -> bot asks for the price, a bare number fills it
state, answers = run_dialog("D4", ["Is a 2019 Skoda Octavia with 60,000 km a good deal?", "17,900"])
check(kinds(answers) == ["ask", "answer"], "D4 asks for the price, then answers")
check("asking price" in answers[0]["text"], "D4 asks for the asking price")
check(state["car"]["price"] == 17_900 and state["car"]["mileage"] == 60_000, "D4 '17,900' -> price")

# D7: sports car with a hyphen in the name
state, answers = run_dialog("D7", ["Jaguar F-Type 2018, 40,000 km, 52,000 €"])
check(state["car"]["model"] == "Jaguar F-Type", "D7 'F-Type' found")
check(kinds(answers) == ["answer"], "D7 answers")

# D8: implausible mileage -> ask to check, the correction gives the answer
state, answers = run_dialog("D8", ["Golf 2023 with 200,000 km for 19,000", "Sorry, 20,000 km"])
check(kinds(answers) == ["check", "answer"], "D8 asks to check the mileage, then answers")
check("mileage" in answers[0]["text"], "D8 names the value to check")
check(state["car"]["mileage"] == 20_000 and state["car"]["price"] == 19_000, "D8 correction applied")

# D9: no car at all ("one" must not be read as a MINI One)
check(extract_car("Is the red one better?")["model"] is None, "D9 'one' is not a car model")
state, answers = run_dialog("D9", ["Is the red one better?"])
check(kinds(answers) == ["sorry"] and answers[0]["text"] == SORRY, "D9 sorry message")

# D10: help, with the test scores from docs/models/final_metrics.csv
state, answers = run_dialog("D10", ["How do you know what's fair?"])
metrics = pd.read_csv("docs/models/final_metrics.csv").set_index(["model", "training data"])
error = metrics.loc[("price", "real"), "median error (%)"]
accuracy = metrics.loc[("deal", "real"), "accuracy"]
check(kinds(answers) == ["help"], "D10 help answer")
check(f"{error:.1f} %" in answers[0]["text"] and f"{accuracy * 100:.0f} %" in answers[0]["text"],
      "D10 scores read from final_metrics.csv")
check("2023" in answers[0]["text"], "D10 mentions that the data is from 2023")

# Seller (UC8): fair price + range
text = "I want to sell my BMW 320d, 2016, automatic, 128,000 km"
check(detect_intent(text) == "sell", "Seller intent")
state, answers = run_dialog("Seller", [text])
car = state["car"]
check((car["model"], car["fuel"], car["transmission"], car["mileage"]) == ("BMW 320", "Diesel", "Automatic", 128_000),
      "Seller slots")
card = answers[0]["card"]
check(kinds(answers) == ["answer"] and card["type"] == "sell", "Seller answer")
check(card["low"] < card["fair"] < card["high"] and "ask for about" in answers[0]["text"], "Seller range + suggestion")

# ------------------------------------------------------------ extra checks
print("\n=== Extra checks")
for text, expected in [("110.000 km", 110_000), ("110k km", 110_000), ("110,000km", 110_000)]:
    check(extract_car(text)["mileage"] == expected, f"number format {text!r}")
check(extract_car("Golf 2018 14000 €")["price"] == 14_000, "plain number with €")
check(extract_car("Golf 2018 60000 16000")["mileage"] == 60_000, "unlabelled numbers: mileage first")
check(extract_car("Golf 2018 60000 16000")["price"] == 16_000, "unlabelled numbers: then price")
car = extract_car("Peugeot 2008 from 2019, 45.000 km, 17k")
check(car["model"] == "Peugeot 2008" and car["year"] == 2019 and car["price"] == 17_000, "Peugeot 2008 is a model")
car = extract_car("Mercedes C220d 2018")
check(car["model"] == "Mercedes-Benz C 220" and car["fuel"] == "Diesel", "C220d -> Mercedes-Benz C 220, Diesel")
check(extract_car("Ford Focus TDI 150 PS")["power_kw"] == 110, "150 PS -> 110 kW")
check(detect_intent("Is it worth 14,000?") == "buy", "'worth' with a price is a buyer")
check(detect_intent("What's my car worth?") == "sell", "'worth' without a price is a seller")

_, answers = run_dialog("Quick-start buttons", ["Check an offer"])
check(kinds(answers) == ["ask"], "'Check an offer' asks for details")
state, answers = run_dialog("Quick-start: price my car", ["Price my car"])
check(state["intent"] == "sell" and kinds(answers) == ["ask"], "'Price my car' starts a sale")
_, answers = run_dialog("Quick-start: help", ["How does this work?"])
check(kinds(answers) == ["help"], "'How does this work?' is help")

_, answers = run_dialog("Brand only", ["I want to sell my BMW"])
check(kinds(answers) == ["ask"] and "Which BMW model" in answers[0]["text"], "brand only -> asks for the model")

_, answers = run_dialog("Year out of range", ["Golf 1992, 200,000 km, 1,500 €"])
check(kinds(answers) == ["check"] and "1995" in answers[0]["text"], "year before 1995 is explained")

_, answers = run_dialog("Electric + manual", ["Renault ZOE 2019, 30,000 km, manual, 15,000 €", "yes"])
check(kinds(answers) == ["check", "answer"], "electric + manual: asks once, then answers")
check("double-check" in answers[1]["text"], "kept value comes with a note")

_, answers = run_dialog("Rare model", ["Maserati Ghibli 2019, 50,000 km, 45,000 €"])
check("rough guide" in answers[0]["text"], "rare model -> rough guide")

_, answers = run_dialog("Old car", ["Golf 2008, 150,000 km, 4,000 €"])
check("older than 13 years" in answers[0]["text"], "old car -> precision note")

_, answers = run_dialog("Today's prices", ["What's my Golf 2018 with 60,000 km worth today?"])
check("2023" in answers[0]["text"] and kinds(answers) == ["answer"], "today's prices -> data from 2023")

print(f"\nAll {passed} checks passed.")
