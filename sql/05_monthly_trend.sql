-- =============================================================================
-- Query 05 — Monthly Trend with Month-over-Month Change
-- -----------------------------------------------------------------------------
-- Business question:
--   How do monthly sales and transactions change from one month to the next,
--   and how do the months rank?
-- Metric definitions:
--   * Sales (Including Tax) = SUM(total_amount) per calendar month
--   * MoM change (%)        = (this month / previous month - 1) * 100, using LAG()
--   * Daily sales           = monthly sales / days with transactions in the month
--   * AOV (Paid)            = monthly sales / paid transactions in the month
-- Notes:
--   January starts on 2 January and February has 28 days, so daily sales are shown too.
--   Changes are descriptive; Notebook 03 discusses the April pattern.
-- =============================================================================

WITH monthly AS (
    SELECT
        DATE_TRUNC('month', transaction_date)                  AS month_start,
        SUM(total_amount)                                      AS sales_incl_tax,
        COUNT(*)                                               AS transactions,
        SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END)     AS paid_transactions,
        COUNT(DISTINCT transaction_date)                       AS days
    FROM transactions
    GROUP BY DATE_TRUNC('month', transaction_date)
)

SELECT
    STRFTIME(month_start, '%Y-%m')                                                        AS month,
    CAST(sales_incl_tax AS BIGINT)                                                        AS sales_incl_tax,
    transactions,
    days,
    ROUND(1.0 * sales_incl_tax / days, 0)                                                 AS daily_sales_incl_tax,
    ROUND(1.0 * sales_incl_tax / paid_transactions, 2)                                    AS aov_paid,
    ROUND(100.0 * (sales_incl_tax / LAG(sales_incl_tax) OVER (ORDER BY month_start) - 1), 1) AS sales_mom_pct,
    ROUND(100.0 * (transactions / LAG(transactions) OVER (ORDER BY month_start) - 1), 1)     AS transactions_mom_pct,
    RANK() OVER (ORDER BY sales_incl_tax DESC)                                            AS sales_rank
FROM monthly
ORDER BY month_start;
