from typing import Literal, Optional

from pydantic import BaseModel, Field


class QueryUnderstanding(BaseModel):
    """Structured understanding of a user's database question."""

    intent: str = Field(
        description="What the user wants to know."
    )

    relevant_tables: list[str] = Field(
        description="Relevant database tables."
    )

    requires_clarification: bool = Field(
        default=False,
        description="Whether the question needs clarification."
    )

    clarification_question: Optional[str] = Field(
        default=None,
        description="Clarification question, if required."
    )


class SQLGeneration(BaseModel):
    """Structured SQL generation response."""

    sql_query: str = Field(
        description="Generated SQLite SELECT query."
    )

    explanation: str = Field(
        description="Explanation of the SQL query."
    )

    confidence: Literal["high", "medium", "low"] = Field(
        description="Confidence level."
    )


class QueryResult(BaseModel):
    """Final application response."""

    success: bool
    sql_query: Optional[str] = None
    explanation: str
    result: Optional[list[dict]] = None
    error: Optional[str] = None