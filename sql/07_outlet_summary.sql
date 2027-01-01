-- =============================================================================
-- Query 07 — Outlet Summary
-- -----------------------------------------------------------------------------
-- Business question:
--   How do the outlets compare on sales, transaction volume, and AOV?
-- Metric definitions:
--   * Sales share (%)       = outlet Sales (Including Tax) / total, via a window over all outlets
--   * Transaction share (%) = outlet transactions / all transactions
--   * AOV (All) and AOV (Paid) as defined in Query 04
-- Notes:
--   Results describe the three observed outlets only; outlet attributes such as
--   location or size are not in the data.
-- =============================================================================

WITH outlet_totals AS (
    SELECT
        outlet,
        SUM(total_amount)                                    AS sales_incl_tax,
        SUM(net_sales)                                       AS net_sales_excl_tax,
        COUNT(*)                                             AS transactions,
        SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END)   AS paid_transactions
    FROM transactions
    GROUP BY outlet
)

SELECT
    outlet,
    CAST(sales_incl_tax AS BIGINT)                                               AS sales_incl_tax,
    ROUND(net_sales_excl_tax, 2)                                                 AS net_sales_excl_tax,
    ROUND(100.0 * sales_incl_tax / SUM(sales_incl_tax) OVER (), 2)               AS sales_share_pct,
    transactions,
    ROUND(100.0 * transactions / SUM(transactions) OVER (), 2)                   AS transaction_share_pct,
    ROUND(1.0 * sales_incl_tax / transactions, 2)                                AS aov_all,
    ROUND(1.0 * sales_incl_tax / paid_transactions, 2)                           AS aov_paid
FROM outlet_totals
ORDER BY outlet;
