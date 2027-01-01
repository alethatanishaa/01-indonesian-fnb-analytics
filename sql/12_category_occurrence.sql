-- =============================================================================
-- Query 12 — Category Occurrence per Product Sold
-- -----------------------------------------------------------------------------
-- Business question:
--   How often does each category appear, and is a large category large because
--   each product is popular or because it offers many products?
-- Metric definitions:
--   * Category occurrences = transaction_items rows for products in the category
--   * Occurrence share (%) = category occurrences / all item occurrences
--   * Average occurrences per product recorded = occurrences / products with at least one occurrence
-- Notes:
--   Occurrences are not units sold. Catalog product counts include the two
--   add-ons that are never recorded (Query 03).
-- =============================================================================

WITH catalog AS (
    SELECT category, COUNT(*) AS catalog_products
    FROM products
    GROUP BY category
),

recorded AS (
    SELECT
        p.category,
        COUNT(*)                     AS occurrences,
        COUNT(DISTINCT i.product_id) AS products_recorded
    FROM transaction_items AS i
    INNER JOIN products AS p
        ON p.product_id = i.product_id
    GROUP BY p.category
)

SELECT
    r.category,
    r.occurrences,
    ROUND(100.0 * r.occurrences / SUM(r.occurrences) OVER (), 2)   AS occurrence_share_pct,
    c.catalog_products,
    r.products_recorded,
    ROUND(1.0 * r.occurrences / r.products_recorded, 1)             AS avg_occurrences_per_product_recorded
FROM recorded AS r
INNER JOIN catalog AS c
    ON c.category = r.category
ORDER BY r.occurrences DESC, r.category;
