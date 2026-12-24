WITH RECURSIVE calendar(month) AS (
    SELECT MIN(strftime('%Y-%m-01', order_date))
    FROM orders
    WHERE is_cancelled = 0

    UNION ALL

    SELECT date(month, '+1 month')
    FROM calendar
    WHERE month < (
        SELECT MAX(strftime('%Y-%m-01', order_date))
        FROM orders
        WHERE is_cancelled = 0
    )
),
product_month_revenue AS (
    SELECT
        oi.product_id,
        p.product_name,
        strftime('%Y-%m-01', o.order_date) AS month,
        SUM(oi.quantity * oi.unit_price) AS revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    JOIN products p
        ON oi.product_id = p.product_id
    WHERE o.is_cancelled = 0
    GROUP BY
        oi.product_id,
        p.product_name,
        strftime('%Y-%m-01', o.order_date)
),
products_with_sales AS (
    SELECT DISTINCT product_id, product_name
    FROM product_month_revenue
),
complete_monthly_revenue AS (
    SELECT
        p.product_id,
        p.product_name,
        c.month,
        COALESCE(m.revenue, 0) AS revenue
    FROM products_with_sales p
    CROSS JOIN calendar c
    LEFT JOIN product_month_revenue m
        ON m.product_id = p.product_id
       AND m.month = c.month
),
revenue_changes AS (
    SELECT
        product_id,
        product_name,
        month,
        revenue,
        LAG(revenue, 1) OVER (
            PARTITION BY product_id ORDER BY month
        ) AS previous_revenue,
        LAG(revenue, 2) OVER (
            PARTITION BY product_id ORDER BY month
        ) AS revenue_two_months_ago
    FROM complete_monthly_revenue
)
SELECT
    product_id,
    product_name,
    month,
    ROUND(revenue, 2) AS current_revenue,
    ROUND(previous_revenue, 2) AS previous_revenue,
    ROUND(revenue_two_months_ago, 2) AS revenue_two_months_ago
FROM revenue_changes
WHERE revenue < previous_revenue
  AND previous_revenue < revenue_two_months_ago
ORDER BY product_id, month;
