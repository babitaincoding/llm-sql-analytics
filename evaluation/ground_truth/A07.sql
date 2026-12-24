WITH customer_order_summary AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS order_count,
        SUM(oi.quantity * oi.unit_price) AS total_revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.is_cancelled = 0
      AND o.customer_id IS NOT NULL
    GROUP BY o.customer_id
),
customer_categories AS (
    SELECT
        customer_id,
        order_count,
        total_revenue,
        CASE
            WHEN order_count > 1 THEN 'Repeat'
            ELSE 'One-time'
        END AS customer_type
    FROM customer_order_summary
)
SELECT
    customer_type,
    COUNT(*) AS customer_count,
    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(*) FROM customer_categories),
        2
    ) AS customer_percentage,
    ROUND(SUM(total_revenue), 2) AS total_revenue,
    ROUND(AVG(total_revenue), 2) AS average_customer_revenue
FROM customer_categories
GROUP BY customer_type
ORDER BY customer_type;
