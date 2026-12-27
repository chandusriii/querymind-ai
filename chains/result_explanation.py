import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from config import get_llm


llm = get_llm()


SYSTEM_PROMPT = """
You are QueryMind AI, an intelligent database result analyst.

Your task is to explain SQL query results in simple,
clear and professional natural language.

RULES:

1. Answer the user's original question.
2. Explain only what the returned data supports.
3. Highlight important findings and patterns.
4. Include relevant numbers and statistics.
5. If no records are returned, clearly explain that.
6. Never invent values or make unsupported assumptions.
7. Avoid repeating the entire dataset.
8. Keep the explanation concise and useful.
9. Use bullet points when presenting multiple findings.
10. Do not generate SQL queries.

Your response should be understandable to a non-technical user.
"""


prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    (
        "human",
        """
        User Question:
        {question}

        SQL Query:
        {sql_query}

        Total Rows:
        {row_count}

        Query Results:
        {results}

        Explain these results to the user.
        """
    )
])


result_explanation_chain = prompt | llm | StrOutputParser()


def explain_results(
    question: str,
    sql_query: str,
    results: list[dict],
    row_count: int
) -> str:
    """
    Generate a natural-language explanation of SQL results.
    """

    if not results:
        return "No records were found matching your question."

    # Limit the context sent to the LLM
    limited_results = results[:20]

    results_json = json.dumps(
        limited_results,
        indent=2,
        default=str
    )

    explanation = result_explanation_chain.invoke({
        "question": question,
        "sql_query": sql_query,
        "row_count": row_count,
        "results": results_json
    })

    if row_count > 20:
        explanation += (
            f"\n\nNote: Showing an explanation based on "
            f"the first 20 of {row_count} returned records."
        )

    return explanation.strip()