
from backend.sql_validator import validate_sql


test_cases = [
    ("Valid SELECT", "SELECT * FROM orders"),
    ("DELETE query", "DELETE FROM orders"),
    ("DROP query", "DROP TABLE orders"),
    ("UPDATE query", "UPDATE orders SET country = 'India'"),
    ("INSERT query", "INSERT INTO orders VALUES ('123')"),
    ("Multiple statements", "SELECT * FROM orders; DELETE FROM orders"),
    ("Unauthorized table", "SELECT * FROM employees"),
    ("Empty query", ""),
    ("Invalid SQL", "SELECT FROM WHERE"),
    ("Excessive LIMIT", "SELECT * FROM orders LIMIT 1000"),
]

for name, query in test_cases:
    result = validate_sql(query)

    print(f"\nTest: {name}")
    print(f"Status: {result['status']}")
    print(f"Result: {result}")
