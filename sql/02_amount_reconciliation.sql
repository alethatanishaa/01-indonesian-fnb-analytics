-- =============================================================================
-- Query 02 — Amount Reconciliation
-- -----------------------------------------------------------------------------
-- Business question:
--   Do the amount columns agree with each other on every transaction?
-- Metric definitions:
--   * net_sales + tax = total_amount, within a 0.01 floating-point tolerance
--   * tax rate = tax / net_sales on paid transactions, expected to round to 0.11
--   * is_zero_value must be TRUE exactly when total_amount = 0
-- Notes:
--   The 11% rate is an observed pattern (Notebook 01), not a documented rule.
-- =============================================================================

WITH reconciliation AS (
    SELECT 1 AS check_id,
           'net_sales + tax = total_amount (tolerance 0.01)' AS check_name,
           COUNT(*) AS rows_checked,
           SUM(CASE WHEN ABS(net_sales + tax - total_amount) > 0.01 THEN 1 ELSE 0 END) AS violations
    FROM transactions

    UNION ALL
    SELECT 2, 'no negative amounts',
           COUNT(*),
           SUM(CASE WHEN net_sales < 0 OR tax < 0 OR total_amount < 0 THEN 1 ELSE 0 END)
    FROM transactions

    UNION ALL
    SELECT 3, 'tax / net_sales rounds to 0.11 (paid transactions)',
           COUNT(*),
           SUM(CASE WHEN ROUND(tax / net_sales, 4) <> 0.11 THEN 1 ELSE 0 END)
    FROM transactions
    WHERE NOT is_zero_value

    UNION ALL
    SELECT 4, 'is_zero_value agrees with total_amount = 0',
           COUNT(*),
           SUM(CASE WHEN is_zero_value <> (total_amount = 0) THEN 1 ELSE 0 END)
    FROM transactions
)

SELECT
    check_id,
    check_name,
    rows_checked,
    CAST(violations AS BIGINT) AS violations,
    violations = 0 AS passed
FROM reconciliation
ORDER BY check_id;
