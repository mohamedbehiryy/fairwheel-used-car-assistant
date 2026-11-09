"""Understanding the chat messages of the FairWheel chatbot (keywords and regular expressions).

- detect_intent(text): what the user wants, e.g. "buy", "sell", "help", "cheaper" or "unknown"
- extract_car(text): the car details in the message (missing details are None)
"""
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------ intents
HELP_PHRASES = ["how do you know", "how sure", "reliable", "how does it work", "how does this work",
                "how accurate"]
SELL_PHRASES = ["sell", "selling", "for sale", "my car", "asking price for my"]
# "worth" counts as selling ("what is my car worth?") only when no price is
# given: "is it worth 14,000?" is a buyer who checks an offer.
BUY_PHRASES = ["buy", "buying", "deal", "offer", "they want", "wants"]
# Checked before "sell" and "buy" and in this order, because they can contain
# those words ("What should I offer?"). "Quick sale vs max price" is not a comparison.
TASK_PHRASES = [
    ("advert", ["advert", "inserat", "anzeige", "erstzulassung", "ez"]),                              # UC7
    ("value_brand", ["keep its value", "keeps its value", "keep their value", "keeps their value",    # UC12
                     "holds its value", "hold their value", "loses the least", "lose the least"]),
    ("fuel_compare", ["diesel or petrol", "petrol or diesel", "diesel vs petrol", "petrol vs diesel",  # UC13
                      "diesel and petrol", "petrol and diesel"]),
    ("budget", ["budget", "afford", "what can i buy for", "which car can i buy"]),                     # UC4
    ("negotiate", ["what should i offer", "how much should i offer", "negotiate", "negotiation",  # UC5
                   "haggle", "bargain", "first offer"]),
    ("quick_vs_max", ["quick sale", "sell quickly", "sell fast", "max price", "maximum price",     # UC11
                      "highest price"]),
    ("next_year", ["next year", "in a year", "will it lose", "lose value", "depreciation",        # UC9
                   "depreciate"]),
    # UC10. Only clear seller words: "is 14,000 too much?" from a buyer is a normal offer check.
    ("price_check", ["my price", "want to ask", "plan to ask", "planning to ask", "should i ask"]),
    ("cheaper", ["cheaper", "less expensive", "lower price", "alternatives"]),                     # UC2
    # UC6 also needs a mileage word (see MILEAGE_WORDS), so "a normal price" is not about mileage.
    ("mileage_check", ["normal", "typical", "a lot", "too many", "high mileage", "average"]),
    ("average", ["average", "usually cost", "typical price"]),                                     # UC14
    ("compare", ["compare", "comparison", "versus", "vs", "which is better", "which one is better"]),  # UC3
]
MILEAGE_WORDS = ["km", "kms", "mileage", "kilometers", "kilometres"]

# --------------------------------------------------------------- car names
# Other common ways to write a brand.
BRAND_ALIASES = {"volkswagen": ["vw"], "mercedes-benz": ["mercedes", "benz", "merc"],
                 "alfa-romeo": ["alfa"], "chevrolet": ["chevy"]}
# Brands that are also normal English words only count together with a
# model ("smart forTwo"), otherwise "a smart choice" would be a car brand.
WORD_BRANDS = {"smart", "mini", "seat", "dodge"}
# Model names that are normal words only count directly after the brand
# ("Ford Focus", "MINI One"), so "Is the red one better?" is not a MINI One.
WORD_MODELS = {"one", "up!", "leaf", "focus", "superb", "rapid", "fox", "cc", "eos", "edge", "master",
               "boxer", "combo", "adam", "karl", "fusion", "galaxy", "panda", "beetle", "puma", "ranger",
               "ka", "ka+"}
# BMW and Mercedes write the fuel as letters after the engine number:
# "320d" = diesel, "118i" = petrol, "330e" = plug-in hybrid, "C 300 de" = diesel hybrid.
ENGINE_BRANDS = {"bmw", "mercedes-benz"}
ENGINE_LETTERS = {"d": "Diesel", "cdi": "Diesel", "i": "Petrol", "e": "Hybrid", "de": "Diesel Hybrid"}
# "i" and "e" must be attached ("118i"), otherwise "BMW 320 I think" would be a petrol car.
ENGINE_SUFFIX = r"(?:(i|e)|\s?(cdi|de|d))?"
SEP = r"[\s\-./]*"                          # so "C220", "C 220", "F-Type" and "ID.3" all match
START, END = r"(?<![a-z0-9])", r"(?![a-z0-9])"

# ---------------------------------------------------- fuel and transmission
# The values are the exact categories the models were trained with. The
# lists are checked in this order, the first match wins.
FUEL_WORDS = [
    (r"diesel[\s-]*hybrid", "Diesel Hybrid"),
    (r"hybrid|plug[\s-]*in", "Hybrid"),
    (r"electric|elektro|ev|bev", "Electric"),
    (r"diesel|tdi|cdi|crdi|hdi|bluehdi|dci", "Diesel"),
    (r"petrol|gasoline|benzin\w*|tsi|tfsi", "Petrol"),
    (r"lpg|autogas", "LPG"),
    (r"cng|erdgas", "CNG"),
]
TRANSMISSION_WORDS = [
    (r"automatic|automatik|auto|dsg|tiptronic|steptronic|s[\s-]?tronic", "Automatic"),
    (r"manual|manuell|stick|schaltgetriebe", "Manual"),
]

# ----------------------------------------------------------------- numbers
NUMBER = re.compile(
    r"(?<![a-z0-9.,/])"                          # not part of a word ("A4") or of another number
    r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)"     # 110,000 | 110.000 | 14000 | 1.5
    r"\s?(k|tsd)?"                               # 110k
    r"\s?(km|kms|kilomet\w*|€|euros?|eur|kw|ps|hp)?"
    r"(?![a-z0-9])"
)
PRICE_BEFORE = re.compile(r"(€|euros?|eur|for|want|wants|asking|ask|price|pay|paying|costs?|worth|preis|budget is"
                          r"|budget of|budget|up to|under)\W*$")
MILEAGE_BEFORE = re.compile(r"(mileage|odometer|driven|done|kilometerstand|laufleistung)\W*$")
# Adverts write the first registration as month/year ("EZ 03/2018"); "HU 05/2025" is a later date.
MONTH_YEAR = re.compile(r"(?<!\d)(?:0?[1-9]|1[0-2])/((?:19|20)\d\d)(?!\d)")
YEAR_MIN, YEAR_MAX = 1990, 2030             # wider than the data, so the bot can explain the limits
# A number without a unit is only taken as mileage or price when it is at
# least this big; "2 owners" or "2.0 TDI" are neither.
MIN_UNLABELLED = 1000


def _plain(text):
    """Lower case without accents ("Škoda" -> "skoda"), so spelling details do not matter."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def _has_phrase(plain, phrases):
    return any(re.search(rf"\b{re.escape(p)}\b", plain) for p in phrases)


def _name_pattern(name):
    """Regex for a name written with or without spaces, dashes and dots."""
    return SEP.join(re.escape(w) for w in re.findall(r"[a-z0-9]+", _plain(name)))


def detect_intent(text, user_type=None):
    """'help', a task of TASK_PHRASES, 'sell', 'buy' or 'unknown'; user_type is 'buy', 'sell' or None."""
    plain = _plain(text)
    if _has_phrase(plain, HELP_PHRASES):
        return "help"
    for task, phrases in TASK_PHRASES:
        if task == "mileage_check" and not _has_phrase(plain, MILEAGE_WORDS):
            continue
        if _has_phrase(plain, phrases):
            return task
    price_given = extract_car(text)["price"] is not None
    if _has_phrase(plain, SELL_PHRASES) or (_has_phrase(plain, ["worth"]) and not price_given):
        return "sell"
    # A seller who names a price ("and 25,000?") asks if that price is too high.
    if price_given and user_type == "sell" and not _has_phrase(plain, BUY_PHRASES):
        return "price_check"
    if price_given or _has_phrase(plain, BUY_PHRASES):
        return "buy"
    return "unknown"


@lru_cache(maxsize=1)
def _car_names():
    """Regular expressions for every brand and model in data/car-options.csv."""
    options = pd.read_csv(ROOT / "data" / "car-options.csv")
    brands = {}
    for brand, brand_name in options[["brand", "brand_name"]].drop_duplicates().itertuples(index=False):
        spellings = [brand_name, brand] + BRAND_ALIASES.get(brand, [])
        brands[brand] = "(?:" + "|".join(_name_pattern(s) for s in spellings) + ")"

    models = []
    for brand, brand_name, model in options[["brand", "brand_name", "model"]].itertuples(index=False):
        suffix = ENGINE_SUFFIX if brand in ENGINE_BRANDS else ""
        # "Volkswagen Golf" -> "Golf"; "Rapid/Spaceback" can be written either way.
        for part in model[len(brand_name):].strip().split("/"):
            words = re.findall(r"[a-z0-9]+", _plain(part))
            name = SEP.join(map(re.escape, words))
            patterns = [rf"{START}{brands[brand]}{SEP}{name}{suffix}{END}"]   # always fine: "BMW 320"
            letter_number = len(words) > 1 and len(words[0]) == 1 and words[1].isdigit()
            if letter_number:
                # "C 220" alone could be normal text, "C220" (written together) is clearly a Mercedes.
                rest = "".join(SEP + re.escape(w) for w in words[2:])
                patterns.append(rf"{START}{re.escape(words[0] + words[1])}{rest}{suffix}{END}")
            elif part.isdigit():
                # A number alone is a year or a price, but "320d" or "118i" is clearly a BMW.
                if brand == "bmw":
                    patterns.append(rf"{START}{name}(?:(i|e)|(d)){END}")
            elif part.lower() not in WORD_MODELS:
                patterns.append(rf"{START}{name}{suffix}{END}")
            models.append((model, brand, [re.compile(p) for p in patterns]))
    brand_patterns = {b: re.compile(rf"{START}{p}{END}") for b, p in brands.items() if b not in WORD_BRANDS}
    return brand_patterns, models


def _find_model(plain):
    """(model, brand, match) of the longest model name in the text ("Golf Variant" before "Golf"), or None."""
    best = None
    for model, brand, patterns in _car_names()[1]:
        for pattern in patterns:
            for match in pattern.finditer(plain):
                if best is None or match.end() - match.start() > best[2].end() - best[2].start():
                    best = (model, brand, match)
    return best


def _find_word(plain, words):
    for pattern, value in words:
        if re.search(rf"\b(?:{pattern})\b", plain):
            return value
    return None


def _number_value(raw, thousands):
    """'110,000' and '110.000' -> 110000, '14.5' + 'k' -> 14500."""
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", raw):
        value = float(re.sub(r"[.,]", "", raw))
    else:
        value = float(raw.replace(",", "."))
    return int(round(value * (1000 if thousands else 1)))


def _read_numbers(plain, car, asked, fill_order):
    """Numbers -> slots: by unit, by the word before, 4 digits = year, the rest -> asked slots, then fill_order."""
    numbers_asked = [slot for slot in asked if slot in ("year", "mileage", "price")]
    # If the bot asked only for the price, "1999" is a price, not a year.
    year_allowed = not numbers_asked or "year" in numbers_asked
    unlabelled = []
    for match in NUMBER.finditer(plain):
        raw, thousands, unit = match.groups()
        value = _number_value(raw, thousands)
        before = plain[:match.start()]
        slot = None
        if unit in ("kw", "ps", "hp"):
            # 1 kW = 1.36 PS (hp is about the same as PS)
            car["power_kw"] = car["power_kw"] or (value if unit == "kw" else round(value / 1.36))
            continue
        if unit:
            slot = "mileage" if unit.startswith("k") else "price"
        elif PRICE_BEFORE.search(before) and value >= 100:
            slot = "price"
        elif MILEAGE_BEFORE.search(before):
            slot = "mileage"
        elif year_allowed and re.fullmatch(r"\d{4}", raw) and not thousands and YEAR_MIN <= value <= YEAR_MAX:
            slot = "year"
        if slot is None:
            unlabelled.append((raw, value))
        elif car[slot] is None:
            car[slot] = value

    for raw, value in unlabelled:
        # A year that was asked for must at least look like a year ("1985").
        free_asked = [slot for slot in numbers_asked
                      if car[slot] is None and (slot != "year" or re.fullmatch(r"\d{4}", raw))]
        free = [slot for slot in fill_order if car[slot] is None]
        if free_asked:
            car[free_asked[0]] = value
        elif free and value >= MIN_UNLABELLED:
            car[free[0]] = value


def extract_car(text, asked=(), fill_order=("mileage", "price")):
    """Car details in one message (missing ones are None); asked = the slots the bot just asked for."""
    plain = _plain(text)
    car = dict.fromkeys(["brand", "model", "year", "mileage", "price", "power_kw", "fuel", "transmission"])
    found = _find_model(plain)
    engine_letter = None
    if found:
        car["model"], car["brand"], match = found
        engine_letter = next((g for g in match.groups() if g), None)
        # The model name is blanked out, so "Peugeot 2008" or "C 220" are not read as numbers.
        plain = plain[:match.start()] + " " * (match.end() - match.start()) + plain[match.end():]
    else:
        car["brand"] = next((b for b, p in _car_names()[0].items() if p.search(plain)), None)
    car["fuel"] = _find_word(plain, FUEL_WORDS) or ENGINE_LETTERS.get(engine_letter)
    car["transmission"] = _find_word(plain, TRANSMISSION_WORDS)
    # UC7: of several month/year dates the earliest is the first registration.
    years = [int(year) for year in MONTH_YEAR.findall(plain)]
    if years:
        car["year"] = min(years)
        plain = MONTH_YEAR.sub(" ", plain)
    _read_numbers(plain, car, asked, fill_order)
    return car
