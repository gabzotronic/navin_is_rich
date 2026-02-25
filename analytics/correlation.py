import numpy as np
import pandas as pd


def compute_rolling_correlation(
    returns: pd.DataFrame,
    window: int = 60,
) -> pd.DataFrame:
    """
    Computes the pairwise correlation matrix using a rolling window.
    Returns the most recent correlation matrix as a square DataFrame.
    """
    rolling_corr = returns.rolling(window).corr()

    # Get the last valid date in the MultiIndex
    last_date = rolling_corr.index.get_level_values(0)[-1]
    corr_matrix = rolling_corr.loc[last_date]

    # Force diagonal to exactly 1.0
    np.fill_diagonal(corr_matrix.values, 1.0)

    return corr_matrix


def compute_avg_correlation_series(
    returns: pd.DataFrame,
    window: int = 60,
) -> pd.Series:
    """
    At each time step, computes the mean of all off-diagonal pairwise
    correlations. Returns a pd.Series indexed by date.
    """
    rolling_corr = returns.rolling(window).corr()
    n = len(returns.columns)

    dates = rolling_corr.index.get_level_values(0).unique()
    avg_corrs = {}

    for date in dates:
        try:
            matrix = rolling_corr.loc[date].values
            # Extract off-diagonal elements
            mask = ~np.eye(n, dtype=bool)
            off_diag = matrix[mask]
            if not np.isnan(off_diag).all():
                avg_corrs[date] = np.nanmean(off_diag)
        except (KeyError, ValueError):
            continue

    series = pd.Series(avg_corrs)
    series.index = pd.DatetimeIndex(series.index)
    return series
