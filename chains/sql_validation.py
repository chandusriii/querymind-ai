import re


ALLOWED_TABLES = {
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
}


FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
    "REINDEX"
}


def validate_sql(sql_query: str) -> tuple[bool, str]:
    """
    Validate an SQL query before database execution.

    Returns:
        (True, success message) if valid.
        (False, error message) if invalid.
    """

    if not sql_query or not sql_query.strip():
        return False, "SQL query cannot be empty."

    query = sql_query.strip()

    # Reject SQL comments
    if "--" in query or "/*" in query or "*/" in query:
        return False, "SQL comments are not allowed."

    # Allow only SELECT or WITH queries
    if not re.match(r"^(SELECT|WITH)\b", query, re.IGNORECASE):
        return False, "Only SELECT queries are allowed."

    # Reject multiple SQL statements
    query_without_trailing_semicolon = query.rstrip(";").strip()

    if ";" in query_without_trailing_semicolon:
        return False, "Multiple SQL statements are not allowed."

    # Reject dangerous SQL keywords
    keywords = re.findall(r"\b[A-Za-z_]+\b", query)

    for keyword in keywords:
        if keyword.upper() in FORBIDDEN_KEYWORDS:
            return False, f"Forbidden SQL keyword detected: {keyword}"

    # Extract table names used in FROM and JOIN clauses
    table_pattern = (
        r"\b(?:FROM|JOIN)\s+"
        r"(?:[\"`\[]?)([A-Za-z_][A-Za-z0-9_]*)"
    )

    referenced_tables = re.findall(
        table_pattern,
        query,
        re.IGNORECASE
    )

    for table in referenced_tables:
        if table.lower() not in ALLOWED_TABLES:
            return False, f"Unauthorized table detected: {table}"

    if not referenced_tables:
        return False, "No valid database table was identified."

    return True, "SQL query passed validation."