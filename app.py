import streamlit as st
from datetime import datetime

from config import (
    INDEX_UNIVERSE,
    WINDOW_OPTIONS,
    DEFAULT_WINDOW,
    HISTORY_YEARS,
    RETURN_FREQUENCY,
    GITHUB_REPO,
)
from data.loader import get_price_data, get_returns
from analytics.cross_sectional import compute_xs_vol, compute_xs_vol_percentile
from analytics.correlation import compute_rolling_correlation, compute_avg_correlation_series
from viz.xs_vol_chart import xs_vol_chart
from viz.heatmap import heatmap
from viz.regime_overlay import regime_overlay

st.set_page_config(
    page_title="Global Equity Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("Global Equity Dashboard")
st.caption("Cross-sectional volatility & correlation across major global indices")

# --- Sidebar ---
with st.sidebar:
    st.header("Settings")

    window_label = st.selectbox(
        "Rolling Window",
        options=list(WINDOW_OPTIONS.keys()),
        index=list(WINDOW_OPTIONS.keys()).index("60D"),
    )
    window = WINDOW_OPTIONS[window_label]

    selected_indices = st.multiselect(
        "Index Universe",
        options=list(INDEX_UNIVERSE.keys()),
        default=list(INDEX_UNIVERSE.keys()),
    )

    if st.button("Refresh Data"):
        st.cache_data.clear()
        st.rerun()

    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# --- Validate selection ---
if len(selected_indices) < 2:
    st.warning("Please select at least 2 indices to compute correlations.")
    st.stop()

# --- Build filtered universe ---
filtered_universe = {k: INDEX_UNIVERSE[k] for k in selected_indices}

# --- Data pipeline ---
with st.spinner("Fetching price data..."):
    prices = get_price_data(
        tickers=filtered_universe,
        years=HISTORY_YEARS,
        frequency=RETURN_FREQUENCY,
    )

returns = get_returns(prices)

# --- Analytics ---
xs_vol = compute_xs_vol(returns)
xs_percentile = compute_xs_vol_percentile(xs_vol)
corr_matrix = compute_rolling_correlation(returns, window=window)
avg_corr = compute_avg_correlation_series(returns, window=window)

# --- Metrics bar ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Current XS Vol", f"{xs_vol.iloc[-1]:.4f}")
col2.metric("XS Vol Percentile", f"{xs_percentile:.1f}%")
col3.metric("Avg Pairwise Corr", f"{avg_corr.iloc[-1]:.2f}" if len(avg_corr) > 0 else "N/A")
col4.metric("Universe Size", f"{len(prices.columns)} indices")

# --- Charts ---
st.plotly_chart(xs_vol_chart(xs_vol, xs_percentile), use_container_width=True)
st.plotly_chart(heatmap(corr_matrix, window_label), use_container_width=True)
st.plotly_chart(regime_overlay(xs_vol, avg_corr), use_container_width=True)

# --- Footer ---
st.divider()
st.markdown(f"[GitHub Repository]({GITHUB_REPO})")
