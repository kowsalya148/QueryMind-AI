import json

from app.query_engine.pipeline import process_question


questions = [
    "How many employees are in each department?",
    "What is the average salary of employees?",
    "Show all IT department employees.",
    "Which department is the best?",
    "Delete all employee records."
]


for question in questions:

    print("\n" + "=" * 60)

    print("Question:", question)

    try:

        result = process_question(question)

        print(json.dumps(result, indent=2))

    except Exception as error:

        print("Pipeline Error:", type(error).__name__)