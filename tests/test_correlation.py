import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import INDEX_UNIVERSE
from data.loader import get_price_data, get_returns
from analytics.correlation import compute_rolling_correlation, compute_avg_correlation_series


@pytest.fixture(scope="module")
def returns():
    subset = {k: INDEX_UNIVERSE[k] for k in list(INDEX_UNIVERSE.keys())[:5]}
    prices = get_price_data(subset, years=5, frequency="weekly")
    return get_returns(prices)


def test_correlation_matrix_shape(returns):
    corr = compute_rolling_correlation(returns, window=60)
    n = len(returns.columns)
    assert corr.shape == (n, n)


def test_correlation_matrix_diagonal(returns):
    corr = compute_rolling_correlation(returns, window=60)
    assert np.allclose(np.diag(corr.values), 1.0)


def test_correlation_bounds(returns):
    corr = compute_rolling_correlation(returns, window=60)
    assert corr.values.min() >= -1.0 - 1e-9
    assert corr.values.max() <= 1.0 + 1e-9


def test_avg_correlation_series(returns):
    avg = compute_avg_correlation_series(returns, window=60)
    assert isinstance(avg, pd.Series)
    # After warmup, should have no NaN
    assert not avg.iloc[60:].isna().any()
