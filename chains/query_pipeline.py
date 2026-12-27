
from langchain_core.runnables import (
    RunnableLambda,
    RunnableBranch,
    RunnablePassthrough
)

from chains.query_understanding import understand_query
from chains.sql_generation import generate_sql
from chains.result_explanation import explain_results

from database.query_executor import execute_query
from schemas.output_models import QueryResult


# --------------------------------------------------
# STEP 1: Prepare Input
# --------------------------------------------------

def prepare_input(question: str) -> dict:
    return {
        "question": question.strip()
    }


# --------------------------------------------------
# STEP 2: Handle Clarification
# --------------------------------------------------

def build_clarification_response(data: dict) -> QueryResult:

    understanding = data["understanding"]

    return QueryResult(
        success=False,
        sql_query=None,
        explanation=(
            understanding.clarification_question
            or "Please provide more details about your question."
        ),
        result=None,
        error=None
    )


# --------------------------------------------------
# STEP 3: Generate SQL
# --------------------------------------------------

def generate_sql_query(data: dict) -> dict:

    understanding = data["understanding"]

    sql_result = generate_sql(
        question=data["question"],
        understanding=understanding.model_dump_json()
    )

    if not sql_result.sql_query or not sql_result.sql_query.strip():
        raise ValueError("SQL generation returned an empty query.")

    return {
        **data,
        "sql_result": sql_result
    }


# --------------------------------------------------
# STEP 4: Execute SQL
# --------------------------------------------------

def execute_generated_sql(data: dict) -> dict:

    sql_result = data["sql_result"]

    execution_result = execute_query(
        sql_result.sql_query
    )

    if not isinstance(execution_result, dict):
        raise TypeError("Unexpected database execution response.")

    if "success" not in execution_result:
        raise ValueError("Database response is missing success status.")

    return {
        **data,
        "execution_result": execution_result
    }


# --------------------------------------------------
# STEP 5: Explain Results
# --------------------------------------------------

def explain_query_results(data: dict) -> dict:

    execution_result = data["execution_result"]
    sql_result = data["sql_result"]

    if not execution_result["success"]:

        return {
            **data,
            "final_explanation": (
                "The generated SQL query could not be executed. "
                "Please try rephrasing your question."
            )
        }

    results = execution_result.get("data") or []
    row_count = execution_result.get("row_count", len(results))

    # Handle empty results without unnecessary LLM calls
    if not results:

        return {
            **data,
            "final_explanation": (
                "The query executed successfully, but no matching "
                "records were found."
            )
        }

    # Explain results using Gemini
    try:

        explanation = explain_results(
            question=data["question"],
            sql_query=sql_result.sql_query,
            results=results,
            row_count=row_count
        )

        if not explanation or not str(explanation).strip():
            raise ValueError("Empty explanation returned.")

    except Exception:

        # Preserve database results if explanation generation fails
        explanation = (
            f"The query executed successfully and returned "
            f"{row_count} records. However, the AI explanation "
            f"could not be generated."
        )

    return {
        **data,
        "final_explanation": explanation
    }


# --------------------------------------------------
# STEP 6: Build Final Response
# --------------------------------------------------

def build_final_response(data: dict) -> QueryResult:

    sql_result = data["sql_result"]
    execution_result = data["execution_result"]

    if not execution_result["success"]:

        return QueryResult(
            success=False,
            sql_query=sql_result.sql_query,
            explanation=data["final_explanation"],
            result=None,
            error=execution_result.get(
                "error",
                "Database execution failed."
            )
        )

    return QueryResult(
        success=True,
        sql_query=sql_result.sql_query,
        explanation=data["final_explanation"],
        result=execution_result.get("data") or [],
        error=None
    )


# --------------------------------------------------
# STEP 7: Build Execution Pipeline
# --------------------------------------------------

execution_pipeline = (
    RunnableLambda(generate_sql_query)
    | RunnableLambda(execute_generated_sql)
    | RunnableLambda(explain_query_results)
    | RunnableLambda(build_final_response)
)


# --------------------------------------------------
# STEP 8: Handle Clarification or Continue
# --------------------------------------------------

query_branch = RunnableBranch(
    (
        lambda data: data["understanding"].requires_clarification,
        RunnableLambda(build_clarification_response)
    ),
    execution_pipeline
)


# --------------------------------------------------
# STEP 9: Complete Runnable Architecture
# --------------------------------------------------

query_runnable = (
    RunnableLambda(prepare_input)
    | RunnablePassthrough.assign(
        understanding=RunnableLambda(
            lambda data: understand_query(data["question"])
        )
    )
    | query_branch
)


# --------------------------------------------------
# STEP 10: Public Query Function
# --------------------------------------------------

def run_query(question: str) -> QueryResult:

    # Validate input
    if not isinstance(question, str) or not question.strip():

        return QueryResult(
            success=False,
            sql_query=None,
            explanation="Please enter a valid question.",
            result=None,
            error="Empty or invalid query input."
        )

    try:

        response = query_runnable.invoke(question)

        return response

    except Exception as error:

        return QueryResult(
            success=False,
            sql_query=None,
            explanation=(
                "Something went wrong while processing your question. "
                "Please try again."
            ),
            result=None,
            error=str(error)
        )
