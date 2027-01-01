-- =============================================================================
-- Mart 07 — Category Pairs on Two-Item Receipts  (dashboard/data/mart_category_pairs.csv)
-- -----------------------------------------------------------------------------
-- Grain:
--   One row per canonical category pair for the whole period, all outlets (21 rows).
-- Used by:
--   C8 top category pairs (follows neither the outlet nor the month filter).
-- Columns:
--   * category_a, category_b = the pair in canonical order (LEAST / GREATEST), as in
--                              sql/13_category_pairs.sql
--   * receipts               = two-item receipts containing the pair (smallest: 12)
-- Notes:
--   The grain has no outlet or month: at outlet × month × pair, and even at
--   outlet × pair, rare pairs appear on a single receipt. Pair counts are
--   co-occurrence counts, not evidence of product affinity (Notebook 03 found
--   them close to random pairing). Relies on receipts holding at most two items.
-- =============================================================================

WITH receipt_pairs AS (
    SELECT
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
    category_a,
    category_b,
    category_a || ' + ' || category_b   AS category_pair,
    COUNT(*)                            AS receipts
FROM receipt_pairs
GROUP BY category_a, category_b
ORDER BY receipts DESC, category_pair;
