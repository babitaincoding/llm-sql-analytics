import pandas as pd
from backend.chart_builder import choose_chart, build_figure

cases = {
    "total revenue": pd.DataFrame({"total_revenue": [614490.92]}),
    "monthly revenue": pd.DataFrame({"month": ["2011-01", "2011-02", "2011-03"], "revenue": [1.0, 2.0, 3.0]}),
    "top products": pd.DataFrame({"product_id": ["A", "B"], "product_name": ["Mug", "Bag"], "revenue": [5.0, 3.0]}),
    "top customers": pd.DataFrame({"customer_id": [17850, 12345], "total_spent": [100.0, 90.0]}),
    "revenue by region": pd.DataFrame({"region_name": ["Europe", "Asia"], "revenue": [9.0, 2.0]}),
    "empty": pd.DataFrame({"x": []}),
    "text only": pd.DataFrame({"country": ["UK", "France"]}),
    "one row many cols": pd.DataFrame({"a": [1], "b": [2]}),
}
for name, df in cases.items():
    kind, label, value = choose_chart(df)
    fig = build_figure(df, kind, label, value)
    print(f"{name:20} -> {kind:6} label={label} value={value} figure={'yes' if fig else 'no'}")