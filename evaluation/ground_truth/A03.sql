WITH product_country_revenue AS (
    SELECT
        o.country,
        p.product_id,
        p.product_name,
        SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    JOIN products p
        ON oi.product_id = p.product_id
    WHERE o.is_cancelled = 0
    GROUP BY o.country, p.product_id, p.product_name
),
ranked_products AS (
    SELECT
        country,
        product_id,
        product_name,
        revenue,
        DENSE_RANK() OVER (
            PARTITION BY country
            ORDER BY revenue DESC
        ) AS product_rank
    FROM product_country_revenue
)
SELECT
    country,
    product_id,
    product_name,
    ROUND(revenue, 2) AS revenue,
    product_rank
FROM ranked_products
WHERE product_rank <= 3
ORDER BY country, product_rank;
