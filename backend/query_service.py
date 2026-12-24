from backend.llm_handler import generate_sql
from backend.sql_validator import validate_sql
from backend.db_executor import execute_sql


def process_question(question: str) -> dict:
    """
    Processes a natural-language question:
    1. Generates SQL using Gemini.
    2. Validates the generated SQL.
    3. Executes the validated SQL on SQLite.
    4. Returns the SQL and query results.
    """

    # Step 1: Generate SQL
    generation_result = generate_sql(question)

    if generation_result["status"] != "ok":
        return generation_result

    generated_sql = generation_result["sql"]

    # Step 2: Validate SQL
    validation_result = validate_sql(generated_sql)

    if validation_result["status"] != "ok":
        return {
            "status": "error",
            "stage": "validation",
            "message": validation_result["message"],
            "generated_sql": generated_sql,
        }

    validated_sql = validation_result["sql"]

    # Step 3: Execute SQL
    execution_result = execute_sql(validated_sql)

    if execution_result["status"] != "ok":
        return {
            "status": "error",
            "stage": "execution",
            "message": execution_result["message"],
            "sql": validated_sql,
        }

    # Step 4: Return final result
    return {
        "status": "ok",
        "sql": validated_sql,
        "data": execution_result["data"],
        "row_count": len(execution_result["data"]),
    }