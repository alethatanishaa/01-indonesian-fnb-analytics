-- =============================================================================
-- Query 03 — Product Matching and Catalog Coverage
-- -----------------------------------------------------------------------------
-- Business question:
--   Does every recorded item match a catalog product, and which catalog products
--   never appear on a receipt?
-- Metric definitions:
--   * unmatched item rows: items with no catalog product (LEFT JOIN anti-join)
--   * label mismatches: items whose recorded label differs from the catalog label
--   * never recorded: catalog products with no item rows (NOT EXISTS)
-- Notes:
--   "Never recorded" does not mean "never sold": the source may not record every item.
-- =============================================================================

WITH unmatched_items AS (
    SELECT COUNT(*) AS n
    FROM transaction_items AS i
    LEFT JOIN products AS p
        ON p.product_id = i.product_id
    WHERE p.product_id IS NULL
),

label_mismatches AS (
    SELECT COUNT(*) AS n
    FROM transaction_items AS i
    INNER JOIN products AS p
        ON p.product_id = i.product_id
    WHERE i.item_label <> p.item_label
),

never_recorded AS (
    SELECT p.item_label
    FROM products AS p
    WHERE NOT EXISTS (
        SELECT 1
        FROM transaction_items AS i
        WHERE i.product_id = p.product_id
    )
)

SELECT 1 AS check_id,
       'item rows without a catalog product' AS check_name,
       n AS value,
       NULL AS detail
FROM unmatched_items

UNION ALL
SELECT 2, 'item labels differing from the catalog label', n, NULL
FROM label_mismatches

UNION ALL
SELECT 3, 'catalog products never recorded',
       COUNT(*),
       STRING_AGG(item_label, ', ' ORDER BY item_label)
FROM never_recorded

ORDER BY check_id;
