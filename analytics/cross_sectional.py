import pandas as pd
from scipy import stats


def compute_xs_vol(returns: pd.DataFrame) -> pd.Series:
    """
    For each row (time step), compute std dev across all columns (indices).
    Returns a pd.Series indexed by date.
    """
    return returns.std(axis=1)


def compute_xs_vol_percentile(xs_vol: pd.Series) -> float:
    """
    Returns current reading as a percentile vs full history (0-100).
    """
    current = xs_vol.iloc[-1]
    return float(stats.percentileofscore(xs_vol.dropna(), current))
