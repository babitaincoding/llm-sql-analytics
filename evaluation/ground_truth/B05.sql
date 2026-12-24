SELECT
    COUNT(DISTINCT customer_id) AS unique_customers
FROM orders
WHERE is_cancelled = 0
  AND customer_id IS NOT NULL;
