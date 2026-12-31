from time import perf_counter

from app.llm.provider import get_llm
from app.core.config import settings


def test_llm():

    llm = get_llm()

    prompt = (
        "Generate only a PostgreSQL SELECT query to "
        "count employees in each department from "
        "analytics.employee_metrics. "
        "The available column is department."
    )

    print("Model:", settings.LLM_MODEL)

    print("\nGenerating response...")

    start_time = perf_counter()

    response = llm.invoke(prompt)

    elapsed_time = perf_counter() - start_time

    print("\nAI Response:")
    print(response.content)

    print(
        f"\nResponse Time: {elapsed_time:.2f} seconds"
    )

    assert response.content, "LLM returned an empty response"

    print("LLM Integration Test: SUCCESS")


if __name__ == "__main__":
    test_llm()