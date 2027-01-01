-- =============================================================================
-- Mart 03 — Hourly Activity by Outlet and Month  (dashboard/data/mart_hourly_activity.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per month × outlet × hour_of_day that has at least one transaction.
-- Used by:
--   C4 transactions per active trading hour, by day part and outlet.
-- Columns:
--   * transactions         = transactions recorded in that month, outlet, and hour
--   * active_trading_hours = outlet-date-hours with at least one recorded transaction
--                            (the same denominator as sql/09_day_part_by_outlet.sql)
--   * day_part             = the Query 09 labels: 07:00–09:59, 10:00–16:59, 17:00–22:59
-- Notes:
--   Both counts are additive, so the day-part metric for any filter is
--   SUM(transactions) / SUM(active_trading_hours). SHOP003 has no transactions
--   before 09:00, so its first day part contains only the 09:00 hour.
-- =============================================================================

WITH hourly AS (
    SELECT
        outlet,
        transaction_date,
        HOUR(transaction_datetime) AS hour_of_day,
        COUNT(*)                   AS transactions
    FROM transactions
    GROUP BY outlet, transaction_date, HOUR(transaction_datetime)
)

SELECT
    STRFTIME(transaction_date, '%Y-%m')                 AS month,
    outlet,
    hour_of_day,
    CASE
        WHEN hour_of_day BETWEEN 7 AND 9   THEN '1. 07:00–09:59'
        WHEN hour_of_day BETWEEN 10 AND 16 THEN '2. 10:00–16:59'
        WHEN hour_of_day BETWEEN 17 AND 22 THEN '3. 17:00–22:59'
    END                                                 AS day_part,
    CAST(SUM(transactions) AS BIGINT)                   AS transactions,
    COUNT(*)                                            AS active_trading_hours
FROM hourly
GROUP BY STRFTIME(transaction_date, '%Y-%m'), outlet, hour_of_day
ORDER BY month, outlet, hour_of_day;
