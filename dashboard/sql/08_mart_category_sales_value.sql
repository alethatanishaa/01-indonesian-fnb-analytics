-- =============================================================================
-- Mart 08 — Reconstructed Sales Value by Category  (dashboard/data/mart_category_sales_value.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per category for the whole period, all outlets (6 rows).
-- Used by:
--   C10 category occurrence vs. sales value share (follows no filter).
-- Columns:
--   * occurrences          = transaction_items rows, all transactions (as in Mart 04)
--   * sales_value_incl_tax = sum of catalog price over items on PAID transactions
--                            (same definition as sql/19_category_sales_value.sql)
-- Notes:
--   The value is reconstructed from catalog prices, which add up to the recorded
--   total on every paid receipt (sql/18_catalog_price_reconciliation.sql). It is
--   not directly recorded item-level revenue.
--   The grain has no outlet or month on purpose: at month × outlet × category,
--   the number of zero-value transactions could be worked out from the value, and
--   many of those counts are 1-4. Paid occurrences are not published for the same
--   reason. For the whole period the smallest such count is 60 (checked in
--   build_data.py; Add on has none).
-- =============================================================================

SELECT
    p.category,
    COUNT(i.product_id)                                                         AS occurrences,
    CAST(SUM(CASE WHEN NOT t.is_zero_value THEN p.price ELSE 0 END) AS BIGINT)  AS sales_value_incl_tax
FROM products AS p
LEFT JOIN transaction_items AS i
    ON i.product_id = p.product_id
LEFT JOIN transactions AS t
    ON t.receipt_number = i.receipt_number
GROUP BY p.category
ORDER BY p.category;
