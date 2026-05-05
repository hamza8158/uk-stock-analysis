"""
data_generator.py
Generates a realistic synthetic FTSE 100 stock market dataset (2020-2024).
Run this first before anything else.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

# ── FTSE 100 Stocks by Sector ──────────────────────────────────────────────────
stocks = {
    # Finance
    "HSBC":    {"sector": "Finance",    "base_price": 520,  "volatility": 0.018},
    "Barclays":{"sector": "Finance",    "base_price": 185,  "volatility": 0.022},
    "Lloyds":  {"sector": "Finance",    "base_price": 55,   "volatility": 0.020},
    "Aviva":   {"sector": "Finance",    "base_price": 410,  "volatility": 0.016},
    # Energy
    "Shell":   {"sector": "Energy",     "base_price": 2200, "volatility": 0.019},
    "BP":      {"sector": "Energy",     "base_price": 380,  "volatility": 0.021},
    "Centrica":{"sector": "Energy",     "base_price": 95,   "volatility": 0.025},
    # Healthcare
    "AstraZeneca":{"sector": "Healthcare","base_price": 8500,"volatility": 0.014},
    "GSK":     {"sector": "Healthcare", "base_price": 1450, "volatility": 0.013},
    "Smith+Nephew":{"sector":"Healthcare","base_price": 1050,"volatility": 0.015},
    # Technology
    "Sage":    {"sector": "Technology", "base_price": 750,  "volatility": 0.020},
    "Halma":   {"sector": "Technology", "base_price": 2100, "volatility": 0.018},
    "Aveva":   {"sector": "Technology", "base_price": 3200, "volatility": 0.022},
    # Consumer
    "Unilever":{"sector": "Consumer",   "base_price": 3800, "volatility": 0.012},
    "Diageo":  {"sector": "Consumer",   "base_price": 3500, "volatility": 0.013},
    "Tesco":   {"sector": "Consumer",   "base_price": 280,  "volatility": 0.015},
    # Mining
    "Rio Tinto":{"sector": "Mining",    "base_price": 5200, "volatility": 0.023},
    "Glencore":{"sector": "Mining",     "base_price": 380,  "volatility": 0.026},
    "Anglo American":{"sector":"Mining","base_price": 2800, "volatility": 0.024},
    # Telecom
    "Vodafone":{"sector": "Telecom",    "base_price": 140,  "volatility": 0.017},
    "BT Group":{"sector": "Telecom",    "base_price": 165,  "volatility": 0.019},
}

# ── Market events that affect prices ──────────────────────────────────────────
market_events = {
    # COVID crash
    "2020-03": {"Finance": -0.35, "Energy": -0.45, "Healthcare": 0.08,
                "Technology": -0.10, "Consumer": -0.20, "Mining": -0.30, "Telecom": -0.15},
    # COVID recovery
    "2020-11": {"Finance": 0.15,  "Energy": 0.20,  "Healthcare": 0.05,
                "Technology": 0.10, "Consumer": 0.12, "Mining": 0.18, "Telecom": 0.08},
    # Energy crisis
    "2022-02": {"Finance": -0.08, "Energy": 0.35,  "Healthcare": -0.05,
                "Technology": -0.15, "Consumer": -0.12, "Mining": 0.20, "Telecom": -0.08},
    # Rate hikes
    "2022-09": {"Finance": 0.10,  "Energy": 0.05,  "Healthcare": -0.08,
                "Technology": -0.20, "Consumer": -0.15, "Mining": -0.10, "Telecom": -0.12},
    # Recovery 2023
    "2023-06": {"Finance": 0.08,  "Energy": -0.05, "Healthcare": 0.10,
                "Technology": 0.18, "Consumer": 0.08, "Mining": 0.05, "Telecom": 0.06},
}

# ── Generate daily prices ──────────────────────────────────────────────────────
dates = pd.bdate_range("2020-01-01", "2024-12-31")  # business days only
records = []

for ticker, info in stocks.items():
    price = info["base_price"]
    vol   = info["volatility"]
    sector = info["sector"]

    for date in dates:
        ym = date.strftime("%Y-%m")

        # Apply market events
        event_impact = 0
        if ym in market_events and sector in market_events[ym]:
            event_impact = market_events[ym][sector] / 20  # spread over ~20 trading days

        # Daily return: random walk + event + slight upward drift
        daily_return = (
            np.random.normal(0.0003, vol)
            + event_impact
        )

        open_price  = round(price, 2)
        close_price = round(price * (1 + daily_return), 2)
        high_price  = round(max(open_price, close_price) * np.random.uniform(1.001, 1.015), 2)
        low_price   = round(min(open_price, close_price) * np.random.uniform(0.985, 0.999), 2)
        volume      = int(np.random.uniform(1_000_000, 50_000_000))

        records.append({
            "date":          date.date(),
            "ticker":        ticker,
            "sector":        sector,
            "open":          open_price,
            "high":          high_price,
            "low":           low_price,
            "close":         close_price,
            "volume":        volume,
            "daily_return":  round(daily_return * 100, 4),  # as percentage
        })

        price = close_price  # next day opens at today's close

df = pd.DataFrame(records)
df["year"]  = pd.to_datetime(df["date"]).dt.year
df["month"] = pd.to_datetime(df["date"]).dt.month
df["week"]  = pd.to_datetime(df["date"]).dt.isocalendar().week.astype(int)

# ── Moving averages ────────────────────────────────────────────────────────────
df = df.sort_values(["ticker", "date"])
df["ma_20"]  = df.groupby("ticker")["close"].transform(lambda x: x.rolling(20).mean()).round(2)
df["ma_50"]  = df.groupby("ticker")["close"].transform(lambda x: x.rolling(50).mean()).round(2)
df["ma_200"] = df.groupby("ticker")["close"].transform(lambda x: x.rolling(200).mean()).round(2)

# ── Volatility (rolling 20-day std of returns) ────────────────────────────────
df["volatility_20d"] = df.groupby("ticker")["daily_return"].transform(
    lambda x: x.rolling(20).std()).round(4)

os.makedirs("data", exist_ok=True)
df.to_csv("data/stock_data.csv", index=False)

print("✅ Dataset generated:", df.shape)
print(f"   Stocks:      {df['ticker'].nunique()}")
print(f"   Sectors:     {df['sector'].nunique()}")
print(f"   Date range:  {df['date'].min()} to {df['date'].max()}")
print(f"   Total rows:  {len(df):,}")
print("\nSample:")
print(df[["date","ticker","sector","open","close","daily_return","ma_20"]].head(10))
