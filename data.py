"""Market data layer (Yahoo Finance via yfinance) + demo data generator."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from config import INTERVAL_MINUTES, MIN_CANDLES

try:
    import yfinance as yf
except Exception:  # pragma: no cover
    yf = None

REQUIRED = ["Open", "High", "Low", "Close"]


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if not all(c in df.columns for c in REQUIRED):
        return pd.DataFrame()
    df = df[REQUIRED + (["Volume"] if "Volume" in df.columns else [])].copy()
    df = df.dropna(subset=REQUIRED)
    idx = pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    df.index = idx
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df


def demo_candles(interval: str, n: int = 300) -> pd.DataFrame:
    """Random-walk candles. FOR TESTING ONLY - not real market data."""
    step = INTERVAL_MINUTES.get(interval, 1)
    end = pd.Timestamp.now(tz="UTC").floor(f"{step}min")
    idx = pd.date_range(end=end, periods=n, freq=f"{step}min")
    rng = np.random.default_rng()
    rets = rng.normal(0, 0.0004, n)
    close = 1.1000 * np.exp(np.cumsum(rets))
    open_ = np.concatenate([[close[0]], close[:-1]])
    spread = np.abs(rng.normal(0, 0.0002, n))
    high = np.maximum(open_, close) + spread
    low = np.minimum(open_, close) - spread
    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close,
         "Volume": rng.integers(100, 1000, n)},
        index=idx,
    )


@st.cache_data(ttl=15, show_spinner=False)
def _download(symbol: str, interval: str) -> pd.DataFrame:
    if yf is None:
        return pd.DataFrame()
    try:
        raw = yf.Ticker(symbol).history(
            period="5d", interval=interval, auto_adjust=True
        )
        return _clean(raw)
    except Exception:
        return pd.DataFrame()


def clear_cache() -> None:
    _download.clear()


def get_candles(symbol: str, interval: str, demo: bool = False):
    """Returns (DataFrame, error_message_or_None)."""
    if demo:
        return demo_candles(interval), None
    df = _download(symbol, interval)
    if df.empty:
        return pd.DataFrame(), (
            "Live data nahi mila. Market band ho sakta hai (weekend) ya "
            "internet/Yahoo issue hai. Crypto pair (BTC/ETH) 24/7 chalta hai - "
            "wo try karein."
        )
    if len(df) < MIN_CANDLES:
        return pd.DataFrame(), (
            f"Sirf {len(df)} candles mili, kam az kam {MIN_CANDLES} chahiye. "
            "Thori der baad dobara try karein."
        )
    return df, None
