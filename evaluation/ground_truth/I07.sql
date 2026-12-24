WITH monthly_orders AS (
    SELECT
        strftime('%Y-%m', order_date) AS month,
        COUNT(*) AS total_orders
    FROM orders
    WHERE is_cancelled = 0
    GROUP BY strftime('%Y-%m', order_date)
)
SELECT
    month,
    total_orders,
    CASE
        WHEN total_orders = (SELECT MAX(total_orders) FROM monthly_orders)
            THEN 'Highest'
        WHEN total_orders = (SELECT MIN(total_orders) FROM monthly_orders)
            THEN 'Lowest'
    END AS performance
FROM monthly_orders
WHERE total_orders = (SELECT MAX(total_orders) FROM monthly_orders)
   OR total_orders = (SELECT MIN(total_orders) FROM monthly_orders)
ORDER BY month;
