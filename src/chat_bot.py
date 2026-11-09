"""Dialog manager of the FairWheel chatbot: find the task, collect the car details, answer.

The state is a plain dict, so the dialogs can be tested without the app (code_12_test_chat.py).
"""
from src.chat_answers import (
    advert_answer, average_answer, budget_answer, buy_answer, cheaper_answer, compare_answer, complete, fuel_answer,
    help_answer, mileage_answer, negotiate_answer, next_year_answer, price_check_answer, quick_vs_max_answer,
    sell_answer, value_brand_answer,
)
from src.chat_parser import detect_intent, extract_car
from src.features import FIRST_YEAR, REFERENCE_YEAR

SLOTS = ["brand", "model", "year", "mileage", "price", "power_kw", "fuel", "transmission"]
OFFER = ["model", "year", "mileage", "price"]
CAR = ["model", "year", "mileage"]
# The details each task needs.
NEEDS = {"buy": OFFER, "cheaper": OFFER, "negotiate": OFFER, "compare": OFFER, "price_check": OFFER,
         "sell": CAR, "next_year": CAR, "quick_vs_max": CAR, "mileage_check": CAR, "average": ["model", "year"],
         "advert": OFFER, "budget": ["price"], "value_brand": [], "fuel_compare": ["model", "year"]}
# The function that answers each task (UC3 "compare" needs two cars, see _compare).
ANSWERS = {"buy": buy_answer, "cheaper": cheaper_answer, "negotiate": negotiate_answer,
           "price_check": price_check_answer, "sell": sell_answer, "next_year": next_year_answer,
           "quick_vs_max": quick_vs_max_answer, "mileage_check": mileage_answer, "average": average_answer,
           "advert": advert_answer, "budget": budget_answer, "value_brand": value_brand_answer,
           "fuel_compare": fuel_answer}
USER_TYPE = {"buy": "buy", "cheaper": "buy", "negotiate": "buy", "compare": "buy", "advert": "buy",
             "sell": "sell", "next_year": "sell", "price_check": "sell", "quick_vs_max": "sell"}
# Follow-up buttons of a buyer or seller: (text sent when clicked, task it starts).
FOLLOW_UPS = {
    "buy": [("Cheaper similar cars", "cheaper"), ("What should I offer?", "negotiate"),
            ("Compare with another offer", "compare")],
    "sell": [("Value next year", "next_year"), ("Quick sale vs max price", "quick_vs_max"),
             ("Is my price too high?", "price_check")],
}
QUESTION_PARTS = {
    "task": "if you are buying or selling it",
    "model": "which car it is (brand and model)",
    "year": "the year of first registration",
    "mileage": "the mileage in km",
    "price": "the asking price",
    "budget": "your budget",
}
EXAMPLE = "Golf 2018, 60,000 km, 16,000 €"
GREETING = f"Hi, I'm FairWheel. Tell me about a car you want to buy or sell, like: {EXAMPLE}"
SORRY = (f"Sorry, I didn't catch which car you mean. Tell me the brand, model, year, mileage "
         f"and price, like: {EXAMPLE}")


def new_state():
    """A fresh conversation: no task and no car yet, only the greeting."""
    return {
        "task": None,                     # a key of NEEDS
        "car": dict.fromkeys(SLOTS),      # the car we talk about
        "other": None,                    # the second offer of a comparison (UC3)
        "asked": [],                      # the details of the last question
        "question": "",                   # the last question, to repeat it
        "messages": [{"role": "assistant", "text": GREETING}],
    }


def reply(state, text):
    """Find the task, read the details, then ask ONE question for what is missing or call ANSWERS[task]."""
    state["messages"].append({"role": "user", "text": text})
    intent = detect_intent(text, user_type=USER_TYPE.get(state["task"]))
    if intent == "help":
        return _say(state, help_answer())
    if intent == "compare":
        if _missing(state["car"], OFFER):
            return _say(state, {"kind": "sorry", "text": f"First tell me about one offer, like: {EXAMPLE}"})
        state["other"] = dict.fromkeys(SLOTS)
    # While the bot waits for details, "12,500 €" (read as "buy") is the answer, not a new task.
    if state["task"] and state["asked"] and intent in ("buy", "sell"):
        intent = "unknown"
    if intent in NEEDS:
        state["task"] = intent
    task = state["task"]
    car = state["car"]
    if task == "compare":
        car = state["other"]

    found = extract_car(text, asked=state["asked"])
    found = {slot: value for slot, value in found.items() if value is not None}
    if not found and intent == "unknown":
        if state["asked"]:
            return _say(state, {"kind": "ask", "text": "Sorry, I didn't get that. " + state["question"]})
        return _say(state, {"kind": "sorry", "text": SORRY})
    # Another brand or model is another car: forget the details of the old one.
    # A budget question (UC4) also forgets them: only the cars named in it count.
    new_model = "model" in found and car["model"] is not None and found["model"] != car["model"]
    new_brand = "brand" in found and car["brand"] is not None and found["brand"] != car["brand"]
    if new_model or new_brand or intent == "budget":
        for slot in SLOTS:
            car[slot] = None
    car.update(found)

    if task is None:
        return _say(state, _ask(state, car, ["task"]))
    if _year_outside_data(car):
        car["year"] = None
        return _say(state, _ask(state, car, ["year"], f"Sorry, my data only has cars first registered from "
                                                      f"{FIRST_YEAR} to {REFERENCE_YEAR}."))
    missing = _missing(car, NEEDS[task])
    if missing:
        return _say(state, _ask(state, car, missing[:2]))

    state["asked"] = []
    if task == "compare":
        return _say(state, _compare(state))
    if "model" not in NEEDS[task]:          # UC4 and UC12 are about many cars, so nothing is assumed
        return _say(state, ANSWERS[task](car, None, None))
    full, assumed = complete(car)
    return _say(state, _with_follow_ups(ANSWERS[task](car, full, assumed), task))


def _say(state, answer):
    """Add the answer to the history and return it."""
    state["messages"].append({"role": "assistant", **answer})
    return answer


def _compare(state):
    """UC3: the car from before against the other offer; follow-ups are then about the better deal."""
    offers = []
    for car in (state["car"], state["other"]):
        full, assumed = complete(car)
        offers.append((car, full, assumed))
    answer, better = compare_answer(offers)
    state["car"] = offers[better][0]
    state["task"] = "buy"
    state["other"] = None
    return _with_follow_ups(answer, "compare")


def _with_follow_ups(answer, task):
    """Buttons for the next question of a buyer or seller, without the one just answered."""
    answer["follow_ups"] = []
    for label, button_task in FOLLOW_UPS.get(USER_TYPE.get(task), []):
        if button_task != task:
            answer["follow_ups"].append(label)
    return answer


def _missing(car, slots):
    """The slots that are still empty."""
    return [slot for slot in slots if car[slot] is None]


def _year_outside_data(car):
    """True if the year is known but the models have no cars from that year."""
    return car["year"] is not None and not FIRST_YEAR <= car["year"] <= REFERENCE_YEAR


def _ask(state, car, slots, lead=""):
    """ONE question for the missing details; it is remembered, so it can be repeated."""
    if not lead:
        lead = "Sure!"
        if _summary(car):
            lead = f"Got it: {_summary(car)}."
    parts = []
    for slot in slots:
        if slot == "price" and state["task"] == "budget":
            slot = "budget"
        parts.append(QUESTION_PARTS[slot])
    state["asked"] = slots
    state["question"] = f"Could you tell me {' and '.join(parts)}?"
    return {"kind": "ask", "text": f"{lead} {state['question']}"}


def _summary(car):
    """What we know so far, e.g. 'Opel Corsa, 2017, 80,000 km'."""
    parts = []
    for slot in ["model", "year", "mileage", "price", "fuel", "transmission"]:
        value = car[slot]
        if value is None:
            continue
        if slot == "mileage":
            value = f"{value:,} km"
        if slot == "price":
            value = f"{value:,} € asking price"
        parts.append(str(value))
    return ", ".join(parts)
