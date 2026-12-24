SELECT
    r.region_name,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN regions r
    ON o.region_id = r.region_id
WHERE o.is_cancelled = 0
GROUP BY r.region_id, r.region_name
ORDER BY total_revenue DESC;
