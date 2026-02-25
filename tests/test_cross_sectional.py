import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import INDEX_UNIVERSE
from data.loader import get_price_data, get_returns
from analytics.cross_sectional import compute_xs_vol, compute_xs_vol_percentile


@pytest.fixture(scope="module")
def returns():
    subset = {k: INDEX_UNIVERSE[k] for k in list(INDEX_UNIVERSE.keys())[:5]}
    prices = get_price_data(subset, years=5, frequency="weekly")
    return get_returns(prices)


@pytest.fixture(scope="module")
def xs_vol(returns):
    return compute_xs_vol(returns)


def test_xs_vol_index(returns, xs_vol):
    assert xs_vol.index.equals(returns.index)


def test_xs_vol_non_negative(xs_vol):
    assert (xs_vol >= 0).all()


def test_xs_vol_percentile_bounds(xs_vol):
    pct = compute_xs_vol_percentile(xs_vol)
    assert 0 <= pct <= 100
