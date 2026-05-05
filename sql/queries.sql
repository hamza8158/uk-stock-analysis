-- ============================================================
-- UK Stock Market Analysis — SQL Queries
-- Author: Hamza Khan
-- Database: SQLite (run via src/run_queries.py)
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- 1. OVERVIEW: Key headline metrics
-- ────────────────────────────────────────────────────────────
SELECT
    COUNT(DISTINCT ticker)                          AS total_stocks,
    COUNT(DISTINCT sector)                          AS total_sectors,
    COUNT(*)                                        AS total_trading_days,
    ROUND(AVG(daily_return), 4)                     AS avg_daily_return_pct,
    ROUND(AVG(volume), 0)                           AS avg_daily_volume,
    MIN(date)                                       AS start_date,
    MAX(date)                                       AS end_date
FROM stocks;


-- ────────────────────────────────────────────────────────────
-- 2. BEST PERFORMING STOCKS (total return 2020-2024)
-- ────────────────────────────────────────────────────────────
WITH first_last AS (
    SELECT
        ticker,
        sector,
        FIRST_VALUE(close) OVER (PARTITION BY ticker ORDER BY date)      AS start_price,
        LAST_VALUE(close)  OVER (PARTITION BY ticker ORDER BY date
                                 ROWS BETWEEN UNBOUNDED PRECEDING
                                 AND UNBOUNDED FOLLOWING)                AS end_price
    FROM stocks
)
SELECT DISTINCT
    ticker,
    sector,
    ROUND(start_price, 2)                                               AS start_price,
    ROUND(end_price, 2)                                                 AS end_price,
    ROUND((end_price - start_price) / start_price * 100, 2)            AS total_return_pct
FROM first_last
ORDER BY total_return_pct DESC;


-- ────────────────────────────────────────────────────────────
-- 3. SECTOR PERFORMANCE — average return by sector
-- ────────────────────────────────────────────────────────────
SELECT
    sector,
    COUNT(DISTINCT ticker)                          AS num_stocks,
    ROUND(AVG(daily_return), 4)                     AS avg_daily_return_pct,
    ROUND(SUM(daily_return), 2)                     AS total_return_pct,
    ROUND(AVG(volatility_20d), 4)                   AS avg_volatility,
    ROUND(AVG(volume), 0)                           AS avg_volume
FROM stocks
GROUP BY sector
ORDER BY total_return_pct DESC;


-- ────────────────────────────────────────────────────────────
-- 4. ANNUAL PERFORMANCE BY SECTOR
-- ────────────────────────────────────────────────────────────
SELECT
    year,
    sector,
    ROUND(SUM(daily_return), 2)                     AS annual_return_pct,
    ROUND(AVG(volatility_20d), 4)                   AS avg_volatility
FROM stocks
GROUP BY year, sector
ORDER BY year, annual_return_pct DESC;


-- ────────────────────────────────────────────────────────────
-- 5. COVID IMPACT — compare 2019 vs 2020 returns by sector
-- ────────────────────────────────────────────────────────────
SELECT
    sector,
    ROUND(SUM(CASE WHEN year = 2020 AND month BETWEEN 1 AND 3
              THEN daily_return ELSE 0 END), 2)     AS q1_2020_return,
    ROUND(SUM(CASE WHEN year = 2020 AND month BETWEEN 4 AND 6
              THEN daily_return ELSE 0 END), 2)     AS q2_2020_return,
    ROUND(SUM(CASE WHEN year = 2020 AND month BETWEEN 7 AND 9
              THEN daily_return ELSE 0 END), 2)     AS q3_2020_return,
    ROUND(SUM(CASE WHEN year = 2020 AND month BETWEEN 10 AND 12
              THEN daily_return ELSE 0 END), 2)     AS q4_2020_return
FROM stocks
GROUP BY sector
ORDER BY q1_2020_return ASC;


-- ────────────────────────────────────────────────────────────
-- 6. MOST VOLATILE STOCKS
-- ────────────────────────────────────────────────────────────
SELECT
    ticker,
    sector,
    ROUND(AVG(volatility_20d), 4)                   AS avg_volatility,
    ROUND(MAX(daily_return), 2)                     AS best_day_pct,
    ROUND(MIN(daily_return), 2)                     AS worst_day_pct,
    COUNT(CASE WHEN daily_return > 3 THEN 1 END)    AS days_up_over_3pct,
    COUNT(CASE WHEN daily_return < -3 THEN 1 END)   AS days_down_over_3pct
FROM stocks
GROUP BY ticker, sector
ORDER BY avg_volatility DESC;


-- ────────────────────────────────────────────────────────────
-- 7. MONTHLY SEASONALITY — which months perform best?
-- ────────────────────────────────────────────────────────────
SELECT
    month,
    ROUND(AVG(daily_return), 4)                     AS avg_daily_return,
    ROUND(SUM(daily_return), 2)                     AS total_return,
    COUNT(*)                                        AS trading_days
FROM stocks
GROUP BY month
ORDER BY avg_daily_return DESC;


-- ────────────────────────────────────────────────────────────
-- 8. TOP 10 BEST SINGLE DAYS (biggest positive returns)
-- ────────────────────────────────────────────────────────────
SELECT
    date,
    ticker,
    sector,
    ROUND(daily_return, 2)                          AS daily_return_pct,
    ROUND(close, 2)                                 AS close_price,
    volume
FROM stocks
ORDER BY daily_return DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- 9. TOP 10 WORST SINGLE DAYS (biggest crashes)
-- ────────────────────────────────────────────────────────────
SELECT
    date,
    ticker,
    sector,
    ROUND(daily_return, 2)                          AS daily_return_pct,
    ROUND(close, 2)                                 AS close_price,
    volume
FROM stocks
ORDER BY daily_return ASC
LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- 10. TRADING SIGNALS — stocks where price crossed above MA50
--     (golden cross signal — bullish indicator)
-- ────────────────────────────────────────────────────────────
SELECT
    date,
    ticker,
    sector,
    ROUND(close, 2)                                 AS close_price,
    ROUND(ma_50, 2)                                 AS ma_50,
    ROUND(close - ma_50, 2)                         AS price_vs_ma50
FROM stocks
WHERE close > ma_50
  AND ma_50 IS NOT NULL
  AND year = 2024
ORDER BY price_vs_ma50 DESC
LIMIT 15;


-- ────────────────────────────────────────────────────────────
-- 11. VOLUME ANALYSIS — highest trading volume days
-- ────────────────────────────────────────────────────────────
SELECT
    ticker,
    sector,
    ROUND(AVG(volume), 0)                           AS avg_volume,
    MAX(volume)                                     AS peak_volume,
    ROUND(AVG(CASE WHEN volume > AVG(volume) OVER (PARTITION BY ticker)
              THEN daily_return END), 4)            AS return_on_high_volume_days
FROM stocks
GROUP BY ticker, sector
ORDER BY avg_volume DESC;


-- ────────────────────────────────────────────────────────────
-- 12. YEAR ON YEAR COMPARISON — all sectors all years
-- ────────────────────────────────────────────────────────────
SELECT
    year,
    COUNT(DISTINCT ticker)                          AS active_stocks,
    ROUND(AVG(daily_return), 4)                     AS avg_daily_return,
    ROUND(AVG(volatility_20d), 4)                   AS avg_volatility,
    ROUND(AVG(volume), 0)                           AS avg_volume,
    COUNT(CASE WHEN daily_return > 0 THEN 1 END)    AS positive_days,
    COUNT(CASE WHEN daily_return < 0 THEN 1 END)    AS negative_days
FROM stocks
GROUP BY year
ORDER BY year;
