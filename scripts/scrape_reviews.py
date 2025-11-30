# scripts/scrape_reviews.py
from google_play_scraper import reviews, app
import pandas as pd
from tqdm import tqdm
from datetime import datetime
import json
import os

TARGET_APPS = {
    "CBE": "com.cbe.mobile",            # replace with the real package name
    "BOA": "com.abyssinia.bank",       # replace with the real package name
    "Dashen": "com.dashen.bank"        # replace with the real package name
}

OUT_DIR = "data/raw"
os.makedirs(OUT_DIR, exist_ok=True)

def fetch_for_app(package_name, bank_name, n=1000):
    all_reviews = []
    cursor = None
    count = 0
    while count < n:
        r, cursor = reviews(
            package_name,
            lang='en',
            country='us',  # or 'et' if supported, but 'us' often returns more english
            count=200,
            continuation_token=cursor
        )
        if not r:
            break
        for item in r:
            all_reviews.append({
                "review_id": item.get("reviewId"),
                "user_name": item.get("userName"),
                "score": item.get("score"),
                "thumbs_up_count": item.get("thumbsUpCount"),
                "review": item.get("content"),
                "at": item.get("at").isoformat() if item.get("at") else None,
                "reply": item.get("replyText"),
                "bank": bank_name,
                "source": "google_play"
            })
        count += len(r)
    return all_reviews

if __name__ == "__main__":
    for bank, pkg in TARGET_APPS.items():
        print("Fetching", bank, pkg)
        reviews_data = fetch_for_app(pkg, bank, n=1200)
        json_path = os.path.join(OUT_DIR, f"{bank}_raw.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(reviews_data, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(reviews_data)} reviews to {json_path}")
