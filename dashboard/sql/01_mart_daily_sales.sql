-- =============================================================================
-- Mart 01 — Daily Sales by Outlet  (dashboard/data/mart_daily_sales.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per transaction_date × outlet (272 dates × 3 outlets = 816 rows).
-- Used by:
--   C4b weekday callout, and the number of trading days in C1.
-- Columns:
--   * transactions   = all transactions (smallest row: 14)
--   * sales_incl_tax = Sales (Including Tax) = SUM(total_amount)
-- Notes:
--   Zero-value, paid, and two-item counts are deliberately NOT in this mart: at the
--   daily grain they are often 1–4 (and paid = transactions - zero-value would
--   reveal them). Those counts are published at month × outlet in Mart 02, where
--   every value is at least 5. The sales of zero-value transactions are 0, so
--   sales_incl_tax reveals nothing about them.
-- =============================================================================

SELECT
    STRFTIME(transaction_date, '%Y-%m-%d')   AS transaction_date,
    STRFTIME(transaction_date, '%Y-%m')      AS month,
    ISODOW(transaction_date)                 AS weekday_number,  -- 1 = Monday
    DAYNAME(transaction_date)                AS weekday,
    outlet,
    COUNT(*)                                 AS transactions,
    CAST(SUM(total_amount) AS BIGINT)        AS sales_incl_tax
FROM transactions
GROUP BY transaction_date, outlet
ORDER BY transaction_date, outlet;
