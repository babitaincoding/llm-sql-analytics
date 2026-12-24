SELECT
    country,
    COUNT(*) AS total_valid_orders
FROM orders
WHERE is_cancelled = 0
GROUP BY country
ORDER BY total_valid_orders DESC;
