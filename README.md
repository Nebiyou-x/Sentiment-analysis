
````markdown

## 1. Objectives for Task 1

**Business Objective**

Provide a clean, analysis-ready dataset of Google Play reviews for the three banks, so stakeholders (product, engineering, marketing) can understand:

- Overall satisfaction levels
- Key complaints and praise
- How app experience affects user retention

**Technical Objectives**

1. Scrape reviews from the Google Play Store for:
   - CBE mobile app
   - Bank of Abyssinia mobile app
   - Dashen Bank mobile app
2. Collect at least **400+ reviews per bank** (target ≈ 1,200+ total).
3. Preprocess the scraped data and export to a **clean CSV** with consistent schema.
4. Manage all code and changes via **Git** with a `task-1` branch and CI.



## 2. Repository Structure (Task 1)

> This will evolve as Task 2 is added, but for Task 1 the key directories are:

```text
.
├─ scripts/
│  ├─ scrape_reviews.py        # Scrapes Google Play reviews
│  └─ preprocess.py            # Cleans and normalizes raw review data
├─ data/
│  ├─ raw/                     # Raw JSON reviews from scraping
│  ├─ clean/                   # Cleaned CSV ready for analysis
│  └─ processed/               # (Used in Task 2 – sentiment/themes)
├─ sql/
│  └─ schema.sql               # Postgres schema (reviews + banks)
├─ tests/
│  └─ test_preprocess.py       # Example unit test for preprocessing
├─ .github/
│  └─ workflows/
│     └─ ci.yml                # GitHub Actions CI (lint + tests)
├─ requirements.txt
└─ README.md
````



## 3. Data Pipeline (Task 1)

### Step 1 – Scraping Google Play Reviews

**Script:** `scripts/scrape_reviews.py`
**Library:** [`google-play-scraper`](https://pypi.org/project/google-play-scraper/)

This script:

1. Defines a mapping of **bank name → Play Store package name**.
2. Uses `google_play_scraper.reviews()` to fetch multiple batches of reviews per app.
3. Saves raw reviews to JSON in `data/raw/`, one file per bank.

> **Important:** Make sure the package names for each app are correct in `TARGET_APPS`:
>
> ```python
> TARGET_APPS = {
>     "CBE": "com.cbe.mobile",        # Update to the actual package id
>     "BOA": "com.abyssinia.bank",    # Update to the actual package id
>     "Dashen": "com.dashen.bank"     # Update to the actual package id
> }
> ```

**Run:**

```bash
python scripts/scrape_reviews.py
```

Expected output:

* `data/raw/CBE_raw.json`
* `data/raw/BOA_raw.json`
* `data/raw/Dashen_raw.json`

Each JSON contains a list of objects with keys like:

* `review_id`
* `user_name`
* `score`
* `thumbs_up_count`
* `review` (text)
* `at` (timestamp)
* `bank`
* `source` (google_play)

The **KPI** for this step is:

* ≥ 400 reviews per bank
* ~1,200+ total reviews across all three banks



### Step 2 – Preprocessing & Cleaning

**Script:** `scripts/preprocess.py`
**Library:** `pandas`

This script:

1. Loads all `*_raw.json` files from `data/raw/`.
2. Drops rows with missing rating or review text.
3. Removes duplicate reviews:

   * First by `review_id` (if available)
   * Then by exact `review` text
4. Normalizes dates to `YYYY-MM-DD` format.
5. Renames/selects key columns and saves a clean CSV.

Final schema:

| Column      | Type   | Description                          |
| -- |  |  |
| review_id   | string | Unique review identifier (from Play) |
| bank        | string | Bank name (CBE, BOA, Dashen)         |
| review_text | string | User review content                  |
| rating      | int    | 1–5 star rating                      |
| date        | string | `YYYY-MM-DD` normalized date         |
| source      | string | `google_play`                        |

**Run:**

```bash
python scripts/preprocess.py
```

Expected output:

* `data/clean/reviews_clean.csv`

**KPIs for preprocessed data:**

* Total reviews: ≥ 1,200
* Missing data in key columns (`review_text`, `rating`, `date`) < 5%
* No obvious duplicates



## 4. Database Schema (Postgres) – Task 1

Even though Task 2 will use this more extensively, Task 1 already defines the base schema.

**File:** `sql/schema.sql`

```sql
CREATE TABLE banks (
  bank_id SERIAL PRIMARY KEY,
  bank_name TEXT NOT NULL UNIQUE
);

CREATE TABLE reviews (
  review_id TEXT PRIMARY KEY,
  bank_id INTEGER REFERENCES banks(bank_id),
  review_text TEXT,
  rating SMALLINT,
  review_date DATE,
  source TEXT
);
```

**Usage (example in psql):**

```sql
\i sql/schema.sql;

INSERT INTO banks (bank_name)
VALUES ('CBE'), ('BOA'), ('Dashen');
```

Then you can write a small Python script (Task 2 / later) to read `data/clean/reviews_clean.csv` and insert rows into `reviews`, mapping `bank` to `bank_id`.



## 5. How to Run Locally

### 5.1. Clone repo & create virtual environment

```bash
git clone <your-repo-url>.git
cd <repo-name>

python -m venv venv
source venv/bin/activate        
```

### 5.2. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5.3. Run scraping & preprocessing

```bash

python scripts/scrape_reviews.py


python scripts/preprocess.py
```

Clean data will be in:

```text
data/clean/reviews_clean.csv
```




