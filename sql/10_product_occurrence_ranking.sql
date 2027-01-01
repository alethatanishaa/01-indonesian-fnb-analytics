-- =============================================================================
-- Query 10 — Most and Least Frequently Recorded Products
-- -----------------------------------------------------------------------------
-- Business question:
--   Which products appear on the most and the fewest receipts, and what share of
--   all item occurrences do they represent?
-- Metric definitions:
--   * Product occurrence frequency = number of transaction_items rows for the product.
--     No product repeats on a receipt, so this equals the number of receipts
--     containing the product (shown as a check column).
--   * Occurrence share (%) = product occurrences / all item occurrences
-- Notes:
--   Occurrence frequency is NOT units sold: the data has no item quantities.
--   Ties are kept (RANK), so a list can contain more than 10 products.
--   Products never recorded are covered in Query 03.
-- =============================================================================

WITH occurrences AS (
    SELECT
        p.item_label,
        p.category,
        COUNT(*)                         AS occurrences,
        COUNT(DISTINCT i.receipt_number) AS receipts_containing
    FROM transaction_items AS i
    INNER JOIN products AS p
        ON p.product_id = i.product_id
    GROUP BY p.item_label, p.category
),

ranked AS (
    SELECT
        *,
        ROUND(100.0 * occurrences / SUM(occurrences) OVER (), 3) AS occurrence_share_pct,
        RANK() OVER (ORDER BY occurrences DESC)                  AS rank_most,
        RANK() OVER (ORDER BY occurrences ASC)                   AS rank_least
    FROM occurrences
)

SELECT
    CASE WHEN rank_most <= 10 THEN 'Top 10' ELSE 'Bottom 10' END AS list_name,
    rank_most,
    item_label,
    category,
    occurrences,
    receipts_containing,
    occurrence_share_pct
FROM ranked
WHERE rank_most <= 10
   OR rank_least <= 10
ORDER BY rank_most, item_label;
