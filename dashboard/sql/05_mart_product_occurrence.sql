-- =============================================================================
-- Mart 05 — Product Occurrence by Outlet  (dashboard/data/mart_product_occurrence.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per outlet × product for the whole period (3 × 94 recorded products = 282 rows).
-- Used by:
--   C6 product occurrence dot plot, C6b product table (follow the outlet filter
--   only), and the number of products recorded per category in C5.
-- Columns:
--   * occurrences = transaction_items rows for the product (each product appears at
--                   most once per receipt, so this is also the number of receipts
--                   containing it); smallest row: 107
-- Notes:
--   Occurrences are not units sold. There is no month column: at
--   month × outlet × product, three rows have fewer than five occurrences, and
--   removing them would be undone by subtraction from the category totals in
--   Mart 04. The two add-ons that are never recorded have no rows.
-- =============================================================================

SELECT
    t.outlet,
    p.product_id,
    p.item_label,
    p.category,
    COUNT(*)        AS occurrences
FROM transaction_items AS i
INNER JOIN transactions AS t
    ON t.receipt_number = i.receipt_number
INNER JOIN products AS p
    ON p.product_id = i.product_id
GROUP BY t.outlet, p.product_id, p.item_label, p.category
ORDER BY t.outlet, p.product_id;
