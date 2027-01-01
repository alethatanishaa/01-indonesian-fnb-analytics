-- =============================================================================
-- Mart 06 — Payment Labels by Outlet  (dashboard/data/mart_payment_labels.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per outlet × payment_label for the whole period (3 × 3 = 9 rows).
-- Used by:
--   C9 payment profile (follows the outlet filter, not the month filter).
-- Columns:
--   * transactions, paid_transactions, zero_value_transactions
--   * sales_incl_tax     = SUM(total_amount)
--   * net_sales_excl_tax = SUM(net_sales), rounded to 3 decimals
-- Notes:
--   * No month column: at month × outlet × label, GoFood rows hold 1–4 transactions.
--   * No two-item count: GoFood at SHOP002 has 3 paid two-item transactions, and
--     suppressing only that value would not protect it (it equals the outlet's
--     two-item total in Mart 02 minus BCA and Cash). The two-item share by payment
--     label is therefore not part of C9.
--   * zero_value_transactions is 0 for BCA and GoFood: every zero-value transaction
--     is labeled Cash. A zero reveals no transaction.
--   * The meaning of the labels (BCA, Cash, GoFood) is not documented by the source;
--     GoFood is not treated as a confirmed delivery channel.
-- =============================================================================

SELECT
    outlet,
    payment_method                                                              AS payment_label,
    COUNT(*)                                                                    AS transactions,
    CAST(SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS BIGINT)          AS paid_transactions,
    CAST(SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END) AS BIGINT)              AS zero_value_transactions,
    CAST(SUM(total_amount) AS BIGINT)                                           AS sales_incl_tax,
    ROUND(SUM(net_sales), 3)                                                    AS net_sales_excl_tax
FROM transactions
GROUP BY outlet, payment_method
ORDER BY outlet, payment_label;
