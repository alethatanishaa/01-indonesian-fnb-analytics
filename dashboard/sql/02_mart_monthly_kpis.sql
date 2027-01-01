-- =============================================================================
-- Mart 02 — Monthly KPIs by Outlet  (dashboard/data/mart_monthly_kpis.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per month × outlet (9 months × 3 outlets = 27 rows).
-- Used by:
--   KPI cards, C1 monthly sales trend, C2 sales by outlet, C3 monthly outlet share,
--   C7 two-item share by outlet.
-- Columns (all additive; dashboard filters are whole months, so every KPI for any
-- month range and outlet selection is a ratio of sums of these columns):
--   * days                       = dates with at least one transaction
--   * transactions               = all transactions
--   * paid_transactions          = transactions where is_zero_value = FALSE
--   * zero_value_transactions    = transactions where is_zero_value = TRUE
--   * two_item_transactions      = transactions with total_items = 2
--   * paid_two_item_transactions = paid transactions with total_items = 2
--   * sales_incl_tax             = Sales (Including Tax) = SUM(total_amount)
--   * net_sales_excl_tax         = Net Sales (Excluding Tax) = SUM(net_sales),
--                                  rounded to 3 decimals (the source precision)
-- Notes:
--   Ratios are not stored; dashboard/metrics.py recomputes them from these sums.
--   Every published count is at least 5 (smallest: 28 days, 33 zero-value).
-- =============================================================================

SELECT
    STRFTIME(transaction_date, '%Y-%m')                                         AS month,
    outlet,
    COUNT(DISTINCT transaction_date)                                            AS days,
    COUNT(*)                                                                    AS transactions,
    CAST(SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS BIGINT)          AS paid_transactions,
    CAST(SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END) AS BIGINT)              AS zero_value_transactions,
    CAST(SUM(CASE WHEN total_items = 2 THEN 1 ELSE 0 END) AS BIGINT)            AS two_item_transactions,
    CAST(SUM(CASE WHEN NOT is_zero_value AND total_items = 2 THEN 1 ELSE 0 END) AS BIGINT)
                                                                                AS paid_two_item_transactions,
    CAST(SUM(total_amount) AS BIGINT)                                           AS sales_incl_tax,
    ROUND(SUM(net_sales), 3)                                                    AS net_sales_excl_tax
FROM transactions
GROUP BY STRFTIME(transaction_date, '%Y-%m'), outlet
ORDER BY month, outlet;
