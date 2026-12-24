SELECT
    p.product_id,
    p.product_name,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
JOIN products p
    ON oi.product_id = p.product_id
WHERE o.is_cancelled = 0
GROUP BY p.product_id, p.product_name
ORDER BY total_revenue DESC
LIMIT 10;
