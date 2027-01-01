-- =============================================================================
-- Query 14 — Payment Labels and Basket Size
-- -----------------------------------------------------------------------------
-- Business question:
--   How are transactions distributed across the recorded payment labels, and how
--   often do their paid transactions contain two items?
-- Metric definitions:
--   * Transaction share (%)   = label transactions / all transactions
--   * Paid two-item share (%) = paid transactions with total_items = 2 / paid transactions
--   * AOV (Paid)              = label Sales (Including Tax) / label paid transactions
-- Notes:
--   The meaning of the labels (BCA, Cash, GoFood) is not documented by the source;
--   GoFood is not treated as a confirmed delivery channel. GoFood has only 102
--   transactions, so its shares are imprecise.
-- =============================================================================

WITH by_label AS (
    SELECT
        payment_method                                                         AS payment_label,
        COUNT(*)                                                               AS transactions,
        SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END)                         AS zero_value_transactions,
        SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END)                     AS paid_transactions,
        SUM(CASE WHEN NOT is_zero_value AND total_items = 2 THEN 1 ELSE 0 END) AS paid_two_item_transactions,
        SUM(total_amount)                                                      AS sales_incl_tax
    FROM transactions
    GROUP BY payment_method
)

SELECT
    payment_label,
    transactions,
    ROUND(100.0 * transactions / SUM(transactions) OVER (), 2)              AS transaction_share_pct,
    CAST(zero_value_transactions AS BIGINT)                                 AS zero_value_transactions,
    CAST(paid_transactions AS BIGINT)                                       AS paid_transactions,
    ROUND(100.0 * paid_two_item_transactions / paid_transactions, 2)        AS paid_two_item_share_pct,
    ROUND(1.0 * sales_incl_tax / paid_transactions, 2)                      AS aov_paid
FROM by_label
ORDER BY transactions DESC, payment_label;
