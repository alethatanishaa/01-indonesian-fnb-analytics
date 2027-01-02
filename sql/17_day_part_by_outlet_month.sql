-- =============================================================================
-- Query 17 — Day-Part Activity by Outlet and Month
-- -----------------------------------------------------------------------------
-- Business question:
--   Is the evening busier than midday in every month at each outlet, or does the
--   full-period result of Query 09 come from a few months?
-- Metric definitions:
--   * Day parts: morning 07:00–09:59, midday 10:00–16:59, evening 17:00–22:59
--   * Active trading hour = an outlet-date-hour with at least one recorded transaction
--   * Calendar hour slot = every calendar day × every hour in which the outlet ever
--     records a transaction; hours with no transaction count as zero
--   * Avg per active trading hour  = transactions / active trading hours (as in Query 09)
--   * Avg per calendar hour slot   = transactions / calendar hour slots (as in Notebook 03)
--   * Transactions per calendar day = transactions in the day part / calendar days
--   * Evening vs midday (%) = (evening average / midday average - 1) * 100, per
--     outlet-month; the value is repeated on the three rows of that outlet-month
-- Notes:
--   * Grain: month × outlet × day part = 9 × 3 × 3 = 81 rows. The rows come from a
--     complete calendar grid, so a day part with no transactions would still appear
--     (with 0), and an hour outside 07:00–22:59 would appear as a NULL day part.
--   * January has 30 calendar days because the data starts on 2 January.
--   * SHOP003 has no transactions before 09:00, so its morning has one hour slot.
--   * The evening uplift is concentrated in three outlet-months: SHOP001 in June, and
--     SHOP002 and SHOP003 in March. The cause is unknown. Results are descriptive.
-- =============================================================================

WITH calendar AS (
    SELECT CAST(day AS DATE) AS transaction_date
    FROM (
        SELECT UNNEST(GENERATE_SERIES(MIN(transaction_date), MAX(transaction_date), INTERVAL 1 DAY)) AS day
        FROM transactions
    ) AS days
),

outlet_hours AS (
    SELECT DISTINCT
        outlet,
        HOUR(transaction_datetime) AS hour_of_day
    FROM transactions
),

hourly AS (
    SELECT
        outlet,
        transaction_date,
        HOUR(transaction_datetime) AS hour_of_day,
        COUNT(*)                   AS transactions
    FROM transactions
    GROUP BY outlet, transaction_date, HOUR(transaction_datetime)
),

grid AS (
    SELECT
        DATE_TRUNC('month', c.transaction_date) AS month_start,
        c.transaction_date,
        o.outlet,
        CASE
            WHEN o.hour_of_day BETWEEN 7 AND 9   THEN '1. 07:00–09:59'
            WHEN o.hour_of_day BETWEEN 10 AND 16 THEN '2. 10:00–16:59'
            WHEN o.hour_of_day BETWEEN 17 AND 22 THEN '3. 17:00–22:59'
        END                                     AS day_part,
        COALESCE(h.transactions, 0)             AS transactions
    FROM calendar AS c
    CROSS JOIN outlet_hours AS o
    LEFT JOIN hourly AS h
        ON  h.outlet           = o.outlet
        AND h.transaction_date = c.transaction_date
        AND h.hour_of_day      = o.hour_of_day
),

day_parts AS (
    SELECT
        month_start,
        outlet,
        day_part,
        SUM(transactions)                                     AS transactions,
        COUNT(DISTINCT transaction_date)                      AS calendar_days,
        COUNT(*)                                              AS calendar_hour_slots,
        SUM(CASE WHEN transactions > 0 THEN 1 ELSE 0 END)     AS active_trading_hours
    FROM grid
    GROUP BY month_start, outlet, day_part
),

averages AS (
    SELECT
        *,
        1.0 * transactions / NULLIF(active_trading_hours, 0)  AS avg_active,
        1.0 * transactions / calendar_hour_slots              AS avg_calendar
    FROM day_parts
),

compared AS (
    SELECT
        *,
        MAX(CASE WHEN day_part LIKE '3.%' THEN avg_active END)   OVER outlet_month AS evening_active,
        MAX(CASE WHEN day_part LIKE '2.%' THEN avg_active END)   OVER outlet_month AS midday_active,
        MAX(CASE WHEN day_part LIKE '3.%' THEN avg_calendar END) OVER outlet_month AS evening_calendar,
        MAX(CASE WHEN day_part LIKE '2.%' THEN avg_calendar END) OVER outlet_month AS midday_calendar
    FROM averages
    WINDOW outlet_month AS (PARTITION BY outlet, month_start)
)

SELECT
    STRFTIME(month_start, '%Y-%m')                                             AS month,
    outlet,
    day_part,
    CAST(transactions AS BIGINT)                                               AS transactions,
    calendar_days,
    calendar_hour_slots,                                                       -- denominator 1
    CAST(active_trading_hours AS BIGINT)                                       AS active_trading_hours,  -- denominator 2
    ROUND(1.0 * transactions / calendar_days, 2)                               AS transactions_per_calendar_day,
    ROUND(avg_calendar, 2)                                                     AS avg_transactions_per_calendar_hour_slot,
    ROUND(avg_active, 2)                                                       AS avg_transactions_per_active_trading_hour,
    ROUND(100.0 * (evening_calendar / NULLIF(midday_calendar, 0) - 1), 1)      AS evening_vs_midday_calendar_pct,
    ROUND(100.0 * (evening_active / NULLIF(midday_active, 0) - 1), 1)          AS evening_vs_midday_active_pct
FROM compared
ORDER BY outlet, month, day_part;
