from scripts.preprocess import normalize
import pandas as pd

def test_normalize_dedup():
    df = pd.DataFrame([
        {"review_id": "r1", "review": "ok", "score": 5, "bank": "CBE", "at": "2025-01-01T12:00:00"},
        {"review_id": "r1", "review": "ok", "score": 5, "bank": "CBE", "at": "2025-01-01T12:00:00"},
    ])
    out = normalize(df)
    assert len(out) == 1
