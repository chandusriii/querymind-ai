
from langchain_core.runnables import (
    RunnableLambda,
    RunnableBranch
)

from langfuse import get_client

from chains.query_understanding import understand_query
from chains.sql_generation import generate_sql
from chains.result_explanation import explain_results

from database.query_executor import execute_query
from schemas.output_models import QueryResult

from cache.redis_cache import (
    get_cached_result,
    set_cached_result
)


# --------------------------------------------------
# LANGFUSE INITIALIZATION
# --------------------------------------------------

langfuse = get_client()


# --------------------------------------------------
# STEP 1: Prepare Input
# --------------------------------------------------

def prepare_input(question: str) -> dict:

    return {
        "question": question.strip()
    }


# --------------------------------------------------
# STEP 2: Understand User Query
# --------------------------------------------------

def understand_user_question(data: dict) -> dict:

    with langfuse.start_as_current_observation(
        as_type="span",
        name="query-understanding",
        input={"question": data["question"]}
    ) as span:

        understanding = understand_query(data["question"])

        span.update(
            output=understanding.model_dump()
        )

        return {
            **data,
            "understanding": understanding
        }


# --------------------------------------------------
# STEP 3: Handle Clarification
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
# STEP 4: Generate SQL
# --------------------------------------------------

def generate_sql_query(data: dict) -> dict:

    with langfuse.start_as_current_observation(
        as_type="span",
        name="sql-generation",
        input={"question": data["question"]}
    ) as span:

        understanding = data["understanding"]

        sql_result = generate_sql(
            question=data["question"],
            understanding=understanding.model_dump_json()
        )

        if not sql_result.sql_query or not sql_result.sql_query.strip():
            raise ValueError("SQL generation returned an empty query.")

        span.update(
            output={
                "sql_query": sql_result.sql_query
            }
        )

        return {
            **data,
            "sql_result": sql_result
        }


# --------------------------------------------------
# STEP 5: Execute SQL
# --------------------------------------------------

def execute_generated_sql(data: dict) -> dict:

    with langfuse.start_as_current_observation(
        as_type="span",
        name="sql-execution",
        input={
            "sql_query": data["sql_result"].sql_query
        }
    ) as span:

        sql_result = data["sql_result"]

        execution_result = execute_query(
            sql_result.sql_query
        )

        if not isinstance(execution_result, dict):
            raise TypeError("Unexpected database execution response.")

        if "success" not in execution_result:
            raise ValueError("Database response is missing success status.")

        span.update(
            output={
                "success": execution_result["success"],
                "row_count": execution_result.get("row_count", 0),
                "error": execution_result.get("error")
            }
        )

        return {
            **data,
            "execution_result": execution_result
        }


# --------------------------------------------------
# STEP 6: Explain Results
# --------------------------------------------------

def explain_query_results(data: dict) -> dict:

    with langfuse.start_as_current_observation(
        as_type="span",
        name="result-explanation",
        input={
            "question": data["question"],
            "sql_query": data["sql_result"].sql_query
        }
    ) as span:

        execution_result = data["execution_result"]
        sql_result = data["sql_result"]

        if not execution_result["success"]:

            explanation = (
                "The generated SQL query could not be executed. "
                "Please try rephrasing your question."
            )

            span.update(output=explanation)

            return {
                **data,
                "final_explanation": explanation
            }

        results = execution_result.get("data") or []

        row_count = execution_result.get(
            "row_count",
            len(results)
        )

        if not results:

            explanation = (
                "The query executed successfully, but no matching "
                "records were found."
            )

            span.update(output=explanation)

            return {
                **data,
                "final_explanation": explanation
            }

        try:

            explanation = explain_results(
                question=data["question"],
                sql_query=sql_result.sql_query,
                results=results,
                row_count=row_count
            )

            if not explanation or not str(explanation).strip():
                raise ValueError("Empty explanation returned.")

        except Exception as error:

            explanation = (
                f"The query executed successfully and returned "
                f"{row_count} records. However, the AI explanation "
                f"could not be generated."
            )

            span.update(
                level="WARNING",
                status_message=str(error)
            )

        span.update(
            output=explanation
        )

        return {
            **data,
            "final_explanation": explanation
        }


# --------------------------------------------------
# STEP 7: Build Final Response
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
# STEP 8: Build Execution Pipeline
# --------------------------------------------------

execution_pipeline = (
    RunnableLambda(generate_sql_query)
    | RunnableLambda(execute_generated_sql)
    | RunnableLambda(explain_query_results)
    | RunnableLambda(build_final_response)
)


# --------------------------------------------------
# STEP 9: Handle Clarification or Continue
# --------------------------------------------------

query_branch = RunnableBranch(
    (
        lambda data: data["understanding"].requires_clarification,
        RunnableLambda(build_clarification_response)
    ),
    execution_pipeline
)


# --------------------------------------------------
# STEP 10: Complete Runnable Architecture
# --------------------------------------------------

query_runnable = (
    RunnableLambda(prepare_input)
    | RunnableLambda(understand_user_question)
    | query_branch
)


# --------------------------------------------------
# STEP 11: Public Query Function with Redis Caching
# --------------------------------------------------

def run_query(question: str) -> QueryResult:

    if not isinstance(question, str) or not question.strip():

        return QueryResult(
            success=False,
            sql_query=None,
            explanation="Please enter a valid question.",
            result=None,
            error="Empty or invalid query input."
        )

    question = question.strip()

    try:

        with langfuse.start_as_current_observation(
            as_type="span",
            name="querymind-ai-query",
            input={
                "question": question
            }
        ) as root_span:

            # --------------------------------------
            # STEP 1: Check Redis Cache
            # --------------------------------------

            cache_status = "MISS"

            cached_result = get_cached_result(question)

            if cached_result:

                try:

                    response = QueryResult.model_validate_json(
                        cached_result
                    )

                    if response.success:

                        cache_status = "HIT"

                        root_span.update(
                            output={
                                "success": response.success,
                                "sql_query": response.sql_query,
                                "explanation": response.explanation,
                                "row_count": len(response.result or []),
                                "error": response.error,
                                "cache_status": cache_status
                            }
                        )

                        print("Redis Cache: HIT")

                        return response

                except Exception as cache_error:

                    print(
                        f"Invalid cached result: {cache_error}"
                    )

            # --------------------------------------
            # STEP 2: Execute Pipeline on Cache Miss
            # --------------------------------------

            print("Redis Cache: MISS")

            response = query_runnable.invoke(question)

            # --------------------------------------
            # STEP 3: Cache Successful Results
            # --------------------------------------

            if response.success:

                try:

                    cached_json = response.model_dump_json()

                    cache_saved = set_cached_result(
                        question,
                        cached_json
                    )

                    if cache_saved:
                        print("Redis Cache: Result stored successfully.")

                except Exception as cache_error:

                    print(
                        f"Redis caching failed: {cache_error}"
                    )

            # --------------------------------------
            # STEP 4: Langfuse Output
            # --------------------------------------

            root_span.update(
                output={
                    "success": response.success,
                    "sql_query": response.sql_query,
                    "explanation": response.explanation,
                    "row_count": len(response.result or []),
                    "error": response.error,
                    "cache_status": cache_status
                }
            )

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