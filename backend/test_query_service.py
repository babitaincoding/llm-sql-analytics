from backend.query_service import process_question


questions = [

    "What was the total revenue in December 2011?",
    
]

for question in questions:
    print("\n" + "=" * 60)
    print("QUESTION:", question)

    result = process_question(question)

    print("STATUS:", result["status"])

    if result["status"] == "ok":
        print("GENERATED SQL:")
        print(result["sql"])

        print("\nRESULT:")
        print(result["data"].to_string(index=False))

        print("\nROWS RETURNED:", result["row_count"])

    else:
        print("MESSAGE:", result["message"])