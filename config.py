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
