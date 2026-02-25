# Global Equity Dashboard — Technical Specification

**Project:** navin_is_rich  
**Repository:** https://github.com/gabzotronic/navin_is_rich  
**Version:** 0.1.0 (Prototype)  
**Stack:** Python · yfinance · Pandas · Plotly · Streamlit  
**Hosting:** Streamlit Community Cloud (linked to GitHub repo)  
**Last Updated:** 2026-02-25  

---

## 1. Purpose

A portfolio monitoring dashboard for a hedge fund investor that computes and displays:

1. **Cross-Sectional Volatility (XS Vol)** — the dispersion of returns across a universe of major global equity indices at a point in time, tracked historically.
2. **Pairwise Correlation Matrix** — a heatmap showing rolling bilateral correlations between all indices in the universe.
3. **Regime Overlay** — XS Vol and average pairwise correlation plotted on the same time axis to identify market regimes.

---

## 2. Repository Structure

```
navin_is_rich/
├── app.py                        # Streamlit entry point
├── config.py                     # Global configuration (universe, windows, etc.)
├── data/
│   ├── __init__.py
│   └── loader.py                 # yfinance abstraction layer
├── analytics/
│   ├── __init__.py
│   ├── cross_sectional.py        # XS vol computation
│   └── correlation.py            # Pairwise correlation matrix
├── viz/
│   ├── __init__.py
│   ├── xs_vol_chart.py           # Time series chart for XS vol
│   ├── heatmap.py                # Correlation heatmap
│   └── regime_overlay.py         # Dual-axis regime chart
├── tests/
│   ├── test_loader.py
│   ├── test_cross_sectional.py
│   └── test_correlation.py
├── requirements.txt
├── .streamlit/
│   └── config.toml               # Streamlit theme config
└── README.md
```

---

## 3. Global Configuration (`config.py`)

All tuneable parameters live here. No hardcoded values elsewhere in the codebase.

```python
# config.py

# GitHub repo (for reference / README links)
GITHUB_REPO = "https://github.com/gabzotronic/navin_is_rich"

# Index universe: display name -> yfinance ticker
INDEX_UNIVERSE = {
    "S&P 500":       "^GSPC",
    "Nasdaq 100":    "^NDX",
    "Euro Stoxx 50": "^STOXX50E",
    "FTSE 100":      "^FTSE",
    "DAX":           "^GDAXI",
    "CAC 40":        "^FCHI",
    "Nikkei 225":    "^N225",
    "Hang Seng":     "^HSI",
    "CSI 300":       "000300.SS",
    "Nifty 50":      "^NSEI",
    "ASX 200":       "^AXJO",
    "KOSPI":         "^KS11",
    "TWSE":          "^TWII",
    "Bovespa":       "^BVSP",
    "JSE Top 40":    "^JN0U.JO",
    "SMI":           "^SSMI",
    "MSCI World":    "URTH",       # ETF proxy
    "MSCI EM":       "EEM",        # ETF proxy
}

# Default rolling window for correlation (trading days)
DEFAULT_WINDOW = 60

# Available window options for UI toggle
WINDOW_OPTIONS = {
    "30D":  30,
    "60D":  60,
    "90D":  90,
    "1Y":   252,
}

# History to fetch (years)
HISTORY_YEARS = 5

# Cache TTL in seconds (1 hour — refreshes once per hour max)
CACHE_TTL = 3600

# Return frequency: 'daily' or 'weekly'
# Weekly recommended to mitigate timezone/close-time mismatch across markets
RETURN_FREQUENCY = "weekly"

# Currency: 'local' (no FX adjustment) or 'usd' (convert via FX rates)
# Prototype uses local currency for simplicity
CURRENCY_MODE = "local"
```

---

## 4. Data Layer (`data/loader.py`)

Responsible for fetching and caching price data. All other modules consume from this layer only — never call yfinance directly outside of `loader.py`.

### 4.1 Interface

```python
def get_price_data(
    tickers: dict[str, str],      # {display_name: yfinance_ticker}
    years: int = 5,
    frequency: str = "weekly"     # "daily" or "weekly"
) -> pd.DataFrame:
    """
    Returns a DataFrame of adjusted closing prices.
    Index: DatetimeIndex
    Columns: display names from tickers dict
    """
```

### 4.2 Behaviour

- Uses `yfinance.download()` with `auto_adjust=True`
- Resamples to weekly frequency using Friday closes if `frequency == "weekly"`
- Drops any column where more than 20% of values are NaN (handles illiquid or delisted indices gracefully)
- Fills remaining NaN with forward fill, then back fill
- Decorated with `@st.cache_data(ttl=CACHE_TTL)` to prevent redundant API calls

### 4.3 Returns Computation

```python
def get_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a DataFrame of log returns computed from prices.
    """
```

Uses log returns (`np.log(p / p.shift(1))`). Drops first row (NaN).

---

## 5. Analytics Layer

### 5.1 Cross-Sectional Volatility (`analytics/cross_sectional.py`)

**Definition:** At each time step `t`, XS Vol is the standard deviation of returns across all indices in the universe at that date.

```python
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
```

### 5.2 Pairwise Correlation (`analytics/correlation.py`)

```python
def compute_rolling_correlation(
    returns: pd.DataFrame,
    window: int = 60
) -> pd.DataFrame:
    """
    Computes the pairwise correlation matrix using a rolling window.
    Returns the most recent correlation matrix as a square DataFrame.
    Rows and columns are index display names.
    """


def compute_avg_correlation_series(
    returns: pd.DataFrame,
    window: int = 60
) -> pd.Series:
    """
    At each time step, computes the mean of all off-diagonal pairwise
    correlations. Returns a pd.Series indexed by date.
    Used for the regime overlay chart.
    """
```

Implementation note: use `returns.rolling(window).corr()` which returns a MultiIndex DataFrame. Extract the most recent date slice for the heatmap.

---

## 6. Visualisation Layer (`viz/`)

All charts return `plotly.graph_objects.Figure` objects. Streamlit renders them via `st.plotly_chart(fig, use_container_width=True)`.

### 6.1 XS Vol Time Series (`viz/xs_vol_chart.py`)

- Line chart of `xs_vol` series over full history
- Horizontal dashed line at current value
- Shaded band showing 25th–75th percentile range
- Annotation showing current value and percentile rank
- Color: single line in deep blue, shading in light blue

### 6.2 Correlation Heatmap (`viz/heatmap.py`)

- `plotly.graph_objects.Heatmap`
- Color scale: RdBu_r (red = high positive correlation, blue = low/negative)
- Values annotated inside each cell, rounded to 2dp
- Diagonal forced to 1.0
- Symmetric matrix — upper and lower triangle both shown
- Hover tooltip shows: Index A, Index B, correlation value, time window

### 6.3 Regime Overlay (`viz/regime_overlay.py`)

- Dual y-axis line chart
- Left axis: XS Vol (blue line)
- Right axis: Average pairwise correlation (red dashed line)
- Both plotted over same date range
- Legend clearly labelled

---

## 7. Streamlit App (`app.py`)

### 7.1 Layout

```
Page title + subtitle
─────────────────────────────────────────────
Sidebar:
  - Window selector (30D / 60D / 90D / 1Y)
  - Index universe multi-select (all selected by default)
  - Refresh button (clears cache and reruns)
  - Last updated timestamp
─────────────────────────────────────────────
Main panel:

[Row 1 — Metrics bar]
  Col1: Current XS Vol value
  Col2: XS Vol Percentile (vs 5Y history)
  Col3: Average Pairwise Correlation
  Col4: Universe size (N indices)

[Row 2 — XS Vol chart]
  Full width time series

[Row 3 — Heatmap]
  Full width correlation heatmap

[Row 4 — Regime Overlay]
  Full width dual-axis chart
─────────────────────────────────────────────
Footer: link to GitHub repo
```

### 7.2 Streamlit Theme (`.streamlit/config.toml`)

```toml
[theme]
primaryColor = "#1f3a5f"
backgroundColor = "#0e1117"
secondaryBackgroundColor = "#1a1f2e"
textColor = "#e0e0e0"
font = "sans serif"
```

Dark theme appropriate for a trading environment.

### 7.3 App Flow

```
1. Load config
2. Sidebar renders (user selects window + universe)
3. get_price_data() called (cached — instant if within TTL)
4. get_returns() computed
5. compute_xs_vol() → metrics bar + XS vol chart
6. compute_rolling_correlation() → heatmap
7. compute_avg_correlation_series() → regime overlay
8. All four viz components rendered
```

---

## 8. Requirements (`requirements.txt`)

```
streamlit>=1.32.0
yfinance>=0.2.40
pandas>=2.0.0
numpy>=1.26.0
plotly>=5.20.0
scipy>=1.12.0
```

---

## 9. GitHub Deployment

### 9.1 Repository Setup

```bash
git init
git remote add origin https://github.com/gabzotronic/navin_is_rich.git
git branch -M main
git push -u origin main
```

### 9.2 Streamlit Community Cloud

1. Go to share.streamlit.io
2. Connect GitHub account (`gabzotronic`)
3. Select repo: `navin_is_rich`
4. Main file path: `app.py`
5. Deploy — Streamlit installs from `requirements.txt` automatically
6. App is live at a public Streamlit URL (auto-generated on first deploy)

### 9.3 Branch Strategy (Prototype Phase)

```
main          — stable, always deployable, what Streamlit Cloud serves
dev           — active development
feature/*     — individual features, PR into dev, merge dev into main on milestone
```

---

## 10. Testing Checkpoints

### Checkpoint 1 — Data Layer

**File:** `tests/test_loader.py`  
**Pass criteria:**

- `get_price_data()` returns a DataFrame with correct column names matching `INDEX_UNIVERSE` display names
- No more than 5% NaN values in any column after cleaning
- DataFrame has at least 200 rows (validates history depth)
- Weekly resampling produces Friday-dated index
- Function completes in under 30 seconds for full universe

```python
def test_price_data_shape():
    prices = get_price_data(INDEX_UNIVERSE, years=5, frequency="weekly")
    assert prices.shape[1] == len(INDEX_UNIVERSE)
    assert prices.shape[0] >= 200

def test_no_excessive_nans():
    prices = get_price_data(INDEX_UNIVERSE, years=5, frequency="weekly")
    assert prices.isna().mean().max() < 0.05
```

---

### Checkpoint 2 — Analytics Layer

**File:** `tests/test_cross_sectional.py`, `tests/test_correlation.py`  
**Pass criteria:**

- `compute_xs_vol()` returns a Series with same index as returns DataFrame
- XS Vol values are non-negative at all time steps
- XS Vol percentile is a float between 0 and 100
- `compute_rolling_correlation()` returns a square DataFrame of shape (N, N)
- Diagonal of correlation matrix is 1.0 everywhere
- All off-diagonal values are in range [-1, 1]
- `compute_avg_correlation_series()` returns a Series with no NaN after the warmup window

```python
def test_xs_vol_non_negative():
    xs_vol = compute_xs_vol(returns)
    assert (xs_vol >= 0).all()

def test_correlation_matrix_diagonal():
    corr = compute_rolling_correlation(returns, window=60)
    assert np.allclose(np.diag(corr.values), 1.0)

def test_correlation_bounds():
    corr = compute_rolling_correlation(returns, window=60)
    assert corr.values.min() >= -1.0
    assert corr.values.max() <= 1.0
```

---

### Checkpoint 3 — Visualisation Layer

Manual + automated checks:

- `xs_vol_chart()` returns a `plotly.graph_objects.Figure` (not None)
- `heatmap()` returns a Figure with correct number of x/y axis labels matching universe size
- `regime_overlay()` returns a Figure with two y-axes
- All three charts render without error when passed edge case inputs (single-row DataFrame, two-index universe)

---

### Checkpoint 4 — Streamlit Integration

Run locally with:

```bash
streamlit run app.py
```

Manual checklist:
- [ ] App loads without error on first run
- [ ] Sidebar window toggle (30D/60D/90D/1Y) updates all three charts simultaneously
- [ ] Removing an index from the multi-select re-renders heatmap with correct dimensions
- [ ] Metrics bar values match expected values cross-checked against manual calculation
- [ ] Refresh button clears cache and re-fetches data
- [ ] Last updated timestamp reflects actual fetch time
- [ ] App renders correctly on both 1080p and 1440p displays
- [ ] Dark theme applied correctly with no white flash on load

---

### Checkpoint 5 — Deployment

- [ ] App deploys successfully on Streamlit Community Cloud from `main` branch of `gabzotronic/navin_is_rich`
- [ ] Public URL is accessible without login
- [ ] App loads in under 15 seconds on first visit (cold start)
- [ ] App loads in under 3 seconds on repeat visit (cached data)
- [ ] `requirements.txt` installs without dependency conflicts in cloud environment
- [ ] No API keys or secrets are hardcoded in any file (yfinance requires none)

---

## 11. Known Limitations (Prototype Scope)

- **Timezone / close-time mismatch** is mitigated by using weekly returns but not fully resolved. Production version should implement an explicit synchronisation methodology.
- **yfinance reliability** — unofficial API, no SLA. Data should be validated on each fetch against a secondary source before production use.
- **Local currency only** — no FX adjustment. All correlations are in local currency terms, which blends FX moves into the equity signal for non-USD indices.
- **No authentication** — the Streamlit Cloud deployment is public. Acceptable for prototype; must be addressed before any confidential data is introduced.
- **Static universe** — index universe is defined in `config.py` and requires a code change to modify. A production version would allow dynamic universe management via UI or database.

---

## 12. Next Steps (Post-Prototype)

1. Migrate data source from yfinance to Bloomberg BLPAPI or Polygon.io
2. Add FX adjustment layer for USD-normalised correlations
3. Add authentication (Streamlit supports `st.secrets` and can integrate with OAuth)
4. Rebuild frontend in React + FastAPI if tool is productionised for daily use
5. Add export functionality (PDF snapshot of dashboard, CSV of correlation matrix)
6. Add alerting — email or Slack notification when XS Vol crosses a percentile threshold

---

*Spec authored for prototype validation. All decisions optimised for speed of build and ease of iteration over production robustness.*
