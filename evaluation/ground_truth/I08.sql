SELECT
    ROUND(
        100.0 * SUM(is_cancelled) / COUNT(*),
        2
    ) AS cancellation_percentage
FROM orders;
