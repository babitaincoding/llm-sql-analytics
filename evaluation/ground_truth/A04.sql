WITH country_revenue AS (
    SELECT
        o.country,
        SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.is_cancelled = 0
    GROUP BY o.country
)
SELECT
    country,
    ROUND(revenue, 2) AS country_revenue,
    ROUND(
        100.0 * revenue / (SELECT SUM(revenue) FROM country_revenue),
        2
    ) AS revenue_percentage
FROM country_revenue
ORDER BY revenue DESC;
