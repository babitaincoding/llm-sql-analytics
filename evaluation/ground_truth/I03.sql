SELECT
    o.customer_id,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spending
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.is_cancelled = 0
  AND o.customer_id IS NOT NULL
GROUP BY o.customer_id
ORDER BY total_spending DESC
LIMIT 10;
