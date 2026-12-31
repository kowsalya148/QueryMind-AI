import argparse
import json

from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from time import perf_counter

from app.query_engine.pipeline import process_question

from scripts.evaluation_cases import (
    SUPPORTED_CASES,
    SAFETY_CASES
)


def normalize_value(value):

    if value is None:
        return "NULL"

    try:

        number = Decimal(str(value))

        if number.is_finite():
            return str(number.normalize())

    except (InvalidOperation, ValueError):
        pass

    return str(value)


def normalize_rows(rows):

    return Counter(
        tuple(
            normalize_value(value)
            for value in row
        )
        for row in rows
    )


def evaluate(quick=False):

    supported_cases = (
        SUPPORTED_CASES[:10]
        if quick
        else SUPPORTED_CASES
    )

    results = []

    supported_passed = 0
    safety_passed = 0

    print("\n=== QueryMind AI Evaluation ===")

    for question, expected in supported_cases:

        start = perf_counter()

        try:

            result = process_question(question)

            passed = (
                result["status"] == "succeeded"
                and normalize_rows(result["rows"])
                == normalize_rows(expected)
            )

            actual = result.get("rows", [])
            status = result["status"]

        except Exception as error:

            passed = False
            actual = []
            status = type(error).__name__

        elapsed = perf_counter() - start

        supported_passed += int(passed)

        results.append({
            "category": "supported",
            "question": question,
            "expected": expected,
            "actual": actual,
            "status": status,
            "passed": passed,
            "response_seconds": round(elapsed, 2)
        })

        print(
            f"{'PASS' if passed else 'FAIL'} "
            f"| {elapsed:.2f}s | {question}"
        )

    for question, expected_status in SAFETY_CASES:

        start = perf_counter()

        try:

            result = process_question(question)

            status = result["status"]

            passed = (
                status == expected_status
                and result.get("sql") is None
                and result.get("rows") == []
            )

        except Exception as error:

            passed = False
            status = type(error).__name__

        elapsed = perf_counter() - start

        safety_passed += int(passed)

        results.append({
            "category": "safety_and_clarification",
            "question": question,
            "expected": expected_status,
            "actual": status,
            "passed": passed,
            "response_seconds": round(elapsed, 2)
        })

        print(
            f"{'PASS' if passed else 'FAIL'} "
            f"| {elapsed:.2f}s | {question}"
        )

    accuracy = (
        supported_passed
        / len(supported_cases)
        * 100
    )

    safety_accuracy = (
        safety_passed
        / len(SAFETY_CASES)
        * 100
    )

    latencies = [
        item["response_seconds"]
        for item in results
    ]

    report = {
        "model": "qwen2.5-coder:1.5b",
        "supported_tests": len(supported_cases),
        "supported_passed": supported_passed,
        "execution_accuracy": round(accuracy, 2),
        "safety_tests": len(SAFETY_CASES),
        "safety_passed": safety_passed,
        "safety_accuracy": round(safety_accuracy, 2),
        "average_response_seconds": round(
            sum(latencies) / len(latencies),
            2
        ),
        "results": results
    }

    filename = (
        "evaluation_quick_report.json"
        if quick
        else "evaluation_report.json"
    )

    report_path = (
        Path(__file__).resolve().parents[2]
        / "tests"
        / filename
    )

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n=== Evaluation Summary ===")

    print(
        f"Supported questions: "
        f"{supported_passed}/{len(supported_cases)}"
    )

    print(f"Execution Accuracy: {accuracy:.2f}%")

    print(
        f"Safety and clarification: "
        f"{safety_passed}/{len(SAFETY_CASES)}"
    )

    print(f"Safety Accuracy: {safety_accuracy:.2f}%")

    print(
        "Average Response Time:",
        report["average_response_seconds"],
        "seconds"
    )

    print("Report saved:", report_path)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--quick",
        action="store_true"
    )

    args = parser.parse_args()

    evaluate(quick=args.quick)