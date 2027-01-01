-- =============================================================================
-- Query 13 — Category Pairs on Two-Item Receipts (Self-Join)
-- -----------------------------------------------------------------------------
-- Business question:
--   Which category combinations appear together on two-item receipts?
-- Metric definitions:
--   * Pair = the categories of item_position 1 and item_position 2 of the same receipt
--   * Canonical order: LEAST(category) + GREATEST(category), so "Tea + Coffee" and
--     "Coffee + Tea" count as the same pair
--   * Pair share (%) = receipts with the pair / all two-item receipts
-- Notes:
--   Joining position 1 to position 2 of the same receipt gives exactly one pair per
--   two-item receipt and none for one-item receipts. This relies on receipts holding
--   at most two items, a limit validated in Notebook 01; if receipts could hold three
--   or more items, the join would need to be redesigned. Pair counts are descriptive:
--   Notebook 03 found them close to what random pairing would produce, so a frequent
--   pair is not evidence of product affinity.
-- =============================================================================

WITH receipt_pairs AS (
    SELECT
        first_item.receipt_number,
        LEAST(first_product.category, second_product.category)    AS category_a,
        GREATEST(first_product.category, second_product.category) AS category_b
    FROM transaction_items AS first_item
    INNER JOIN transaction_items AS second_item
        ON  second_item.receipt_number = first_item.receipt_number
        AND first_item.item_position  = 1
        AND second_item.item_position = 2
    INNER JOIN products AS first_product
        ON first_product.product_id = first_item.product_id
    INNER JOIN products AS second_product
        ON second_product.product_id = second_item.product_id
)

SELECT
    category_a || ' + ' || category_b                          AS category_pair,
    COUNT(*)                                                   AS receipts,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)         AS pair_share_pct
FROM receipt_pairs
GROUP BY category_a, category_b
ORDER BY receipts DESC, category_pair;
