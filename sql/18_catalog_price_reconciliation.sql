-- =============================================================================
-- Query 18 — Catalog-Price Reconciliation per Receipt
-- -----------------------------------------------------------------------------
-- Business question:
--   Does the recorded total of every receipt equal the sum of its items' catalog
--   prices, so that sales value can be reconstructed per product?
-- Metric definitions:
--   * Catalog value   = sum of the catalog prices of the items on a receipt
--   * Match           = catalog value equals total_amount exactly (whole rupiah)
--   * Abs. difference = |total_amount - catalog value|, per receipt
-- Notes:
--   * Every receipt is compared on its own; an aggregate match alone could hide
--     differences that cancel out.
--   * Zero-value transactions are shown separately. Their catalog value is NOT
--     sales: nothing was recorded as paid, and the source does not explain why.
--   * LEFT JOINs keep a receipt even if an item had no catalog price; such items
--     are counted in items_without_price (expected 0).
-- =============================================================================

WITH receipts AS (
    SELECT
        t.receipt_number,
        t.is_zero_value,
        t.total_amount,
        COALESCE(SUM(p.price), 0)                         AS catalog_value,
        SUM(CASE WHEN p.price IS NULL THEN 1 ELSE 0 END)  AS items_without_price
    FROM transactions AS t
    LEFT JOIN transaction_items AS i
        ON i.receipt_number = t.receipt_number
    LEFT JOIN products AS p
        ON p.product_id = i.product_id
    GROUP BY t.receipt_number, t.is_zero_value, t.total_amount
)

SELECT
    CASE WHEN is_zero_value THEN 'Zero-value' ELSE 'Paid' END                       AS transaction_group,
    COUNT(*)                                                                        AS transactions,
    CAST(SUM(CASE WHEN total_amount = catalog_value THEN 1 ELSE 0 END) AS BIGINT)   AS catalog_price_matches,
    CAST(SUM(CASE WHEN total_amount <> catalog_value THEN 1 ELSE 0 END) AS BIGINT)  AS mismatches,
    CAST(SUM(items_without_price) AS BIGINT)                                        AS items_without_price,
    CAST(SUM(total_amount) AS BIGINT)                                               AS recorded_sales_incl_tax,
    CAST(SUM(catalog_value) AS BIGINT)                                              AS catalog_value_incl_tax,
    CAST(SUM(ABS(total_amount - catalog_value)) AS BIGINT)                          AS total_abs_difference,
    CAST(MAX(ABS(total_amount - catalog_value)) AS BIGINT)                          AS max_abs_difference
FROM receipts
GROUP BY is_zero_value
ORDER BY transaction_group;
