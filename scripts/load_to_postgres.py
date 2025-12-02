import os
import csv
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime

CSV_PATH = "data/clean/reviews_clean.csv"

def get_conn():
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5433"),
        dbname=os.getenv("PGDATABASE", "Bankrev"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", "2261")
    )

def ensure_banks(conn, bank_names):
    with conn.cursor() as cur:
        for name in bank_names:
            cur.execute("INSERT INTO banks (bank_name) VALUES (%s) ON CONFLICT (bank_name) DO NOTHING;", (name,))
    conn.commit()

def load_reviews(conn, csv_path):
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = []
        bank_set = set()
        for r in reader:
            review_id = r.get("review_id") or None
            bank = r.get("bank") or r.get("bank_name") or None
            if not review_id or not bank:
                continue
            bank_set.add(bank)
            review_text = r.get("review_text") or r.get("review") or ""
            rating = r.get("rating") or r.get("score") or None
            date = r.get("date") or r.get("review_date") or None
            try:
                review_date = datetime.strptime(date[:10], "%Y-%m-%d").date() if date else None
            except:
                review_date = None
            sentiment_label = r.get("sentiment_label") or None
            sentiment_score = r.get("sentiment_score") or None
            source = r.get("source") or "google_play"
            rows.append((review_id, bank, review_text, rating, review_date, sentiment_label, sentiment_score, source))
    # Insert banks
    ensure_banks(conn, list(bank_set))
    # Map bank_name -> bank_id
    with conn.cursor() as cur:
        cur.execute("SELECT bank_id, bank_name FROM banks;")
        mapping = {row[1]: row[0] for row in cur.fetchall()}
    # Prepare values for bulk upsert
    values = []
    for (review_id, bank, review_text, rating, review_date, sentiment_label, sentiment_score, source) in rows:
        bank_id = mapping.get(bank)
        if bank_id is None:
            continue
        values.append((review_id, bank_id, review_text, rating, review_date, sentiment_label, sentiment_score, source))
    if not values:
        print("No rows to insert.")
        return
    insert_sql = """
    INSERT INTO reviews (review_id, bank_id, review_text, rating, review_date, sentiment_label, sentiment_score, source)
    VALUES %s
    ON CONFLICT (review_id) DO UPDATE
      SET review_text = EXCLUDED.review_text,
          rating = EXCLUDED.rating,
          review_date = EXCLUDED.review_date,
          sentiment_label = COALESCE(EXCLUDED.sentiment_label, reviews.sentiment_label),
          sentiment_score = COALESCE(EXCLUDED.sentiment_score, reviews.sentiment_score),
          source = EXCLUDED.source;
    """
    with conn.cursor() as cur:
        execute_values(cur, insert_sql, values, template=None, page_size=1000)
    conn.commit()
    print(f"Inserted/updated {len(values)} reviews.")

if __name__ == "__main__":
    conn = get_conn()
    try:
        load_reviews(conn, CSV_PATH)
    finally:
        conn.close()
