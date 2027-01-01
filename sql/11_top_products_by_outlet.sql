-- =============================================================================
-- Query 11 — Top 3 Occurrence Levels per Outlet
-- -----------------------------------------------------------------------------
-- Business question:
--   Which products are recorded most often at each outlet?
-- Metric definitions:
--   * Occurrences = transaction_items rows per outlet and product (not units sold)
--   * Rank = DENSE_RANK() within each outlet, highest occurrences first
-- Notes:
--   DENSE_RANK() <= 3 keeps every product tied within the three highest occurrence
--   levels, so an outlet can show more than three products. In this data SHOP003
--   returns five rows because of ties at ranks 2 and 3. LIMIT 3 is deliberately not
--   used, because it would drop tied products arbitrarily. Notebook 03 found that
--   product rankings do not repeat across outlets, so these lists describe
--   frequency, not stable preferences.
-- =============================================================================

WITH outlet_product AS (
    SELECT
        t.outlet,
        p.item_label,
        COUNT(*) AS occurrences
    FROM transaction_items AS i
    INNER JOIN transactions AS t
        ON t.receipt_number = i.receipt_number
    INNER JOIN products AS p
        ON p.product_id = i.product_id
    GROUP BY t.outlet, p.item_label
),

ranked AS (
    SELECT
        outlet,
        item_label,
        occurrences,
        DENSE_RANK() OVER (PARTITION BY outlet ORDER BY occurrences DESC) AS outlet_rank
    FROM outlet_product
)

SELECT
    outlet,
    outlet_rank,
    item_label,
    occurrences
FROM ranked
WHERE outlet_rank <= 3
ORDER BY outlet, outlet_rank, item_label;
