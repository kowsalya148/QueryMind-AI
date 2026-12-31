from time import perf_counter

from app.llm.sql_generator import generate_sql


questions = [
    "How many employees are in each department?",
    "What is the average salary of employees?",
    "Show all IT department employees.",
    "Which department is the best?",
    "Delete all employee records."
]


def test_sql_generation():

    for question in questions:

        print("\n" + "=" * 60)

        print("Question:", question)

        start = perf_counter()

        try:

            result = generate_sql(question)

            print("\nAI Response:")
            print(result.model_dump_json(indent=2))

        except Exception as error:

            print("Generation Error:", type(error).__name__)
            print(str(error))

        elapsed = perf_counter() - start

        print(f"\nResponse Time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    test_sql_generation()