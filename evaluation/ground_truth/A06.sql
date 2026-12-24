SELECT
    o.customer_id,
    ROUND(
        SUM(oi.quantity * oi.unit_price) /
        COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.is_cancelled = 0
  AND o.customer_id IS NOT NULL
GROUP BY o.customer_id
ORDER BY average_order_value DESC
LIMIT 10;
