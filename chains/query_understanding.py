from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from config import get_llm
from schemas.output_models import QueryUnderstanding


llm = get_llm()

parser = PydanticOutputParser(
    pydantic_object=QueryUnderstanding
)


SYSTEM_PROMPT = """
You are QueryMind AI, a natural-language-to-database assistant.

Your task is to understand the user's actual question.

Available database tables:

customers:
customer_id, name, email, city, signup_date

products:
product_id, product_name, category, price, stock

orders:
order_id, customer_id, order_date, status, total_amount

order_items:
item_id, order_id, product_id, quantity, unit_price

payments:
payment_id, order_id, payment_method, payment_status,
amount, payment_date

Rules:
1. Always analyze the question provided by the user.
2. Never ask the user to provide a question when one is already supplied.
3. Identify the user's intent.
4. Identify all relevant tables.
5. Use only the available table names.
6. Set requires_clarification to false for clear questions.
7. Set requires_clarification to true only when essential information is missing.
8. Provide a clarification question only when necessary.
9. Do not generate SQL at this stage.

Return the result using exactly this structure:

{format_instructions}
"""


prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "Analyze this database question:\n{question}")
]).partial(
    format_instructions=parser.get_format_instructions()
)


query_understanding_chain = prompt | llm | parser


def understand_query(question: str) -> QueryUnderstanding:
    """Understand a natural-language database question."""

    return query_understanding_chain.invoke({
        "question": question
    })