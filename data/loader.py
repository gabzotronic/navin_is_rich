import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf
from datetime import datetime, timedelta

from config import CACHE_TTL


@st.cache_data(ttl=CACHE_TTL)
def get_price_data(
    tickers: dict,
    years: int = 5,
    frequency: str = "weekly",
) -> pd.DataFrame:
    """
    Returns a DataFrame of adjusted closing prices.
    Index: DatetimeIndex
    Columns: display names from tickers dict
    """
    end = datetime.today()
    start = end - timedelta(days=years * 365)

    ticker_list = list(tickers.values())
    raw = yf.download(
        ticker_list,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        auto_adjust=True,
        progress=False,
    )

    # yfinance returns MultiIndex columns (Price, Ticker) for multiple tickers
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]]
        prices.columns = ticker_list

    # Rename columns from yfinance tickers to display names
    reverse_map = {v: k for k, v in tickers.items()}
    prices = prices.rename(columns=reverse_map)

    # Resample to weekly (Friday close) if requested
    if frequency == "weekly":
        prices = prices.resample("W-FRI").last()

    # Drop columns with more than 20% NaN
    threshold = 0.20
    nan_ratio = prices.isna().mean()
    prices = prices.loc[:, nan_ratio <= threshold]

    # Forward fill then back fill remaining NaN
    prices = prices.ffill().bfill()

    return prices


def get_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a DataFrame of log returns computed from prices.
    """
    returns = np.log(prices / prices.shift(1))
    returns = returns.iloc[1:]  # drop first row (NaN)
    return returns
