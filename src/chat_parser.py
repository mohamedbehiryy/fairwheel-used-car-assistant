"""Understanding the chat messages of the FairWheel chatbot.

Pure functions without Streamlit, so they can be tested on their own
(code_12_test_chat.py). Everything is rule-based (keywords and regular
expressions), no language model:
- detect_intent(text): what the user wants: "buy", "sell", "help" or "unknown"
- extract_car(text): the car details in the message (missing details are None)
- asks_about_today(text): does the user ask about today's prices?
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
SELL_PHRASES = ["sell", "selling", "my car", "asking price for my"]
# "worth" counts as selling ("what is my car worth?") only when no price is
# given: "is it worth 14,000?" is a buyer who checks an offer.
BUY_PHRASES = ["buy", "buying", "deal", "offer", "they want", "wants"]
TODAY_PHRASES = ["today", "now", "nowadays", "currently", "current", "these days", "this year"]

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
PRICE_BEFORE = re.compile(r"(€|euros?|eur|for|want|wants|asking|price|pay|paying|costs?|worth)\W*$")
MILEAGE_BEFORE = re.compile(r"(mileage|odometer|driven|done)\W*$")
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


def detect_intent(text):
    """'help', 'sell', 'buy' or 'unknown' (checked in this order)."""
    plain = _plain(text)
    if _has_phrase(plain, HELP_PHRASES):
        return "help"
    price_given = extract_car(text)["price"] is not None
    if _has_phrase(plain, SELL_PHRASES) or (_has_phrase(plain, ["worth"]) and not price_given):
        return "sell"
    if price_given or _has_phrase(plain, BUY_PHRASES):
        return "buy"
    return "unknown"


def asks_about_today(text):
    """True if the user asks about current prices (the data is from 2023)."""
    return _has_phrase(_plain(text), TODAY_PHRASES)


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
    """(model, brand, match) of the best model in the text, or None.

    The longest match wins, so "Golf Variant" is preferred to "Golf" and
    "BMW 320d" to "320d".
    """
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
    """Put the numbers of the message into year, mileage, price and power.

    Rules, in this order:
    1. A unit decides: km -> mileage, € / eur / euro -> price, kW / PS / hp -> power.
    2. A word before decides: "for", "want", "price", "asking", "pay" ... -> price;
       "mileage", "driven" -> mileage.
    3. A 4-digit number from 1990 to 2030 is the year.
    4. Numbers without a unit go to the details the bot just asked for
       (asked), in that order. If the bot asked for nothing, they fill the
       details in fill_order (normally mileage, then price, the order of our
       example "Golf 2018, 60,000 km, 16,000 €"), and only numbers of at
       least 1,000 count.
    """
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

    if numbers_asked:
        targets, minimum = numbers_asked, 0
    else:
        targets, minimum = list(fill_order), MIN_UNLABELLED
    for raw, value in unlabelled:
        free = [slot for slot in targets if car[slot] is None]
        # A year that was asked for must at least look like a year ("1985").
        free = [slot for slot in free if slot != "year" or re.fullmatch(r"\d{4}", raw)]
        if free and value >= minimum:
            car[free[0]] = value


def extract_car(text, asked=(), fill_order=("mileage", "price")):
    """Car details in one message: brand, model, year, mileage, price, power_kw, fuel, transmission.

    Missing details are None. asked = details the bot just asked for, so a
    bare number like "8,500" can be put into the right place.
    """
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
    _read_numbers(plain, car, asked, fill_order)
    return car
