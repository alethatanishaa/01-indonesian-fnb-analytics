-- =============================================================================
-- Query 09 — Day-Part Activity per Active Trading Hour, by Outlet
-- -----------------------------------------------------------------------------
-- Business question:
--   Within each outlet, how busy is each part of the day per active trading hour?
-- Metric definitions:
--   * Active trading hour = an outlet-date-hour with at least one recorded transaction
--   * Avg transactions per active trading hour = transactions / active trading hours
--   * Day parts: 07:00–09:59, 10:00–16:59, 17:00–22:59
-- Notes:
--   * Hours with no recorded transaction are excluded, because a closed hour cannot
--     be told apart from an open hour with no recorded transaction.
--   * The denominator counts only active hours in the data, so outlets with
--     different trading-hour coverage are not forced onto the same schedule.
--   * SHOP003 has no transactions before 09:00, so its first day part contains
--     only 09:00–09:59.
--   * Notebook 03 used a different denominator (all calendar days per hour slot),
--     so its numbers are not directly comparable with this query's.
-- =============================================================================

WITH hourly AS (
    SELECT
        outlet,
        transaction_date,
        HOUR(transaction_datetime) AS hour_of_day,
        COUNT(*)                   AS transactions
    FROM transactions
    GROUP BY outlet, transaction_date, HOUR(transaction_datetime)
),

labelled AS (
    SELECT
        outlet,
        hour_of_day,
        transactions,
        CASE
            WHEN hour_of_day BETWEEN 7 AND 9   THEN '1. 07:00–09:59'
            WHEN hour_of_day BETWEEN 10 AND 16 THEN '2. 10:00–16:59'
            WHEN hour_of_day BETWEEN 17 AND 22 THEN '3. 17:00–22:59'
        END AS day_part
    FROM hourly
)

SELECT
    outlet,
    day_part,
    MIN(hour_of_day)                                   AS first_hour,
    MAX(hour_of_day)                                   AS last_hour,
    CAST(SUM(transactions) AS BIGINT)                  AS transactions,
    COUNT(*)                                           AS active_trading_hours,  -- denominator
    ROUND(1.0 * SUM(transactions) / COUNT(*), 2)       AS avg_transactions_per_active_trading_hour
FROM labelled
GROUP BY outlet, day_part
ORDER BY outlet, day_part;
