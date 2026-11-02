"""Dialog manager of the FairWheel chatbot (slot filling with simple rules).

The bot collects the details it needs (the "slots"), asks for at most two
missing details at a time and then answers with the trained models. The
conversation state is a plain dict that the chat page keeps in
st.session_state, so the dialogs can also be tested without the app
(code_12_test_chat.py).

Every answer is a dict: "kind" (ask, check, answer, help, sorry), "text" and,
for results, a "card" with the numbers for the result card.
"""
from src.assistant import (
    MAX_KM_PER_YEAR, class_from_ratio, dataset_size, estimate_price, final_metric, known_models,
    load_csv, make_input_row, median_error, rate_offer,
)
from src.chat_parser import asks_about_today, detect_intent, extract_car
from src.features import FIRST_YEAR, REFERENCE_YEAR
from src.labels import GOOD_DEAL_MAX_RATIO, OVERPRICED_MIN_RATIO

# The chat uses the models trained on real data; the Buyer and Seller pages
# let the user compare them with the models trained on real + fake data.
MODELS = "Real data"
SLOTS = ["brand", "model", "year", "mileage", "price", "power_kw", "fuel", "transmission"]
REQUIRED = {"buy": ["model", "year", "mileage", "price"], "sell": ["model", "year", "mileage"]}
QUESTION_PARTS = {
    "model": "which car it is (brand and model)",
    "year": "the year of first registration",
    "mileage": "the mileage in km",
    "price": "the asking price",
}
# In the error analysis of code_10_tune_evaluate.py the price error grows a
# lot for cars older than 13 years.
OLD_CAR_YEARS = 13
EXAMPLE = "Golf 2018, 60,000 km, 16,000 €"
GREETING = f"Hi, I'm FairWheel. Tell me about a car you want to buy or sell, like: {EXAMPLE}"
SORRY = (f"Sorry, I didn't catch which car you mean. Tell me the brand, model, year, mileage "
         f"and price, like: {EXAMPLE}")
VERDICTS = {"good deal": "That's a good deal.", "fair": "That's a fair price.",
            "overpriced": "That's overpriced."}
DATA_NOTE = f"My prices come from {REFERENCE_YEAR} offers, so today's prices may be different."


def euro(value):
    """Prices are rounded to 100 €: the models are not more exact than that."""
    return f"{round(value, -2):,.0f} €"


def new_state():
    """A fresh conversation: no car yet, only the greeting."""
    return {
        "intent": None,                   # "buy" or "sell"
        "car": dict.fromkeys(SLOTS),      # what the user told us so far
        "asked": [],                      # the slots of the last question
        "question": "",                   # the last question, to repeat it
        "checked": [],                    # unusual values we already asked about
        "pending_check": False,           # True while waiting for "is this value right?"
        "messages": [{"role": "assistant", "text": GREETING}],
    }


def reply(state, text):
    """Answer one user message and add both messages to the history."""
    state["messages"].append({"role": "user", "text": text})
    answer = respond(state, text)
    state["messages"].append({"role": "assistant", **answer})
    return answer


def respond(state, text):
    intent = detect_intent(text)
    if intent == "help":
        return help_answer()
    if intent in REQUIRED:
        state["intent"] = intent
    car = state["car"]
    found = extract_car(text, asked=state["asked"], fill_order=_fill_order(state))
    found = {slot: value for slot, value in found.items() if value is not None}
    if state["intent"] is None and "price" in found:
        state["intent"] = "buy"           # a price means the user is checking an offer
    # A new brand without a model is another car, so the old model is dropped.
    if "brand" in found and "model" not in found and found["brand"] != car["brand"]:
        car["model"] = None
    car.update(found)
    notes = [DATA_NOTE] if asks_about_today(text) else []

    if not found and intent == "unknown":
        if state["pending_check"]:
            pass                          # e.g. "yes, that's right" after we asked to check a value
        elif state["asked"]:
            return _question(state, state["asked"], state["question"], prefix="Sorry, I didn't get that. ")
        elif notes:
            return {"kind": "sorry", "text": f"{DATA_NOTE} Tell me about a car and I'll tell you its "
                                             f"fair price, like: {EXAMPLE}"}
        else:
            return {"kind": "sorry", "text": SORRY}

    if car["model"] is None and car["brand"] is not None:
        return _ask_model(state)
    if state["intent"] is None:
        return _question(state, ["intent"], f"Got it: {_summary(car)}. Are you buying this car or selling it?")
    if car["year"] is not None and not FIRST_YEAR <= car["year"] <= REFERENCE_YEAR:
        year, car["year"] = car["year"], None
        return _question(state, ["year"], f"Sorry, I can't estimate a car from {year}: my data only has "
                         f"cars first registered from {FIRST_YEAR} to {REFERENCE_YEAR}. Is the year right?",
                         kind="check")
    missing = [slot for slot in REQUIRED[state["intent"]] if car[slot] is None]
    if missing:
        return _ask(state, missing[:2])   # at most two details per question

    full, assumed = _complete(car)
    issues = _issues(full)
    new_issues = [issue for issue in issues if issue[0] not in state["checked"]]
    if new_issues:
        # Ask once. If the user keeps the value, the answer comes with a note.
        key, slot, question = new_issues[0]
        state["checked"].append(key)
        state["pending_check"] = True
        return _question(state, [slot], question, kind="check")
    state["asked"], state["pending_check"] = [], False
    if issues:
        notes.insert(0, "I used the values you gave, but please double-check them.")
    if car["model"] not in known_models(MODELS):
        notes.append("Few offers for this model, so treat this as a rough guide.")
    if REFERENCE_YEAR - car["year"] > OLD_CAR_YEARS:
        notes.append(f"For cars older than {OLD_CAR_YEARS} years my estimates are less precise.")
    if state["intent"] == "buy":
        return _buy_answer(car, full, assumed, notes)
    return _sell_answer(car, full, assumed, notes)


def help_answer():
    """How FairWheel works. All numbers are read from the data and metrics files."""
    error = final_metric("price", MODELS, "median error (%)")
    accuracy = final_metric("deal", MODELS, "accuracy")
    text = (
        f"I learned prices from {dataset_size('real training cars'):,} real AutoScout24 offers from "
        f"{REFERENCE_YEAR}. An offer counts as a good deal or overpriced when it is at least "
        f"{(1 - GOOD_DEAL_MAX_RATIO) * 100:.0f} % cheaper or {(OVERPRICED_MIN_RATIO - 1) * 100:.0f} % more "
        f"expensive than similar cars (same model, year, mileage, fuel, gearbox and power). On "
        f"{dataset_size('real test cars'):,} test cars I had never seen, half of my price estimates were "
        f"within {error:.1f} % and {accuracy * 100:.0f} % of my verdicts were right, but prices today may "
        f"differ from {REFERENCE_YEAR}."
    )
    return {"kind": "help", "text": text}


def _fill_order(state):
    """Where numbers without a unit go when the bot did not ask for anything.

    First the missing mileage and price; if both are known, a new number most
    likely changes the price (buyer) or the mileage (seller).
    """
    missing = [slot for slot in ("mileage", "price") if state["car"][slot] is None]
    if missing:
        return missing
    return ["mileage"] if state["intent"] == "sell" else ["price"]


def _question(state, asked, text, kind="ask", prefix=""):
    state["asked"], state["question"] = asked, text
    return {"kind": kind, "text": prefix + text}


def _ask(state, slots):
    known = _summary(state["car"])
    lead = f"Got it: {known}. " if known else "Sure! "
    return _question(state, slots, f"{lead}Could you tell me {' and '.join(QUESTION_PARTS[s] for s in slots)}?")


def _ask_model(state):
    """The brand is known but not the model: suggest the most offered models."""
    options = load_csv("data/car-options.csv")
    models = options[options["brand"] == state["car"]["brand"]].sort_values("offers", ascending=False)
    brand_name = models["brand_name"].iloc[0]
    examples = [model[len(brand_name):].strip() for model in models["model"].head(3)]
    examples = ", ".join(examples[:-1]) + " or " + examples[-1] if len(examples) > 1 else examples[0]
    return _question(state, ["model"], f"Which {brand_name} model is it, for example {examples}? "
                     f"I only know models with enough offers in my data.")


def _summary(car):
    """What the user told us so far, e.g. 'Opel Corsa, 2017, 80,000 km'."""
    parts = [car["model"], car["year"] and str(car["year"]),
             car["mileage"] is not None and f"{car['mileage']:,} km",
             car["price"] is not None and f"{car['price']:,} € asking price",
             car["fuel"], car["transmission"]]
    return ", ".join(part for part in parts if part)


def _complete(car):
    """Fill power, fuel, transmission and colour with typical values and say which were assumed."""
    options = load_csv("data/car-options.csv")
    typical = options[options["model"] == car["model"]].iloc[0]
    fuel = car["fuel"] or typical["fuel_type"]
    if car["transmission"]:
        transmission = car["transmission"]
    elif fuel == "Electric":
        transmission = "Automatic"        # electric cars have no manual gearbox (same rule as the car form)
    else:
        transmission = typical["transmission_type"]
    full = {
        "brand": car["brand"], "model": car["model"], "year": car["year"], "mileage_in_km": car["mileage"],
        "power_kw": car["power_kw"] or int(typical["power_kw"]), "fuel_type": fuel,
        "transmission_type": transmission,
        # Colour hardly changes the price, so the bot does not ask for it.
        "color": load_csv("data/real-data-sample.csv")["color"].mode()[0],
    }
    typical_values = [f"{full['power_kw']} kW"] if not car["power_kw"] else []
    typical_values += [fuel] if not car["fuel"] else []
    typical_values += [transmission] if not car["transmission"] else []
    assumed = f"{', '.join(typical_values)} (typical for this model), " if typical_values else ""
    return full, f"Assumed: {assumed}colour {full['color']} (the most common)."


def _issues(full):
    """Values that are possible but most likely a typo: (key, slot to ask for, question)."""
    issues = []
    # km_per_year is calculated by add_features, exactly like for the models.
    if make_input_row(full)["km_per_year"].iloc[0] > MAX_KM_PER_YEAR:
        issues.append((f"mileage {full['year']} {full['mileage_in_km']}", "mileage",
                       f"{full['mileage_in_km']:,} km is a lot for a car from {full['year']}: that is more "
                       f"than {MAX_KM_PER_YEAR:,} km a year. Could you check the mileage?"))
    if full["fuel_type"] == "Electric" and full["transmission_type"] == "Manual":
        issues.append((f"transmission {full['model']}", "transmission",
                       "Electric cars almost never have a manual gearbox. Is it really manual?"))
    return issues


def _short_plural(model):
    """'Volkswagen Golf' -> 'Golfs', 'BMW 320' -> '320s', for "Similar Golfs cost ..."."""
    options = load_csv("data/car-options.csv")
    brand_name = options.loc[options["model"] == model, "brand_name"].iloc[0]
    name = model[len(brand_name):].strip()
    return f"{name}s" if name[-1].isalnum() and not name.lower().endswith("s") else f"{name} cars"


def _title(full):
    return (f"{full['model']} · {full['year']} · {full['mileage_in_km']:,} km · "
            f"{full['fuel_type']} · {full['transmission_type']}")


def _buy_answer(car, full, assumed, notes):
    """Verdict first (deal model), then the reason in euros (price model)."""
    asking = car["price"]
    fair = estimate_price(full, MODELS)
    verdict = rate_offer(full, asking, MODELS)
    difference = asking - fair
    similar = f"Similar {_short_plural(car['model'])} cost about {euro(fair)}"
    if abs(difference) < 100:
        reason = f"{similar}, almost exactly the asking price."
    elif difference < 0:
        reason = f"{similar}, so you'd save around {euro(-difference)}."
    else:
        reason = f"{similar}, so you'd pay around {euro(difference)} more."
    lines = [f"{VERDICTS[verdict]} {reason}"]
    # The two models are trained separately. If the price difference alone
    # gives another class (same limits as the labels), the offer is near a limit.
    if class_from_ratio(asking / fair) != verdict:
        lines.append("This offer is close to a limit, so check it carefully.")
    card = {"type": "buy", "title": _title(full), "verdict": verdict, "fair": fair, "asking": asking,
            "assumed": assumed}
    return {"kind": "answer", "text": "\n\n".join(lines + notes + [assumed]), "card": card}


def _sell_answer(car, full, assumed, notes):
    """Fair price plus a realistic range from the model's typical error on the test cars."""
    fair = estimate_price(full, MODELS)
    error = median_error(MODELS) / 100
    low, high = fair * (1 - error), fair * (1 + error)
    text = (f"Your {car['model']} is worth about {euro(fair)}. A realistic asking price is {euro(low)} "
            f"to {euro(high)}, so I'd ask for about {euro(high)} and leave room to negotiate.")
    card = {"type": "sell", "title": _title(full), "fair": fair, "low": low, "high": high,
            "error": error, "assumed": assumed}
    return {"kind": "answer", "text": "\n\n".join([text] + notes + [assumed]), "card": card}
