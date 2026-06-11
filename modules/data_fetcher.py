import os
import pandas as pd
import yfinance as yf
from config import TICKER, HISTORICAL_PERIOD, HISTORICAL_CSV


def fetch_fresh_data() -> pd.DataFrame:
    ticker = yf.Ticker(TICKER)
    df = ticker.history(period=HISTORICAL_PERIOD)
    df = df[["Close"]].rename(columns={"Close": "rate"})
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.index.name = "date"
    return df


def load_cached_data():
    if not os.path.exists(HISTORICAL_CSV):
        return None
    df = pd.read_csv(HISTORICAL_CSV, index_col="date", parse_dates=True)
    return df


def save_data(df: pd.DataFrame) -> None:
    os.makedirs(os.path.dirname(HISTORICAL_CSV), exist_ok=True)
    df.to_csv(HISTORICAL_CSV)


def get_data(force_refresh: bool = False) -> pd.DataFrame:
    if not force_refresh:
        cached = load_cached_data()
        if cached is not None:
            return cached
    df = fetch_fresh_data()
    save_data(df)
    return df
