import pytest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import INDEX_UNIVERSE
from data.loader import get_price_data, get_returns


@pytest.fixture(scope="module")
def prices():
    # Use a small subset for faster tests
    subset = {k: INDEX_UNIVERSE[k] for k in list(INDEX_UNIVERSE.keys())[:5]}
    return get_price_data(subset, years=5, frequency="weekly")


@pytest.fixture(scope="module")
def returns(prices):
    return get_returns(prices)


def test_price_data_shape(prices):
    assert prices.shape[1] >= 3
    assert prices.shape[0] >= 200


def test_no_excessive_nans(prices):
    assert prices.isna().mean().max() < 0.05


def test_weekly_frequency(prices):
    # Check that dates are Fridays (day_of_week == 4)
    friday_ratio = (prices.index.dayofweek == 4).mean()
    assert friday_ratio > 0.9


def test_returns_shape(prices, returns):
    assert returns.shape[0] == prices.shape[0] - 1
    assert returns.shape[1] == prices.shape[1]
