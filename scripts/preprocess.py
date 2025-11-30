# scripts/preprocess.py
import pandas as pd
import glob
from datetime import datetime
import os
import json

RAW_DIR = "data/raw"
CLEAN_CSV = "data/clean/reviews_clean.csv"
os.makedirs(os.path.dirname(CLEAN_CSV), exist_ok=True)

def load_all():
    rows = []
    for path in glob.glob(f"{RAW_DIR}/*_raw.json"):
        with open(path, 'r', encoding='utf-8') as f:
            rows += json.load(f)
    return pd.DataFrame(rows)

def normalize(df):
    # Remove rows without text or score
    df = df.dropna(subset=["review", "score"])
    # Deduplicate by review_id or text
    if "review_id" in df.columns:
        df = df.drop_duplicates(subset=["review_id"])
    df = df.drop_duplicates(subset=["review"])
    # Normalize date to YYYY-MM-DD
    def to_date(s):
        try:
            return pd.to_datetime(s).strftime("%Y-%m-%d")
        except:
            return None
    df["date"] = df["at"].apply(to_date)
    # keep relevant columns
    df = df[["review_id", "bank", "review", "score", "date", "source"]]
    df = df.rename(columns={"score": "rating", "review": "review_text"})
    df = df.reset_index(drop=True)
    return df

if __name__ == "__main__":
    df = load_all()
    print("Raw count:", len(df))
    df_clean = normalize(df)
    print("Clean count:", len(df_clean))
    df_clean.to_csv(CLEAN_CSV, index=False)
    print("Saved clean CSV to", CLEAN_CSV)
