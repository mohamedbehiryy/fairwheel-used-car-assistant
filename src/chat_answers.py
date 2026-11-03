"""Answers of the FairWheel chatbot, one function per use case.

Each answer is a dict: "kind", "text", "card" and "table". A card is
{"title", "verdict" (or None), "numbers": [(label, value), ...], "assumed"}.
"""
import math

from src.assistant import (
    MAX_KM_PER_YEAR, MODELS_DISAGREE, SIMILAR_MILEAGE, SIMILAR_YEARS, class_from_ratio, dataset_size, estimate_price,
    final_metric, known_models, load_csv, median_error, offers_for, rate_offer, similar_offers,
    typical_km_per_year,
)
from src.features import REFERENCE_YEAR
from src.labels import GOOD_DEAL_MAX_RATIO, OVERPRICED_MIN_RATIO

MODELS = "Real data"          # the chat uses the models trained on real data
OLD_CAR_YEARS = 13            # for older cars the price error grows a lot (code_10)
MIN_OFFERS = 10               # fewer offers in a lookup -> rough guide
ABOUT_EQUAL_POINTS = 3        # two offers closer than 3 % points are about equal
SUSPICIOUS_RATIO = 0.70       # cheaper cars below 70 % of the fair price: damage or data errors
VERDICTS = {"good deal": "That's a good deal.", "fair": "That's a fair price.",
            "overpriced": "That's overpriced."}
PRICE_CHECK = {"overpriced": "Yes, that's probably too high", "fair": "No, that's fine",
               "good deal": "No, it's even low"}


# ------------------------------------------------------------------ helpers
def euro(value):
    """Round to 100 €: the models are not more exact than that."""
    return f"{round(value, -2):,.0f} €"


def round_down(value):
    """Round down to 100 €, so a price stays inside its deal class."""
    return math.floor(value / 100) * 100


def km(value):
    """Round to 100 km."""
    return f"{round(value, -2):,.0f} km"


def short_name(model):
    """'Volkswagen Golf' -> 'Golf'."""
    options = load_csv("data/car-options.csv")
    brand_name = options.loc[options["model"] == model, "brand_name"].iloc[0]
    return model[len(brand_name):].strip()


def plural(model):
    """'Volkswagen Golf' -> 'Golfs', 'BMW 320' -> '320s'."""
    name = short_name(model)
    if name[-1].isalnum() and not name.lower().endswith("s"):
        return f"{name}s"
    return f"{name} cars"


def title(full):
    """Card title: the car with all values the models used."""
    return (f"{full['model']} · {full['year']} · {full['mileage_in_km']:,} km · "
            f"{full['fuel_type']} · {full['transmission_type']}")


def complete(car):
    """Fill power, fuel, gearbox and colour with typical values; return the car and 'Assumed: ...'."""
    options = load_csv("data/car-options.csv")
    typical = options[options["model"] == car["model"]].iloc[0]
    full = {"brand": car["brand"], "model": car["model"], "year": car["year"], "mileage_in_km": car["mileage"],
            "power_kw": car["power_kw"], "fuel_type": car["fuel"], "transmission_type": car["transmission"],
            "color": load_csv("data/real-data-sample.csv")["color"].mode()[0]}
    if full["mileage_in_km"] is None:             # the average price (UC14) needs no mileage
        full["mileage_in_km"] = int(typical["mileage_in_km"])
    assumed = []
    if full["power_kw"] is None:
        full["power_kw"] = int(typical["power_kw"])
        assumed.append(f"{full['power_kw']} kW")
    for column in ["fuel_type", "transmission_type"]:
        if full[column] is None:
            full[column] = typical[column]
            assumed.append(full[column])
    text = "Assumed: "
    if assumed:
        text += f"{', '.join(assumed)} (typical for this model), "
    return full, text + f"colour {full['color']} (the most common)."


def model_notes(car):
    """Warnings when the model estimate is less reliable for this car."""
    notes = []
    if car["model"] not in known_models(MODELS):
        notes.append("Few offers for this model, so treat this as a rough guide.")
    if REFERENCE_YEAR - car["year"] > OLD_CAR_YEARS:
        notes.append(f"For cars older than {OLD_CAR_YEARS} years my estimates are less precise.")
    km_per_year = car["mileage"] / max(REFERENCE_YEAR - car["year"], 1)     # same rule as add_features
    if km_per_year > MAX_KM_PER_YEAR:
        notes.append(f"This mileage is unusual (more than {MAX_KM_PER_YEAR:,} km a year), so please double-check it.")
    return notes


def make_card(heading, numbers, verdict=None):
    """A result card: title, verdict (or None) and (label, value) pairs."""
    return {"title": heading, "verdict": verdict, "numbers": numbers}


def answer(lines, car=None, assumed=None, card=None, table=None):
    """The answer dict; answers from the models also get the reliability notes and the assumed values."""
    text = list(lines)
    if assumed:
        text += model_notes(car)
        text.append(assumed)
    if card:
        card["assumed"] = assumed
    return {"kind": "answer", "text": "\n\n".join(text), "card": card, "table": table}


def check_offer(full, price):
    """Fair price (price model), verdict (deal model) and a note if the two models disagree."""
    fair = estimate_price(full, MODELS)
    verdict = rate_offer(full, price, MODELS)
    notes = []
    if class_from_ratio(price / fair) != verdict:
        notes.append(MODELS_DISAGREE)
    return fair, verdict, notes


def offer_numbers(fair, price):
    """Card numbers of an offer: fair price, asking price and the difference."""
    difference = price - fair
    return [("Fair price", euro(fair)), ("Asking price", f"{price:,} €"),
            ("Difference", f"{round(difference, -2):+,.0f} € ({difference / fair:+.0%})")]


def price_range(full):
    """Fair price and realistic range (± the median error of the price model on the test cars)."""
    fair = estimate_price(full, MODELS)
    error = median_error(MODELS) / 100
    return fair, fair * (1 - error), fair * (1 + error)


def year_offers(car):
    """Real offers of the car's model and year, a name like '2018 Golf' and a note if they are few."""
    offers = offers_for(car["model"], car["year"])
    name = f"{car['year']} {short_name(car['model'])}"
    notes = []
    if len(offers) < MIN_OFFERS:
        notes.append(f"Only {len(offers)} offers, so treat this as a rough guide.")
    return offers, name, notes


# ---------------------------------------------------------------- use cases
def help_answer():
    """UC15: how FairWheel works, with the numbers from the data and metrics files."""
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


def buy_answer(car, full, assumed):
    """UC1: verdict first (deal model), then the difference in euros (price model)."""
    asking = car["price"]
    fair, verdict, disagree = check_offer(full, asking)
    difference = asking - fair
    similar = f"Similar {plural(car['model'])} cost about {euro(fair)}"
    if abs(difference) < 100:
        reason = f"{similar}, almost exactly the asking price."
    elif difference < 0:
        reason = f"{similar}, so you'd save around {euro(-difference)}."
    else:
        reason = f"{similar}, so you'd pay around {euro(difference)} more."
    lines = [f"{VERDICTS[verdict]} {reason}"] + disagree
    return answer(lines, car, assumed, make_card(title(full), offer_numbers(fair, asking), verdict))


def sell_answer(car, full, assumed):
    """UC8: fair price and a realistic asking price."""
    fair, low, high = price_range(full)
    text = (f"Your {car['model']} is worth about {euro(fair)}. A realistic asking price is {euro(low)} "
            f"to {euro(high)}, so I'd ask for about {euro(high)} and leave room to negotiate.")
    numbers = [("Fair price", euro(fair)), ("Realistic range", f"{euro(low)} – {euro(high)}"),
               ("Suggested asking price", euro(high))]
    return answer([text], car, assumed, make_card(title(full), numbers))


def cheaper_answer(car, full, assumed):
    """UC2: up to 3 real offers like this car that cost less, cheapest first."""
    asking = car["price"]
    similar = similar_offers(full)
    similar = similar[similar["price_in_euro"] >= SUSPICIOUS_RATIO * estimate_price(full, MODELS)]
    cheaper = similar[similar["price_in_euro"] < asking].sort_values("price_in_euro")
    name = plural(car["model"])
    if similar.empty:
        text = f"I can't tell: I found no similar {name} in my data."
    elif cheaper.empty:
        text = f"No, your offer is already among the cheapest: all {len(similar)} similar {name} in my data cost more."
    else:
        cheapest = cheaper["price_in_euro"].iloc[0]
        text = (f"Yes: {len(cheaper)} of {len(similar)} similar {name} in my data are cheaper. The "
                f"cheapest costs {euro(cheapest)}, about {euro(asking - cheapest)} less than your offer.")
    criteria = (f"Similar means: same model, fuel and gearbox, at most {SIMILAR_YEARS} year apart and "
                f"{SIMILAR_MILEAGE * 100:.0f} % more or less mileage. Offers below {SUSPICIOUS_RATIO * 100:.0f} % "
                f"of the fair price are left out (most likely damage or errors). These are {REFERENCE_YEAR} offers.")
    table = []
    for offer in cheaper.head(3).itertuples():
        price = int(offer.price_in_euro)
        table.append({"Year": int(offer.year), "Mileage": f"{int(offer.mileage_in_km):,} km",
                      "Price": f"{price:,} €", "Cheaper by": f"{asking - price:,} €"})
    return answer([text, criteria], car, assumed, table=table)


def negotiate_answer(car, full, assumed):
    """UC5: first offer = lower end of the realistic range, maximum = upper end."""
    asking = car["price"]
    fair, low, high = price_range(full)
    if asking <= low:
        lines = [f"This offer is already at the lower end of the realistic range ({euro(low)} to {euro(high)}), "
                 f"so I wouldn't push hard on the price. Better check the car's condition instead: service "
                 f"history, accident damage and tyres."]
        return answer(lines, car, assumed)
    maximum = min(high, asking)
    lines = [f"Offer about {euro(low)} first and don't go above {euro(maximum)}. My fair price is about "
             f"{euro(fair)}, the realistic range is {euro(low)} to {euro(high)}."]
    numbers = [("First offer", euro(low)), ("Fair price", euro(fair)), ("Maximum", euro(maximum))]
    return answer(lines, car, assumed, make_card(title(full), numbers))


def compare_answer(offers):
    """UC3: offers = [(car, full, assumed), (car, full, assumed)]; returns the answer and the better offer's index."""
    names = [short_name(offers[0][0]["model"]), short_name(offers[1][0]["model"])]
    if names[0] == names[1]:
        names = [f"first {names[0]}", f"second {names[1]}"]
    ratios, table, notes = [], [], []
    for name, (car, full, assumed) in zip(names, offers):
        fair, verdict, disagree = check_offer(full, car["price"])
        ratios.append(car["price"] / fair)
        table.append({"Offer": name, "Year": car["year"], "Mileage": f"{car['mileage']:,} km",
                      "Asking price": f"{car['price']:,} €", "Fair price": euro(fair),
                      "vs fair price": f"{(ratios[-1] - 1) * 100:+.0f} %", "Verdict": verdict})
        for note in disagree + model_notes(car) + [assumed]:
            notes.append(f"{name[0].upper()}{name[1:]}: {note}")
    # The better deal has the lower asking price compared with its OWN fair price.
    better = 0
    if ratios[1] < ratios[0]:
        better = 1
    differences = (f"compared with the fair price: {names[0]} {table[0]['vs fair price']}, "
                   f"{names[1]} {table[1]['vs fair price']}")
    if abs(ratios[0] - ratios[1]) * 100 < ABOUT_EQUAL_POINTS:
        head = f"They're about equal {differences}."
    else:
        head = f"The {names[better]} is the better deal {differences}."
    return answer([head] + notes, table=table), better


def next_year_answer(car, full, assumed):
    """UC9: the price model again, one year older and with a typical year of km more."""
    km_per_year = typical_km_per_year(car["model"])
    now = estimate_price(full, MODELS)
    older = dict(full, year=full["year"] - 1, mileage_in_km=full["mileage_in_km"] + round(km_per_year))
    later = estimate_price(older, MODELS)
    loss = max(now - later, 0)
    if loss < 100:
        text = f"Next year your {car['model']} will be worth about the same: about {euro(later)}."
    else:
        text = (f"Next year your {car['model']} will be worth about {euro(later)}: about {euro(loss)} "
                f"({loss / now * 100:.0f} %) less than today's {euro(now)}.")
    detail = (f"I assumed it is one year older and you drive about {km(km_per_year)} in that year (typical "
              f"for a {short_name(car['model'])}). Both prices are at {REFERENCE_YEAR} levels.")
    numbers = [("Today", euro(now)), ("Next year", euro(later)),
               ("Loss", f"{euro(loss)} ({loss / now * 100:.0f} %)")]
    return answer([text, detail], car, assumed, make_card(title(full), numbers))


def price_check_answer(car, full, assumed):
    """UC10: the seller's planned price, judged by the deal model like a buyer would see it."""
    planned = car["price"]
    fair, verdict, disagree = check_offer(full, planned)
    max_fair = round_down(fair * OVERPRICED_MIN_RATIO - 1)
    lines = [f"{PRICE_CHECK[verdict]}: buyers will likely see {planned:,} € as '{verdict}'. The highest price "
             f"that still counts as fair is about {max_fair:,} €.",
             f"My fair price for your {short_name(car['model'])} is about {euro(fair)}."] + disagree
    return answer(lines, car, assumed, make_card(title(full), offer_numbers(fair, planned), verdict))


def quick_vs_max_answer(car, full, assumed):
    """UC11: quick sale = highest price that is still a good deal, max = highest that is still fair."""
    fair = estimate_price(full, MODELS)
    quick = round_down(fair * GOOD_DEAL_MAX_RATIO)
    maximum = round_down(fair * OVERPRICED_MIN_RATIO - 1)
    lines = [
        f"For a quick sale, ask about {quick:,} €: buyers would still see that as a good deal. The most "
        f"you can ask while it still counts as fair is about {maximum:,} €.",
        f"Both come from my fair price of about {euro(fair)} and the deal limits "
        f"({GOOD_DEAL_MAX_RATIO * 100:.0f} % and {OVERPRICED_MIN_RATIO * 100:.0f} % of the fair price).",
        "My data has no selling times, so I can't measure how fast a car sells. A lower price usually "
        "sells faster, but that is not measured.",
    ]
    numbers = [("Quick sale", f"{quick:,} €"), ("Fair price", euro(fair)), ("Max price", f"{maximum:,} €")]
    return answer(lines, car, assumed, make_card(title(full), numbers))


def mileage_answer(car, full, assumed):
    """UC6: km per year compared with real offers of the same model and year (from the data, no model)."""
    offers, name, few = year_offers(car)
    if offers.empty:
        return answer([f"I can't tell: I have no {name} in my data."])
    age = max(REFERENCE_YEAR - car["year"], 1)          # same rule as add_features
    per_year = car["mileage"] / age
    low, typical, high = offers["km_per_year"].quantile([0.25, 0.5, 0.75])
    if per_year < low:
        level = "low"
    elif per_year > high:
        level = "high"
    else:
        level = "normal"
    lines = [f"That's {level} for a {name}: {car['mileage']:,} km is about {km(per_year)} a year.",
             f"Typical is about {km(typical)} a year ({km(typical * age)} in total). The middle half of the "
             f"{len(offers)} offers in my data have {km(low)} to {km(high)} a year."] + few
    numbers = [("This car", f"{km(per_year)} / year"), ("Typical", f"{km(typical)} / year"),
               ("Middle half", f"{km(low)} – {km(high)}")]
    return answer(lines, card=make_card(f"{car['model']} · {car['year']} · {len(offers)} offers", numbers))


def average_answer(car, full, assumed):
    """UC14: median price of the real offers of this model and year (from the data, no model)."""
    offers, name, few = year_offers(car)
    if offers.empty:
        return answer([f"I can't tell: I have no {name} in my {REFERENCE_YEAR} data."])
    low, median, high = offers["price_in_euro"].quantile([0.25, 0.5, 0.75])
    lines = [f"A {name} cost about {euro(median)} on average in my {REFERENCE_YEAR} data (median of "
             f"{len(offers)} offers).", f"The middle half of them cost {euro(low)} to {euro(high)}."] + few
    numbers = [("Median", euro(median)), ("Middle half", f"{euro(low)} – {euro(high)}"),
               ("Offers", f"{len(offers):,}")]
    return answer(lines, card=make_card(f"{car['model']} · {car['year']}", numbers))
