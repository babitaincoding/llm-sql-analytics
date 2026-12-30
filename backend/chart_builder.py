import pandas as pd
import plotly.express as px

MAX_CHART_ROWS = 50          # more rows than this: show the table only
TIME_WORDS = ("month", "date", "year", "week", "day")


def _is_id(col):
    c = col.lower()
    return c == "id" or c.endswith("_id")


def _is_time(df, col):
    if any(w in col.lower() for w in TIME_WORDS):
        return True
    sample = df[col].astype(str).head(5)
    return bool(sample.str.match(r"^\d{4}-\d{2}").all())


def choose_chart(df):
    """Looks at the shape of the result and returns (kind, label_col, value_col).
    kind is one of: 'none', 'number', 'line', 'bar'."""
    if df is None or df.empty:
        return "none", None, None

    # numeric columns that are real measures (IDs are numbers but not measures)
    values = [c for c in df.columns
              if pd.api.types.is_numeric_dtype(df[c]) and not _is_id(c)]
    labels = [c for c in df.columns if c not in values]

    if not values:
        return "none", None, None

    # one cell: show it as a big number
    if df.shape == (1, 1):
        return "number", None, values[0]

    if not labels or len(df) < 2:
        return "none", None, None

    # prefer a readable label (product_name) over an ID (product_id)
    label = next((c for c in labels if not _is_id(c)), labels[0])
    value = values[0]

    if _is_time(df, label):
        return "line", label, value
    if len(df) > MAX_CHART_ROWS:
        return "none", None, None
    return "bar", label, value


def build_figure(df, kind, label, value):
    """Builds the Plotly figure for the chosen chart type (None for number or none)."""
    if kind not in ("line", "bar"):
        return None

    data = df.copy()
    data[label] = data[label].astype(str)       # so customer IDs are not drawn as numbers

    if kind == "line":
        fig = px.line(data, x=label, y=value, markers=True)
    else:
        # horizontal bars read better, and show the biggest at the top
        data = data.sort_values(value, ascending=True)
        fig = px.bar(data, x=value, y=label, orientation="h")
        fig.update_yaxes(type="category")

    fig.update_layout(margin=dict(l=10, r=10, t=30, b=10))
    return fig