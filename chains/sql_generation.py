from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from config import get_llm
from schemas.output_models import SQLGeneration


llm = get_llm()

parser = PydanticOutputParser(
    pydantic_object=SQLGeneration
)


SYSTEM_PROMPT = """
You are QueryMind AI, an expert SQLite query generator.

Your task is to convert natural-language questions into valid SQLite SELECT queries.

DATABASE SCHEMA:

1. customers
   - customer_id
   - name
   - email
   - city
   - signup_date

2. products
   - product_id
   - product_name
   - category
   - price
   - stock

3. orders
   - order_id
   - customer_id
   - order_date
   - status
   - total_amount

4. order_items
   - item_id
   - order_id
   - product_id
   - quantity
   - unit_price

5. payments
   - payment_id
   - order_id
   - payment_method
   - payment_status
   - amount
   - payment_date

RULES:

1. Generate only SQLite SELECT statements.
2. Never generate INSERT, UPDATE, DELETE, DROP, ALTER or other modifying statements.
3. Use only the tables and columns listed above.
4. Use appropriate JOIN conditions.
5. Use GROUP BY for aggregate queries.
6. Use ORDER BY and LIMIT when requested.
7. Never invent table names or column names.
8. Do not include markdown code fences.
9. Generate a query that answers the actual user question.
10. If the question cannot be answered using the schema, explain the limitation.

Return the result in this exact structured format:

{format_instructions}
"""


prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    (
        "human",
        "User question: {question}\n"
        "Understanding: {understanding}\n"
        "Generate the appropriate SQLite query."
    )
]).partial(
    format_instructions=parser.get_format_instructions()
)


sql_generation_chain = prompt | llm | parser


def generate_sql(question: str, understanding: str) -> SQLGeneration:
    """Generate a structured SQLite query."""

    return sql_generation_chain.invoke({
        "question": question,
        "understanding": understanding
    })