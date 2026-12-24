
import sqlglot
from sqlglot import exp


# Only these tables are allowed to be accessed.
ALLOWED_TABLES = {
    "regions",
    "customers",
    "products",
    "orders",
    "order_items"
}

# Maximum number of rows returned.
MAX_ROWS = 500


def validate_sql(sql: str) -> dict:
    """
    Validates Gemini-generated SQL before execution.

    Returns:
        {"status": "ok", "sql": validated_sql}
        {"status": "error", "message": error_message}
    """

    if not isinstance(sql, str) or not sql.strip():
        return {
            "status": "error",
            "message": "SQL query cannot be empty."
        }

    try:
        # Parse the SQL and ensure there is only one statement.
        statements = sqlglot.parse(sql, read="sqlite")

        if len(statements) != 1 or statements[0] is None:
            return {
                "status": "error",
                "message": "Only one SQL statement is allowed."
            }

        parsed = statements[0]

        # Only SELECT queries are permitted.
        if not isinstance(parsed, exp.Select):
            return {
                "status": "error",
                "message": "Only SELECT queries are allowed."
            }

        # Check all referenced tables.
        for table in parsed.find_all(exp.Table):
            table_name = table.name.lower()

            if table_name not in ALLOWED_TABLES:
                return {
                    "status": "error",
                    "message": f"Access to table '{table_name}' is not allowed."
                }

            # Disallow database/schema-qualified table references.
            if table.db or table.catalog:
                return {
                    "status": "error",
                    "message": "Qualified table references are not allowed."
                }

        # Apply a maximum result limit.
        limit = parsed.args.get("limit")

        if limit is None:
            parsed = parsed.limit(MAX_ROWS)

        else:
            limit_value = limit.expression

            if not isinstance(limit_value, exp.Literal) or limit_value.is_string:
                return {
                    "status": "error",
                    "message": "LIMIT must be a numeric literal."
                }

            try:
                requested_limit = int(limit_value.this)
            except (ValueError, TypeError):
                return {
                    "status": "error",
                    "message": "Invalid LIMIT value."
                }

            if requested_limit <= 0:
                return {
                    "status": "error",
                    "message": "LIMIT must be greater than zero."
                }

            if requested_limit > MAX_ROWS:
                parsed = parsed.limit(MAX_ROWS)

        validated_sql = parsed.sql(dialect="sqlite")

        return {
            "status": "ok",
            "sql": validated_sql
        }

    except sqlglot.errors.ParseError:
        return {
            "status": "error",
            "message": "Invalid SQL syntax."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"SQL validation failed: {str(e)}"
        }
