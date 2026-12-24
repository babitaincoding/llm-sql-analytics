SELECT COUNT(*) AS total_cancelled_orders
FROM orders 
WHERE is_cancelled = 1;