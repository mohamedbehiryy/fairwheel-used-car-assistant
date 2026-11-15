"""Feasibility check for the condition class (good / medium / bad).
Counts damage words and good-condition words in offer_description.
Read-only: it only reads data/original-data.csv and prints counts."""
import re
import pandas as pd

df = pd.read_csv("data/original-data.csv", low_memory=False)
text = df["offer_description"].fillna("").astype(str).str.lower()

print("Rows:", len(df))
print("Rows with a description:", (text.str.strip() != "").sum())
print("Median description length (characters):", int(text.str.len().median()))

bad_words = ["unfallwagen", "unfallschaden", "motorschaden", "getriebeschaden",
             "hagelschaden", "defekt", "bastler", "nicht fahrbereit"]
good_words = ["unfallfrei", "scheckheft", "neuwertig", "garantie", "1. hand"]

def count(words):
    for w in words:
        n = text.str.contains(w, regex=False).sum()
        print(f"  {w:20s} {n:8,d}  ({n / len(df):.2%})")

print("\nBad condition words:")
count(bad_words)
print("\nGood condition words:")
count(good_words)

# "unfall" also matches "unfallfrei" (= accident-free), so separate them
unfall = text.str.contains("unfall", regex=False)
unfallfrei = text.str.contains("unfallfrei", regex=False)
print("\n'unfall' but NOT 'unfallfrei':", (unfall & ~unfallfrei).sum())

any_bad = text.str.contains("|".join(map(re.escape, bad_words)))
any_good = text.str.contains("|".join(map(re.escape, good_words)))
print("\nRows with any bad word: ", any_bad.sum())
print("Rows with any good word:", any_good.sum())

print("\n5 examples with a bad word:")
for t in df.loc[any_bad, "offer_description"].head(5):
    print(" -", str(t)[:120])
