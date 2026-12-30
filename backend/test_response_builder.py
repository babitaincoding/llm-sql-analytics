from backend.response_builder import prepare_response

questions = [
    "What is the total revenue?",
    "Show revenue for each region.",
    "Show monthly revenue in 2011.",
    "Who are the top 10 customers by spending?",
    "What is our profit margin?",
    "Delete all cancelled orders.",
    "How many orders were placed in 1999?",
]

for q in questions:
    r = prepare_response(q)
    print("QUESTION:", q)
    print("  status:", r["status"], "| kind:", r["kind"], "| rows:", r["row_count"])
    if r["number"]:
        print("  number:", r["number"])
    if r["message"]:
        print("  message:", r["message"])
    print("  sql:", r["sql"])
    print("-" * 60)