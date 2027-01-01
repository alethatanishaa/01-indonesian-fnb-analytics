-- =============================================================================
-- Query 15 — Zero-Value Transactions by Outlet and Month
-- -----------------------------------------------------------------------------
-- Business question:
--   How common are zero-value transactions in each outlet and month, and how do
--   they relate to the recorded loyalty-card flag?
-- Metric definitions:
--   * Zero-value share (%) = zero-value transactions / all transactions in the cell
--   * Flag cross-tab: zero-value and paid transactions split by use_loyalty_card
-- Notes:
--   The meaning of zero-value transactions and of the loyalty flag is not documented.
--   They are not treated as confirmed loyalty redemptions.
-- =============================================================================

SELECT
    STRFTIME(DATE_TRUNC('month', transaction_date), '%Y-%m')                             AS month,
    outlet,
    COUNT(*)                                                                             AS transactions,
    CAST(SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END) AS BIGINT)                       AS zero_value_transactions,
    ROUND(100.0 * SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END) / COUNT(*), 2)          AS zero_value_share_pct,
    CAST(SUM(CASE WHEN is_zero_value AND use_loyalty_card THEN 1 ELSE 0 END) AS BIGINT)  AS zero_value_with_loyalty_flag,
    CAST(SUM(CASE WHEN NOT is_zero_value AND use_loyalty_card THEN 1 ELSE 0 END) AS BIGINT) AS paid_with_loyalty_flag
FROM transactions
GROUP BY DATE_TRUNC('month', transaction_date), outlet
ORDER BY month, outlet;
