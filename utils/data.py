import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# data.gov.sg dataset: "Resale flat prices based on registration date from Jan-2017 onwards".
RESOURCE_ID = "d_8b84c4ee58e3cfc0ece0d773c8ca6abc"
API = "https://data.gov.sg/api/action/datastore_search"

# Raw download is saved here, so restarts (and deployment) don't re-download everything.
CACHE_FILE = Path(__file__).resolve().parent.parent / "data" / "resale_cache.csv.gz"
MAX_AGE_DAYS = 365


def _fetch(limit: int) -> pd.DataFrame:
    rows, offset, page = [], 0, 10000
    while offset < limit:
        resp = requests.get(API, params={"resource_id": RESOURCE_ID, "limit": page, "offset": offset}, timeout=30)
        resp.raise_for_status()
        recs = resp.json()["result"]["records"]
        if not recs:
            break
        rows += recs
        offset += page
    return pd.DataFrame(rows)


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["resale_price"] = pd.to_numeric(df["resale_price"])
    df["floor_area_sqm"] = pd.to_numeric(df["floor_area_sqm"])
    df["month"] = pd.to_datetime(df["month"])
    df["price_psm"] = df["resale_price"] / df["floor_area_sqm"]
    return df


@st.cache_data(ttl=60 * 60 * 24, show_spinner="Loading resale transactions...")
def load_resale(limit: int = 1000000) -> pd.DataFrame:
    fresh = CACHE_FILE.exists() and (time.time() - CACHE_FILE.stat().st_mtime) < MAX_AGE_DAYS * 86400
    if fresh:
        return _clean(pd.read_csv(CACHE_FILE))
    try:
        raw = _fetch(limit)
        raw.to_csv(CACHE_FILE, index=False)
        return _clean(raw)
    except Exception:
        # Offline or API problem: fall back to an older saved copy if we have one.
        if CACHE_FILE.exists():
            return _clean(pd.read_csv(CACHE_FILE))
        raise
