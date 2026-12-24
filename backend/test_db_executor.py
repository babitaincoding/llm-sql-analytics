
from backend.db_executor import execute_sql


test_cases = [
    (
        "Basic SELECT",
        "SELECT * FROM orders LIMIT 5"
    ),
    (
        "Revenue calculation",
        """
        SELECT ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.is_cancelled = 0
        """
    ),
    (
        "Grouped results",
        """
        SELECT country, COUNT(*) AS total_orders
        FROM orders
        WHERE is_cancelled = 0
        GROUP BY country
        ORDER BY total_orders DESC
        LIMIT 5
        """
    ),
    (
        "Unsafe DELETE",
        "DELETE FROM orders"
    ),
    (
        "Unauthorized table",
        "SELECT * FROM employees"
    )
]


for name, query in test_cases:
    print(f"\n{'=' * 50}")
    print(f"Test: {name}")

    result = execute_sql(query)

    print(f"Status: {result['status']}")

    if result["status"] == "ok":
        print(f"Executed SQL: {result['sql']}")
        print("Results:")
        print(result["data"].to_string(index=False))
    else:
        print(f"Error: {result['message']}")
