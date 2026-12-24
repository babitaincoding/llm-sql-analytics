SELECT
    SUM(oi.quantity) AS total_quantity_sold
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.is_cancelled = 0;