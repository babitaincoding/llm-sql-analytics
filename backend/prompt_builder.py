import os
import re
import sqlite3

BASE = os.path.join(os.path.dirname(__file__), "..", "database")
DB_PATH = os.path.join(BASE, "sales.db")
SQL_PATH = os.path.join(BASE, "create_tables.sql")

RULES = """
You are an expert SQLite analyst for an online retail company.
Convert the user's question into ONE SQLite SELECT query.

Business rules:
- Revenue = quantity * unit_price, from the order_items table. Amounts are in pounds (GBP).
- For revenue and sales questions, only include orders with is_cancelled = 0.
- Orders with is_cancelled = 1 are cancellations/returns. Use them only when asked about cancellations or returns.
- order_date is TEXT like '2011-03-09 17:02:00'. Use strftime() to get years and months.
- The data covers 2010-12-01 to 2011-12-09. December 2011 is incomplete. There is no 'today' or 'last month' in this data.
- About 25% of orders have a NULL customer_id. Customer rankings only cover known customers.
- The orders table has its own country and region_id, so use orders (not customers) for revenue by country or region.
- Regions are a grouping of countries made for this project.
- There is NO cost, profit, margin, product category, or employee data.

Output rules:
- Return ONLY the SQL. No explanation, no markdown, no code fences.
- Use only the tables and columns in the schema below.
- Write only SELECT statements.
- If the question cannot be answered from this data, reply exactly:
  CANNOT_ANSWER: <short reason>
"""

FEW_SHOTS = [
    {
        "question": "What is the total revenue?",
        "sql": "SELECT ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue "
               "FROM order_items oi JOIN orders o ON oi.order_id = o.order_id "
               "WHERE o.is_cancelled = 0;",
    },
    {
        "question": "Which 5 countries have the most orders?",
        "sql": "SELECT country, COUNT(*) AS order_count FROM orders "
               "WHERE is_cancelled = 0 GROUP BY country ORDER BY order_count DESC LIMIT 5;",
    },
    {
        "question": "What is the monthly revenue in 2011?",
        "sql": "SELECT strftime('%Y-%m', o.order_date) AS month, "
               "ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue "
               "FROM order_items oi JOIN orders o ON oi.order_id = o.order_id "
               "WHERE o.is_cancelled = 0 AND strftime('%Y', o.order_date) = '2011' "
               "GROUP BY month ORDER BY month;",
    },
    {
        "question": "What is our profit margin?",
        "sql": "CANNOT_ANSWER: the data has no cost or profit information.",
    },
]


def get_schema():
    """Reads the table definitions from the database, or from create_tables.sql if there is no database yet."""
    if os.path.exists(DB_PATH):
        con = sqlite3.connect(DB_PATH)
        rows = con.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
        con.close()
        if rows:
            return "\n\n".join(r[0] for r in rows)

    if os.path.exists(SQL_PATH):
        with open(SQL_PATH) as f:
            text = f.read()
        statements = re.findall(r"CREATE TABLE.*?;", text, flags=re.IGNORECASE | re.DOTALL)
        if statements:
            return "\n\n".join(statements)

    raise FileNotFoundError("No tables found in the database, and no CREATE TABLE in create_tables.sql.")


def build_system_prompt():
    examples = "\n\n".join(
        f"Question: {e['question']}\nSQL: {e['sql']}" for e in FEW_SHOTS
    )
    return f"{RULES}\nDatabase schema:\n{get_schema()}\n\nExamples:\n{examples}"


if __name__ == "__main__":
    print(build_system_prompt())