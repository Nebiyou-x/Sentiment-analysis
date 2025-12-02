
-- Banks table
CREATE TABLE IF NOT EXISTS banks (
  bank_id SERIAL PRIMARY KEY,
  bank_name TEXT NOT NULL UNIQUE,
  app_name TEXT
);

-- Reviews table
CREATE TABLE IF NOT EXISTS reviews (
  review_id TEXT PRIMARY KEY,
  bank_id INTEGER NOT NULL REFERENCES banks(bank_id) ON DELETE CASCADE,
  review_text TEXT,
  rating SMALLINT,
  review_date DATE,
  sentiment_label TEXT,
  sentiment_score REAL,
  source TEXT,
  created_at TIMESTAMP DEFAULT now()
);

-- Indexes for queries
CREATE INDEX IF NOT EXISTS idx_reviews_bank_id ON reviews(bank_id);
CREATE INDEX IF NOT EXISTS idx_reviews_date ON reviews(review_date);
CREATE INDEX IF NOT EXISTS idx_reviews_rating ON reviews(rating);
