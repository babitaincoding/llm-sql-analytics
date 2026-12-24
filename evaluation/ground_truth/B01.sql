SELECT COUNT(*) AS total_valid_orders
FROM orders 
WHERE is_cancelled = 0;