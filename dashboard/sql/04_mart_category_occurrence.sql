-- =============================================================================
-- Mart 04 — Category Occurrence by Outlet and Month  (dashboard/data/mart_category_occurrence.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per month × outlet × category (9 × 3 × 6 = 162 rows).
-- Used by:
--   C5 category occurrence share (follows the month and outlet filters).
-- Columns:
--   * occurrences               = transaction_items rows for products in the category
--   * category_catalog_products = products listed in the category in the catalog,
--                                 including the two add-ons that are never recorded
--                                 (same definition as sql/12_category_occurrence.sql)
-- Notes:
--   Occurrences are not units sold. Product detail is in Mart 05 at outlet level:
--   at month × outlet × product, some products have fewer than five occurrences.
-- =============================================================================

WITH catalog AS (
    SELECT category, COUNT(*) AS category_catalog_products
    FROM products
    GROUP BY category
)

SELECT
    STRFTIME(t.transaction_date, '%Y-%m')   AS month,
    t.outlet,
    p.category,
    c.category_catalog_products,
    COUNT(*)                                AS occurrences
FROM transaction_items AS i
INNER JOIN transactions AS t
    ON t.receipt_number = i.receipt_number
INNER JOIN products AS p
    ON p.product_id = i.product_id
INNER JOIN catalog AS c
    ON c.category = p.category
GROUP BY STRFTIME(t.transaction_date, '%Y-%m'), t.outlet, p.category, c.category_catalog_products
ORDER BY month, t.outlet, p.category;
