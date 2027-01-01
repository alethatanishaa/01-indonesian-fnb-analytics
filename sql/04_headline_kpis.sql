-- =============================================================================
-- Query 04 — Headline KPIs
-- -----------------------------------------------------------------------------
-- Business question:
--   What are the headline sales and transaction figures for the whole period?
-- Metric definitions:
--   * Sales (Including Tax)     = SUM(total_amount)
--   * Net Sales (Excluding Tax) = SUM(net_sales)
--   * Paid transactions         = transactions where is_zero_value = FALSE
--   * AOV (All Transactions)    = Sales (Including Tax) / all transactions
--   * AOV (Paid Transactions)   = Sales (Including Tax) / paid transactions
--   * Zero-value share (%)      = zero-value transactions / all transactions
--   * Paid two-item share (%)   = paid transactions with total_items = 2 / paid transactions
-- Notes:
--   Conditional aggregation uses standard CASE WHEN; DuckDB's FILTER clause is an alternative.
-- =============================================================================

WITH totals AS (
    SELECT
        SUM(total_amount)                                                        AS sales_incl_tax,
        SUM(net_sales)                                                           AS net_sales_excl_tax,
        COUNT(*)                                                                 AS transactions,
        SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END)                       AS paid_transactions,
        SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END)                           AS zero_value_transactions,
        SUM(CASE WHEN NOT is_zero_value AND total_items = 2 THEN 1 ELSE 0 END)   AS paid_two_item_transactions,
        SUM(CASE WHEN total_items = 2 THEN 1 ELSE 0 END)                         AS two_item_receipts,
        COUNT(DISTINCT transaction_date)                                         AS days_observed
    FROM transactions
)

SELECT
    CAST(sales_incl_tax AS BIGINT)                                        AS sales_incl_tax,
    ROUND(net_sales_excl_tax, 2)                                          AS net_sales_excl_tax,
    transactions,
    CAST(paid_transactions AS BIGINT)                                     AS paid_transactions,
    CAST(zero_value_transactions AS BIGINT)                               AS zero_value_transactions,
    ROUND(100.0 * zero_value_transactions / transactions, 2)              AS zero_value_share_pct,
    ROUND(1.0 * sales_incl_tax / transactions, 2)                         AS aov_all,
    ROUND(1.0 * sales_incl_tax / paid_transactions, 2)                    AS aov_paid,
    CAST(two_item_receipts AS BIGINT)                                     AS two_item_receipts,
    ROUND(100.0 * paid_two_item_transactions / paid_transactions, 2)      AS paid_two_item_share_pct,
    days_observed
FROM totals
ORDER BY sales_incl_tax;  -- single-row result, ORDER BY kept for the project's determinism convention
