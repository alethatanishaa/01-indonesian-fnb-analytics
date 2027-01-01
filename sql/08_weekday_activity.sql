-- =============================================================================
-- Query 08 — Weekday Activity
-- -----------------------------------------------------------------------------
-- Business question:
--   On an average day, how many transactions and how much in sales does each
--   weekday have?
-- Metric definitions:
--   * Average per day = daily totals averaged over the dates of that weekday
--     (the denominator is the number of dates, not the number of transactions)
-- Notes:
--   Every one of the 272 dates has transactions, so each weekday has 38–39 dates.
-- =============================================================================

WITH daily AS (
    SELECT
        transaction_date,
        ISODOW(transaction_date)  AS weekday_number,   -- 1 = Monday ... 7 = Sunday
        DAYNAME(transaction_date) AS weekday,
        COUNT(*)                  AS transactions,
        SUM(total_amount)         AS sales_incl_tax
    FROM transactions
    GROUP BY transaction_date
)

SELECT
    weekday_number,
    weekday,
    COUNT(*)                          AS dates,
    ROUND(AVG(transactions), 2)       AS avg_transactions_per_day,
    ROUND(AVG(sales_incl_tax), 0)     AS avg_sales_incl_tax_per_day
FROM daily
GROUP BY weekday_number, weekday
ORDER BY weekday_number;
