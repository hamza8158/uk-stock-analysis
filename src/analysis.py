"""
analysis.py
Generates all charts and visualisations for the UK stock market analysis.
Run from the project root: python3 src/analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ── Style ──────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#0f1117",
    "axes.facecolor":   "#0f1117",
    "axes.edgecolor":   "#333",
    "axes.labelcolor":  "#ccc",
    "xtick.color":      "#999",
    "ytick.color":      "#999",
    "text.color":       "#eee",
    "grid.color":       "#1e2130",
    "grid.linewidth":   0.8,
    "font.family":      "monospace",
})

COLORS = ["#00d4ff","#ff6b6b","#a8ff78","#f7971e","#c471ed","#12c2e9","#f64f59"]
os.makedirs("outputs", exist_ok=True)

# ── Load data ──────────────────────────────────────────────────────────────────
df = pd.read_csv("data/stock_data.csv", parse_dates=["date"])
print(f"✅ Loaded {len(df):,} records")

sectors  = df["sector"].unique()
tickers  = df["ticker"].unique()

# ── Fig 1: Price trend for top 5 stocks ───────────────────────────────────────
top5 = ["BP", "Glencore", "Smith+Nephew", "Halma", "AstraZeneca"]
fig, ax = plt.subplots(figsize=(12, 6))
for i, ticker in enumerate(top5):
    sub = df[df["ticker"] == ticker].sort_values("date")
    # Normalise to 100 at start
    norm = sub["close"] / sub["close"].iloc[0] * 100
    ax.plot(sub["date"], norm, lw=2, color=COLORS[i], label=ticker)
ax.axhline(100, color="#555", lw=1, ls="--", label="Base (100)")
ax.set_title("Normalised Price Performance — Top 5 Stocks (2020–2024)", fontsize=13, pad=12)
ax.set_ylabel("Normalised Price (Base=100)")
ax.legend(facecolor="#1a1d27", fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
plt.tight_layout()
plt.savefig("outputs/fig1_top5_price_trend.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig1")

# ── Fig 2: Sector total returns (bar chart) ────────────────────────────────────
sector_returns = df.groupby("sector")["daily_return"].sum().sort_values()
fig, ax = plt.subplots(figsize=(10, 5))
colors = ["#ff6b6b" if v < 0 else "#00d4ff" for v in sector_returns.values]
bars = ax.barh(sector_returns.index, sector_returns.values, color=colors, alpha=0.85)
ax.bar_label(bars, labels=[f"{v:.0f}%" for v in sector_returns.values],
             padding=5, color="#eee", fontsize=9)
ax.set_xlabel("Total Return (%)")
ax.set_title("Total Return by Sector (2020–2024)", fontsize=13, pad=12)
ax.axvline(0, color="#555", lw=1)
plt.tight_layout()
plt.savefig("outputs/fig2_sector_returns.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig2")

# ── Fig 3: COVID impact heatmap — sector x quarter 2020 ───────────────────────
covid = df[df["date"].dt.year == 2020].copy()
covid["quarter"] = covid["date"].dt.quarter
pivot = covid.groupby(["sector","quarter"])["daily_return"].sum().unstack()
pivot.columns = ["Q1 2020","Q2 2020","Q3 2020","Q4 2020"]
fig, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="RdYlGn",
            linewidths=0.5, linecolor="#222", ax=ax,
            cbar_kws={"label": "Total Return (%)"})
ax.set_title("COVID Impact — Sector Returns by Quarter (2020)", fontsize=13, pad=12)
ax.set_xlabel("")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("outputs/fig3_covid_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig3")

# ── Fig 4: Volatility vs Return scatter ───────────────────────────────────────
stock_stats = df.groupby(["ticker","sector"]).agg(
    avg_volatility=("volatility_20d","mean"),
    total_return=("daily_return","sum")
).reset_index().dropna()

fig, ax = plt.subplots(figsize=(10, 6))
sector_list = stock_stats["sector"].unique()
for i, sec in enumerate(sector_list):
    sub = stock_stats[stock_stats["sector"] == sec]
    ax.scatter(sub["avg_volatility"], sub["total_return"],
               color=COLORS[i % len(COLORS)], label=sec, s=100, alpha=0.85)
    for _, row in sub.iterrows():
        ax.annotate(row["ticker"], (row["avg_volatility"], row["total_return"]),
                    fontsize=7, color="#ccc", xytext=(4, 4), textcoords="offset points")
ax.set_xlabel("Average 20-Day Volatility (%)")
ax.set_ylabel("Total Return (%)")
ax.set_title("Risk vs Return — All Stocks (2020–2024)", fontsize=13, pad=12)
ax.axhline(0, color="#555", lw=1, ls="--")
ax.legend(facecolor="#1a1d27", fontsize=8)
plt.tight_layout()
plt.savefig("outputs/fig4_risk_vs_return.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig4")

# ── Fig 5: Annual sector performance heatmap ──────────────────────────────────
annual = df.groupby(["year","sector"])["daily_return"].sum().unstack()
fig, ax = plt.subplots(figsize=(11, 6))
sns.heatmap(annual.T, annot=True, fmt=".0f", cmap="RdYlGn",
            linewidths=0.5, linecolor="#222", ax=ax,
            cbar_kws={"label": "Total Return (%)"})
ax.set_title("Annual Sector Returns Heatmap (2020–2024)", fontsize=13, pad=12)
ax.set_xlabel("")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("outputs/fig5_annual_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig5")

# ── Fig 6: Monthly seasonality ────────────────────────────────────────────────
monthly = df.groupby("month")["daily_return"].mean()
month_names = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]
colors = ["#ff6b6b" if v < 0 else "#00d4ff" for v in monthly.values]
fig, ax = plt.subplots(figsize=(11, 5))
bars = ax.bar(month_names, monthly.values, color=colors, alpha=0.85)
ax.bar_label(bars, labels=[f"{v:.3f}%" for v in monthly.values],
             padding=4, color="#eee", fontsize=8)
ax.axhline(0, color="#555", lw=1)
ax.set_ylabel("Avg Daily Return (%)")
ax.set_title("Monthly Seasonality — Average Daily Return (2020–2024)", fontsize=13, pad=12)
plt.tight_layout()
plt.savefig("outputs/fig6_monthly_seasonality.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig6")

# ── Fig 7: Moving average chart — AstraZeneca ─────────────────────────────────
stock = df[df["ticker"] == "AstraZeneca"].sort_values("date")
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(stock["date"], stock["close"],  color="#555",    lw=1,   alpha=0.6, label="Close Price")
ax.plot(stock["date"], stock["ma_20"],  color="#00d4ff", lw=1.5, label="MA 20")
ax.plot(stock["date"], stock["ma_50"],  color="#f7971e", lw=1.5, label="MA 50")
ax.plot(stock["date"], stock["ma_200"], color="#ff6b6b", lw=2,   label="MA 200")
ax.set_title("AstraZeneca — Price & Moving Averages (2020–2024)", fontsize=13, pad=12)
ax.set_ylabel("Price (p)")
ax.legend(facecolor="#1a1d27", fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
plt.tight_layout()
plt.savefig("outputs/fig7_moving_averages.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig7")

# ── Fig 8: Volume vs price change ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
# High volume days
high_vol = df[df["volume"] > df["volume"].quantile(0.9)]
low_vol  = df[df["volume"] < df["volume"].quantile(0.1)]
axes[0].hist(high_vol["daily_return"], bins=50, color="#00d4ff", alpha=0.7, label="High Volume Days", density=True)
axes[0].hist(low_vol["daily_return"],  bins=50, color="#ff6b6b", alpha=0.7, label="Low Volume Days",  density=True)
axes[0].set_xlabel("Daily Return (%)")
axes[0].set_ylabel("Density")
axes[0].set_title("Return Distribution: High vs Low Volume", fontsize=11)
axes[0].legend(facecolor="#1a1d27", fontsize=8)
# Return distribution by sector
for i, sec in enumerate(sectors):
    sub = df[df["sector"] == sec]["daily_return"]
    axes[1].hist(sub, bins=40, alpha=0.5, color=COLORS[i % len(COLORS)], label=sec, density=True)
axes[1].set_xlabel("Daily Return (%)")
axes[1].set_title("Return Distribution by Sector", fontsize=11)
axes[1].legend(facecolor="#1a1d27", fontsize=7)
plt.suptitle("Volume & Sector Return Distributions", fontsize=13, y=1.01)
plt.tight_layout()
plt.savefig("outputs/fig8_distributions.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved fig8")

print("\n🎉 All charts saved to outputs/")