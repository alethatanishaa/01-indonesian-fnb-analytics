-- =============================================================================
-- Query 01 — Row Counts and Key Integrity
-- -----------------------------------------------------------------------------
-- Business question:
--   Are the processed tables complete, and are their keys unique and non-null?
-- Metric definitions:
--   * duplicate keys  = COUNT(*) - COUNT(DISTINCT key)
--   * null key values = COUNT(*) - COUNT(key)
--   * item rows should equal SUM(total_items): one row per item entry on a receipt
-- Notes:
--   Expected row counts are checked against pandas in Notebook 05, not hard-coded here.
-- =============================================================================

WITH checks AS (
    SELECT 1 AS check_id,
           'transactions: rows' AS check_name,
           (SELECT COUNT(*) FROM transactions) AS value,
           'reported (compared with pandas)' AS rule

    UNION ALL
    SELECT 2, 'transactions: duplicate receipt_number',
           (SELECT COUNT(*) - COUNT(DISTINCT receipt_number) FROM transactions),
           'must be 0'

    UNION ALL
    SELECT 3, 'transactions: null receipt_number / outlet / transaction_datetime',
           (SELECT 3 * COUNT(*) - COUNT(receipt_number) - COUNT(outlet) - COUNT(transaction_datetime)
            FROM transactions),
           'must be 0'

    UNION ALL
    SELECT 4, 'products: rows',
           (SELECT COUNT(*) FROM products),
           'reported (compared with pandas)'

    UNION ALL
    SELECT 5, 'products: duplicate product_id',
           (SELECT COUNT(*) - COUNT(DISTINCT product_id) FROM products),
           'must be 0'

    UNION ALL
    SELECT 6, 'transaction_items: rows',
           (SELECT COUNT(*) FROM transaction_items),
           'reported (compared with pandas)'

    UNION ALL
    SELECT 7, 'transaction_items: duplicate (receipt_number, item_position)',
           (SELECT COUNT(*) FROM (
                SELECT receipt_number, item_position
                FROM transaction_items
                GROUP BY receipt_number, item_position
                HAVING COUNT(*) > 1
           ) AS duplicated_keys),
           'must be 0'

    UNION ALL
    SELECT 8, 'transaction_items: rows minus SUM(transactions.total_items)',
           (SELECT COUNT(*) FROM transaction_items) - (SELECT SUM(total_items) FROM transactions),
           'must be 0'
)

SELECT
    check_id,
    check_name,
    CAST(value AS BIGINT) AS value,
    rule,
    CASE WHEN rule = 'must be 0' THEN value = 0 END AS passed
FROM checks
ORDER BY check_id;
