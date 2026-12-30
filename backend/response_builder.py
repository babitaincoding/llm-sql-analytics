import pandas as pd

from backend.chart_builder import choose_chart, build_figure
from backend.query_service import process_question

MAX_ROWS = 500
MONEY_WORDS = ("revenue", "spent", "spend", "sales", "value", "price", "amount")


def _format_number(value, column):
    """Formats a single result, e.g. 614490.92 -> £614,490.92 for money columns."""
    if isinstance(value, float) and not float(value).is_integer():
        text = f"{value:,.2f}"
    else:
        text = f"{int(value):,}"
    if any(w in column.lower() for w in MONEY_WORDS):
        return "£" + text
    return text


def prepare_response(question):
    """Runs the whole pipeline and returns everything the interface needs.

    Keys: status ('ok', 'cannot_answer', 'empty', 'error'), message, sql,
    table (DataFrame or None), kind ('number', 'line', 'bar', 'none'),
    figure (Plotly figure or None), number (text or None), row_count, note.
    """
    result = process_question(question)
    out = {"status": None, "message": None, "sql": None, "table": None,
           "kind": "none", "figure": None, "number": None, "row_count": 0, "note": None}

    status = result.get("status")

    if status == "cannot_answer":
        reason = result.get("message", "").replace("CANNOT_ANSWER:", "").strip()
        reason = reason[:1].upper() + reason[1:]
        out.update(status="cannot_answer",
                   message=f"I can't answer that from this sales data. {reason}")
        return out

    if status != "ok":
        out["sql"] = result.get("sql") or result.get("generated_sql")
        stage = result.get("stage")
        if stage == "validation":
            text = "The query was blocked by the safety check, so it was not run."
        elif stage == "execution":
            text = "The query could not be run on the database."
        else:
            text = "Something went wrong while creating the query. Please try again."
        out.update(status="error", message=f"{text} ({result.get('message', 'no details')})")
        return out

    df = result.get("data")
    out["sql"] = result.get("sql")

    if df is None or df.empty:
        out.update(status="empty",
                   message="The query ran, but no rows matched. Try a different date range or filter.")
        return out

    kind, label, value = choose_chart(df)
    out.update(status="ok", table=df, kind=kind, row_count=len(df))
    if kind == "number":
        out["number"] = _format_number(df.iloc[0, 0], df.columns[0])
    else:
        out["figure"] = build_figure(df, kind, label, value)
    if len(df) >= MAX_ROWS:
        out["note"] = f"Showing the first {MAX_ROWS} rows only."
    return out