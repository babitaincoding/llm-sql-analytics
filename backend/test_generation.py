from backend.llm_handler import generate_sql

questions = [
    "Show me the top 5 products by revenue.",
    "What was the total revenue in December 2011?",
    "Which country generated the highest revenue?",
    "Show revenue for each region.",
    "Who are the top 10 customers by spending?",
    "What is our profit margin?",
    "Delete all cancelled orders.",
]

for q in questions:
    print("QUESTION:", q)
    print(generate_sql(q))
    print("-" * 60)