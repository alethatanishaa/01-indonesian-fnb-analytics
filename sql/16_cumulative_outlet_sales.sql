-- =============================================================================
-- Query 16 — Cumulative Sales by Outlet
-- -----------------------------------------------------------------------------
-- Business question:
--   How do each outlet's sales accumulate through the period, and what share of
--   its period total has been reached by the end of each month?
-- Metric definitions:
--   * Monthly sales = SUM(total_amount) per outlet and month (aggregated first)
--   * Cumulative sales = running SUM() over months, partitioned by outlet
--   * Share of period total (%) = cumulative sales / the outlet's total for the period
-- Notes:
--   The last month's cumulative value must equal the outlet's total Sales
--   (Including Tax); Notebook 05 checks this against pandas.
-- =============================================================================

WITH monthly_outlet AS (
    SELECT
        outlet,
        DATE_TRUNC('month', transaction_date) AS month_start,
        SUM(total_amount)                     AS sales_incl_tax
    FROM transactions
    GROUP BY outlet, DATE_TRUNC('month', transaction_date)
),

cumulative AS (
    SELECT
        outlet,
        month_start,
        sales_incl_tax,
        SUM(sales_incl_tax) OVER (
            PARTITION BY outlet
            ORDER BY month_start
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        )                                                   AS cumulative_sales_incl_tax,
        SUM(sales_incl_tax) OVER (PARTITION BY outlet)      AS outlet_period_total
    FROM monthly_outlet
)

SELECT
    outlet,
    STRFTIME(month_start, '%Y-%m')                                           AS month,
    CAST(sales_incl_tax AS BIGINT)                                           AS sales_incl_tax,
    CAST(cumulative_sales_incl_tax AS BIGINT)                                AS cumulative_sales_incl_tax,
    ROUND(100.0 * cumulative_sales_incl_tax / outlet_period_total, 2)        AS share_of_period_total_pct
FROM cumulative
ORDER BY outlet, month_start;
