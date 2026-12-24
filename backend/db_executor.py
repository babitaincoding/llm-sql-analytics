
import sqlite3
import time
from pathlib import Path

import pandas as pd

from backend.sql_validator import validate_sql, MAX_ROWS


# Locate the database relative to the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "sales.db"

QUERY_TIMEOUT_SECONDS = 5


def execute_sql(sql: str) -> dict:
    """
    Validates and safely executes SQL against the SQLite database.

    Returns:
        {
            "status": "ok",
            "data": pandas DataFrame,
            "sql": validated SQL
        }

        or

        {
            "status": "error",
            "message": error description
        }
    """

    # Step 1: Validate SQL before execution.
    validation = validate_sql(sql)

    if validation["status"] != "ok":
        return validation

    validated_sql = validation["sql"]

    # Step 2: Check whether the database exists.
    if not DB_PATH.exists():
        return {
            "status": "error",
            "message": f"Database not found: {DB_PATH}"
        }

    connection = None

    try:
        # Step 3: Open SQLite in read-only mode.
        database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"

        connection = sqlite3.connect(
            database_uri,
            uri=True,
            timeout=5
        )

        # Additional protection against write operations.
        connection.execute("PRAGMA query_only = ON")

        # Step 4: Set a query execution time limit.
        start_time = time.monotonic()

        def timeout_handler():
            elapsed = time.monotonic() - start_time
            return int(elapsed > QUERY_TIMEOUT_SECONDS)

        connection.set_progress_handler(timeout_handler, 1000)

        # Step 5: Execute the validated query.
        cursor = connection.execute(validated_sql)

        # Step 6: Fetch at most 500 rows.
        rows = cursor.fetchmany(MAX_ROWS)

        columns = [
            description[0]
            for description in cursor.description
        ]

        dataframe = pd.DataFrame(rows, columns=columns)

        return {
            "status": "ok",
            "data": dataframe,
            "sql": validated_sql
        }

    except sqlite3.Error as e:
        return {
            "status": "error",
            "message": f"Database execution failed: {str(e)}"
        }

    finally:
        if connection is not None:
            connection.close()
