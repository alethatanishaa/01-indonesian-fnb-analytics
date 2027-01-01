-- =============================================================================
-- Query 06 — Monthly Outlet Share of Sales
-- -----------------------------------------------------------------------------
-- Business question:
--   What share of each month's sales does each outlet contribute?
-- Metric definitions:
--   * Outlet sales = SUM(total_amount) per month and outlet
--   * Within-month share (%) = outlet sales / SUM(outlet sales) OVER (PARTITION BY month)
-- Notes:
--   Shares are descriptive. A lower share for one outlet in a month does not explain why;
--   the SHOP003 April pattern remains an open source-data question (Notebook 03).
-- =============================================================================

WITH monthly_outlet AS (
    SELECT
        DATE_TRUNC('month', transaction_date) AS month_start,
        outlet,
        SUM(total_amount)                     AS sales_incl_tax,
        COUNT(*)                              AS transactions
    FROM transactions
    GROUP BY DATE_TRUNC('month', transaction_date), outlet
)

SELECT
    STRFTIME(month_start, '%Y-%m')                                                          AS month,
    outlet,
    CAST(sales_incl_tax AS BIGINT)                                                          AS sales_incl_tax,
    transactions,
    ROUND(100.0 * sales_incl_tax / SUM(sales_incl_tax) OVER (PARTITION BY month_start), 2)  AS share_of_month_sales_pct
FROM monthly_outlet
ORDER BY month_start, outlet;
