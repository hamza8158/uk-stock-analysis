"""
run_queries.py
Loads stock_data.csv into SQLite and runs all business queries.
"""

import pandas as pd
import sqlite3
import os

# ── Load data ──────────────────────────────────────────────────────────────────
df = pd.read_csv("data/stock_data.csv")
conn = sqlite3.connect(":memory:")
df.to_sql("stocks", conn, if_exists="replace", index=False)
print(f"✅ Loaded {len(df):,} records into SQLite\n")

os.makedirs("outputs", exist_ok=True)

queries = {
    "1. Overview Metrics": """
        SELECT COUNT(DISTINCT ticker) AS total_stocks,
               COUNT(DISTINCT sector) AS total_sectors,
               COUNT(*) AS total_trading_days,
               ROUND(AVG(daily_return), 4) AS avg_daily_return_pct,
               MIN(date) AS start_date, MAX(date) AS end_date
        FROM stocks""",

    "2. Best Performing Stocks": """
        WITH first_last AS (
            SELECT ticker, sector,
                   FIRST_VALUE(close) OVER (PARTITION BY ticker ORDER BY date) AS start_price,
                   LAST_VALUE(close)  OVER (PARTITION BY ticker ORDER BY date
                                            ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS end_price
            FROM stocks)
        SELECT DISTINCT ticker, sector,
               ROUND(start_price,2) AS start_price,
               ROUND(end_price,2) AS end_price,
               ROUND((end_price-start_price)/start_price*100,2) AS total_return_pct
        FROM first_last ORDER BY total_return_pct DESC""",

    "3. Sector Performance": """
        SELECT sector, COUNT(DISTINCT ticker) AS num_stocks,
               ROUND(AVG(daily_return),4) AS avg_daily_return_pct,
               ROUND(SUM(daily_return),2) AS total_return_pct,
               ROUND(AVG(volatility_20d),4) AS avg_volatility
        FROM stocks GROUP BY sector ORDER BY total_return_pct DESC""",

    "4. Annual Performance by Sector": """
        SELECT year, sector,
               ROUND(SUM(daily_return),2) AS annual_return_pct,
               ROUND(AVG(volatility_20d),4) AS avg_volatility
        FROM stocks GROUP BY year, sector ORDER BY year, annual_return_pct DESC""",

    "5. COVID Impact Q1-Q4 2020": """
        SELECT sector,
               ROUND(SUM(CASE WHEN year=2020 AND month BETWEEN 1 AND 3 THEN daily_return ELSE 0 END),2) AS q1_2020,
               ROUND(SUM(CASE WHEN year=2020 AND month BETWEEN 4 AND 6 THEN daily_return ELSE 0 END),2) AS q2_2020,
               ROUND(SUM(CASE WHEN year=2020 AND month BETWEEN 7 AND 9 THEN daily_return ELSE 0 END),2) AS q3_2020,
               ROUND(SUM(CASE WHEN year=2020 AND month BETWEEN 10 AND 12 THEN daily_return ELSE 0 END),2) AS q4_2020
        FROM stocks GROUP BY sector ORDER BY q1_2020 ASC""",

    "6. Most Volatile Stocks": """
        SELECT ticker, sector,
               ROUND(AVG(volatility_20d),4) AS avg_volatility,
               ROUND(MAX(daily_return),2) AS best_day_pct,
               ROUND(MIN(daily_return),2) AS worst_day_pct
        FROM stocks GROUP BY ticker, sector ORDER BY avg_volatility DESC""",

    "7. Monthly Seasonality": """
        SELECT month,
               ROUND(AVG(daily_return),4) AS avg_daily_return,
               ROUND(SUM(daily_return),2) AS total_return,
               COUNT(*) AS trading_days
        FROM stocks GROUP BY month ORDER BY avg_daily_return DESC""",

    "8. Top 10 Best Single Days": """
        SELECT date, ticker, sector,
               ROUND(daily_return,2) AS daily_return_pct,
               ROUND(close,2) AS close_price
        FROM stocks ORDER BY daily_return DESC LIMIT 10""",

    "9. Top 10 Worst Single Days": """
        SELECT date, ticker, sector,
               ROUND(daily_return,2) AS daily_return_pct,
               ROUND(close,2) AS close_price
        FROM stocks ORDER BY daily_return ASC LIMIT 10""",

    "10. Bullish Signals 2024": """
        SELECT date, ticker, sector,
               ROUND(close,2) AS close_price,
               ROUND(ma_50,2) AS ma_50,
               ROUND(close-ma_50,2) AS price_vs_ma50
        FROM stocks WHERE close > ma_50 AND ma_50 IS NOT NULL AND year=2024
        ORDER BY price_vs_ma50 DESC LIMIT 15""",

    "11. Volume Analysis": """
        SELECT ticker, sector,
               ROUND(AVG(volume),0) AS avg_volume,
               MAX(volume) AS peak_volume
        FROM stocks GROUP BY ticker, sector ORDER BY avg_volume DESC""",

    "12. Year on Year Comparison": """
        SELECT year, COUNT(DISTINCT ticker) AS active_stocks,
               ROUND(AVG(daily_return),4) AS avg_daily_return,
               ROUND(AVG(volatility_20d),4) AS avg_volatility,
               COUNT(CASE WHEN daily_return > 0 THEN 1 END) AS positive_days,
               COUNT(CASE WHEN daily_return < 0 THEN 1 END) AS negative_days
        FROM stocks GROUP BY year ORDER BY year""",
}

for name, sql in queries.items():
    print(f"── {name} " + "─" * (48 - len(name)))
    result = pd.read_sql_query(sql, conn)
    print(result.to_string(index=False))
    safe = name.split(".")[0].strip()
    result.to_csv(f"outputs/query_{safe}.csv", index=False)
    print()

conn.close()
print("✅ All queries done. Results saved to outputs/")
