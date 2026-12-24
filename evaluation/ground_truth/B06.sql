SELECT
    COUNT(DISTINCT oi.product_id) AS distinct_products_sold
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.is_cancelled = 0;
