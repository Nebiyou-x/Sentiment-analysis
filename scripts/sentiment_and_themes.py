# scripts/sentiment_and_themes.py
import pandas as pd
from transformers import pipeline
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import json
import os

DATA_CSV = "data/clean/reviews_clean.csv"
OUT_CSV = "data/processed/reviews_processed.csv"
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)

print("Loading data...")
df = pd.read_csv(DATA_CSV)

# Sentiment using transformers pipeline - batch for performance
sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english", device=-1)  # device=0 for GPU

def batch_predict(texts, batch=32):
    out = []
    for i in range(0, len(texts), batch):
        batch_texts = texts[i:i+batch].tolist()
        res = sentiment(batch_texts)
        out += res
    return out

print("Computing sentiment (this may take a while)...")
preds = batch_predict(df["review_text"].fillna("").astype(str), batch=32)
df["sentiment_label"] = [p["label"] for p in preds]
df["sentiment_score"] = [p.get("score", None) for p in preds]

# Theme extraction: TF-IDF to get top n-grams per bank then manual grouping
nlp = spacy.load("en_core_web_sm", disable=["parser", "ner"])
def simple_tokenize(text):
    doc = nlp(text.lower())
    tokens = [t.lemma_ for t in doc if t.is_alpha and not t.is_stop and len(t) > 2]
    return " ".join(tokens)

df["tokens"] = df["review_text"].fillna("").astype(str).apply(simple_tokenize)

themes = {}
for bank in df["bank"].unique():
    sub = df[df["bank"]==bank]
    vect = TfidfVectorizer(ngram_range=(1,3), max_features=200)
    X = vect.fit_transform(sub["tokens"])
    scores = np.asarray(X.sum(axis=0)).ravel()
    feats = np.array(vect.get_feature_names_out())
    top_idx = np.argsort(scores)[-40:][::-1]
    top_terms = feats[top_idx].tolist()
    themes[bank] = top_terms

# Save themes file for manual grouping
with open("data/processed/themes_candidates.json", "w", encoding="utf-8") as f:
    json.dump(themes, f, ensure_ascii=False, indent=2)

# For automated theme assignment, simple keyword mapping (starter)
theme_map = {
    "Account Access Issues": ["login", "pin", "fingerprint", "access", "otp", "password"],
    "Transaction Performance": ["slow", "transfer", "processing", "timeout", "lag"],
    "Stability & Bugs": ["crash", "crashes", "error", "bug", "freeze"],
    "User Interface & UX": ["ui", "design", "navigation", "layout", "menu"],
    "Customer Support": ["support", "help", "service", "call", "response"]
}

def assign_themes(text):
    found = []
    t = text.lower()
    for theme, keywords in theme_map.items():
        for k in keywords:
            if k in t:
                found.append(theme)
                break
    if not found:
        found = ["Other"]
    return found

df["themes"] = df["review_text"].astype(str).apply(assign_themes)

df.to_csv(OUT_CSV, index=False)
print("Saved processed data to", OUT_CSV)
