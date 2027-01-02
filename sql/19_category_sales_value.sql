-- =============================================================================
-- Query 19 — Reconstructed Sales Value by Category
-- -----------------------------------------------------------------------------
-- Business question:
--   Which categories contribute more, or less, to sales value than their share of
--   item occurrences suggests?
-- Metric definitions:
--   * Occurrences            = transaction_items rows, all transactions (as in Query 12)
--   * Reconstructed sales value (catalog-price-based, incl. tax)
--                            = sum of catalog price over items on PAID transactions
--   * Occurrence share (%)   = category occurrences / all occurrences
--   * Sales value share (%)  = category sales value / total sales value
--   * Share difference (pp)  = sales value share - occurrence share
-- Notes:
--   * The source records no amount per item. The reconstruction is supported by
--     Query 18: catalog prices add up to the recorded total on every paid receipt.
--   * Items on zero-value transactions count as occurrences but add no sales value.
--   * Catalog prices include the 11% tax. Sales value is not profit: there is no cost data.
--   * Categories come from the catalog, so a category with no sales would show 0.
-- =============================================================================

WITH category_totals AS (
    SELECT
        p.category,
        COUNT(i.product_id)                                         AS occurrences,
        SUM(CASE WHEN NOT t.is_zero_value THEN p.price ELSE 0 END)  AS sales_value
    FROM products AS p
    LEFT JOIN transaction_items AS i
        ON i.product_id = p.product_id
    LEFT JOIN transactions AS t
        ON t.receipt_number = i.receipt_number
    GROUP BY p.category
),

shares AS (
    SELECT
        *,
        100.0 * occurrences / SUM(occurrences) OVER ()  AS occurrence_share,
        100.0 * sales_value / SUM(sales_value) OVER ()  AS sales_value_share
    FROM category_totals
)

SELECT
    category,
    occurrences,
    ROUND(occurrence_share, 2)                      AS occurrence_share_pct,
    CAST(sales_value AS BIGINT)                     AS reconstructed_sales_value_incl_tax,
    ROUND(sales_value_share, 2)                     AS sales_value_share_pct,
    ROUND(sales_value_share - occurrence_share, 2)  AS share_difference_pp
FROM shares
ORDER BY sales_value DESC, category;
