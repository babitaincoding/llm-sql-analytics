SELECT
    o.country,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.is_cancelled = 0
GROUP BY o.country
ORDER BY total_revenue DESC
LIMIT 10;
