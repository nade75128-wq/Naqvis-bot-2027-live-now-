"""Central settings for AURUM Signal Desk."""

APP_NAME = "AURUM Signal Desk"
APP_TAGLINE = "Indicator-based market analysis for Quotex & Pocket Option"

PLATFORMS = ["Quotex", "Pocket Option"]

# Display name -> Yahoo Finance symbol
PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "AUD/USD": "AUDUSD=X",
    "USD/CAD": "USDCAD=X",
    "USD/CHF": "USDCHF=X",
    "NZD/USD": "NZDUSD=X",
    "EUR/JPY": "EURJPY=X",
    "GBP/JPY": "GBPJPY=X",
    "EUR/GBP": "EURGBP=X",
    "Gold (XAU/USD)": "GC=F",
    "Bitcoin (BTC/USD)": "BTC-USD",
    "Ethereum (ETH/USD)": "ETH-USD",
}

# Display name -> yfinance interval
TIMEFRAMES = {
    "1 Minute": "1m",
    "5 Minutes": "5m",
    "15 Minutes": "15m",
}

INTERVAL_MINUTES = {"1m": 1, "5m": 5, "15m": 15}
EXPIRY_TEXT = {"1m": "1 minute", "5m": "5 minutes", "15m": "15 minutes"}

TIMEZONES = [
    "UTC",
    "Asia/Karachi",
    "Asia/Kolkata",
    "Asia/Dubai",
    "Asia/Dhaka",
    "Europe/London",
    "America/New_York",
]

MIN_CANDLES = 60          # minimum candles needed for indicators
SIGNAL_THRESHOLD = 0.20   # |score| below this => NO TRADE
STALE_MINUTES = 20        # warn if last candle is older than this
HISTORY_LIMIT = 25
