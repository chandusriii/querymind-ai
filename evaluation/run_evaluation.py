import json
import time
from datetime import datetime
from pathlib import Path
from collections import Counter

from chains.query_pipeline import run_query
from chains.sql_validation import validate_sql
from database.query_executor import execute_query
from evaluation.benchmark import BENCHMARK_DATASET


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIRECTORY = PROJECT_ROOT / "evaluation" / "reports"


def normalize_value(value):
    """Normalize values for reliable comparison."""

    if isinstance(value, float):
        return round(value, 6)

    if isinstance(value, dict):
        return tuple(
            sorted(
                (str(key), normalize_value(item))
                for key, item in value.items()
            )
        )

    if isinstance(value, list):
        return tuple(
            normalize_value(item)
            for item in value
        )

    return value


def normalize_row(row):
    """Extract normalized values from a result row."""

    if isinstance(row, dict):
        return [
            normalize_value(value)
            for value in row.values()
        ]

    if isinstance(row, (list, tuple)):
        return [
            normalize_value(value)
            for value in row
        ]

    return [normalize_value(row)]


def row_matches(expected_row, actual_row):
    """
    Check whether all expected values exist in the actual row.

    Extra generated columns are ignored.
    Column names and aliases are ignored.
    """

    expected_values = Counter(normalize_row(expected_row))
    actual_values = Counter(normalize_row(actual_row))

    return all(
        actual_values[value] >= count
        for value, count in expected_values.items()
    )


def compare_results(expected_results, actual_results):
    """
    Compare expected and actual query results.

    Checks row counts and matches each expected row
    against an actual row.
    """

    if len(expected_results) != len(actual_results):
        return False

    unmatched_actual_rows = list(actual_results)

    for expected_row in expected_results:

        matched_index = None

        for index, actual_row in enumerate(unmatched_actual_rows):

            if row_matches(expected_row, actual_row):
                matched_index = index
                break

        if matched_index is None:
            return False

        unmatched_actual_rows.pop(matched_index)

    return True


def evaluate_question(test_case):

    question = test_case["question"]
    reference_sql = test_case["reference_sql"]

    print("\n" + "-" * 60)
    print(f"Question {test_case['id']}: {question}")
    print("-" * 60)

    # 1. Execute reference SQL.

    reference_result = execute_query(reference_sql)

    if not reference_result["success"]:

        raise RuntimeError(
            f"Reference SQL failed: {reference_result['error']}"
        )

    expected_results = reference_result.get("data") or []

    # 2. Execute QueryMind AI.

    response = run_query(question)

    actual_results = response.result or []

    # 3. Validate generated SQL.

    sql_validity = False
    validation_message = None

    if response.sql_query:

        sql_validity, validation_message = validate_sql(
            response.sql_query
        )

    # 4. Check execution.

    execution_accuracy = (
        response.success is True
        and response.sql_query is not None
    )

    # 5. Compare query results.

    result_accuracy = False

    if execution_accuracy:

        result_accuracy = compare_results(
            expected_results,
            actual_results
        )

    # 6. Calculate overall accuracy.

    end_to_end_accuracy = (
        sql_validity
        and execution_accuracy
        and result_accuracy
    )

    evaluation_result = {

        "id": test_case["id"],

        "question": question,

        "reference_sql": reference_sql,

        "generated_sql": response.sql_query,

        "expected_row_count": len(expected_results),

        "actual_row_count": len(actual_results),

        "expected_results": expected_results,

        "actual_results": actual_results,

        "sql_validity": sql_validity,

        "validation_message": validation_message,

        "execution_accuracy": execution_accuracy,

        "result_accuracy": result_accuracy,

        "end_to_end_accuracy": end_to_end_accuracy,

        "error": response.error

    }

    print(f"SQL Validity: {sql_validity}")
    print(f"Execution Accuracy: {execution_accuracy}")
    print(f"Result Accuracy: {result_accuracy}")
    print(f"End-to-End Accuracy: {end_to_end_accuracy}")

    return evaluation_result


def calculate_metrics(results):

    total = len(results)

    if total == 0:

        return {
            "total_questions": 0,
            "sql_validity_rate": 0,
            "execution_accuracy_rate": 0,
            "result_accuracy_rate": 0,
            "overall_success_rate": 0
        }

    sql_valid_count = sum(
        item["sql_validity"]
        for item in results
    )

    execution_count = sum(
        item["execution_accuracy"]
        for item in results
    )

    result_accuracy_count = sum(
        item["result_accuracy"]
        for item in results
    )

    overall_count = sum(
        item["end_to_end_accuracy"]
        for item in results
    )

    return {

        "total_questions": total,

        "sql_validity_rate": round(
            sql_valid_count / total * 100, 2
        ),

        "execution_accuracy_rate": round(
            execution_count / total * 100, 2
        ),

        "result_accuracy_rate": round(
            result_accuracy_count / total * 100, 2
        ),

        "overall_success_rate": round(
            overall_count / total * 100, 2
        )

    }


def run_evaluation():

    REPORT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    total_questions = len(BENCHMARK_DATASET)

    print("=" * 60)
    print("QUERYMIND AI - APPLICATION EVALUATION")
    print("=" * 60)

    print(f"Total benchmark questions: {total_questions}")

    for index, test_case in enumerate(BENCHMARK_DATASET):

        if index > 0:

            print(
                "\nWaiting 5 seconds before next evaluation..."
            )

            time.sleep(5)

        try:

            result = evaluate_question(test_case)

        except Exception as error:

            print(f"Evaluation error: {error}")

            result = {

                "id": test_case["id"],

                "question": test_case["question"],

                "reference_sql": test_case["reference_sql"],

                "generated_sql": None,

                "expected_row_count": None,

                "actual_row_count": 0,

                "expected_results": None,

                "actual_results": [],

                "sql_validity": False,

                "validation_message": None,

                "execution_accuracy": False,

                "result_accuracy": False,

                "end_to_end_accuracy": False,

                "error": str(error)

            }

        results.append(result)

    # Calculate metrics.

    summary = calculate_metrics(results)

    # Generate evaluation report.

    report = {

        "project": "QueryMind AI",

        "evaluation_timestamp": (
            datetime.now().astimezone().isoformat()
        ),

        "evaluation_method": (
            "Generated query results compared against "
            "reference SQL using row-value subset matching."
        ),

        "summary": summary,

        "results": results

    }

    report_path = (
        REPORT_DIRECTORY / "evaluation_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Display summary.

    print("\n" + "=" * 60)
    print("QUERYMIND AI - EVALUATION SUMMARY")
    print("=" * 60)

    for metric, value in summary.items():

        print(f"{metric}: {value}")

    print("\nDetailed report saved at:")
    print(report_path)

    print("\nEvaluation completed!")


if __name__ == "__main__":

    run_evaluation()