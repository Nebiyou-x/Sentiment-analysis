
import pandas as pd
from collections import Counter
import re

STOPWORDS = set("""
a an the and or but so if on in at by of to for from it is was were be been being with as this that
""".split())

PUNCT_RE = re.compile(r"[^\w\s]")

def clean_tokens(text):
    text = text.lower()
    text = PUNCT_RE.sub(" ", text)
    return [w for w in text.split() if w not in STOPWORDS and len(w) > 2]

def top_keywords(texts):
    c = Counter()
    for t in texts:
        c.update(clean_tokens(str(t)))
    return c.most_common(20)

def generate_recs(drivers, painpoints):
    recs = []

    for w, _ in painpoints[:5]:
        if "crash" in w: recs.append("Fix crash-related stability issues.")
        if "slow" in w or "load" in w: recs.append("Improve loading speed and optimize backend.")
        if "login" in w: recs.append("Enhance login reliability and fix authentication errors.")
        if "error" in w: recs.append("Improve error-handling and user feedback.")
        if "transfer" in w: recs.append("Optimize money transfer performance.")

    for w, _ in drivers[:5]:
        if "easy" in w: recs.append("Retain simple user interface and flows.")
        if "fast" in w: recs.append("Keep UI lightweight to maintain fast navigation.")

    return list(dict.fromkeys(recs))

def run_recommendations(df):
    for bank in df["bank"].unique():
        print(f"\n========== {bank} ==========")

        sub = df[df["bank"] == bank]

        drivers = top_keywords(sub[sub["rating"] >= 4]["review_text"])
        painpoints = top_keywords(sub[sub["rating"] <= 2]["review_text"])

        recs = generate_recs(drivers, painpoints)

        print("\nRECOMMENDATIONS:")
        for r in recs[:5]:
            print(f" - {r}")

if __name__ == "__main__":
    df = pd.read_csv("/content/sample_data/reviews_clean.csv")
    df.rename(columns={"review": "review_text"}, inplace=True)
    run_recommendations(df)
