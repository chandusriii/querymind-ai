import re


# --------------------------------------------------
# ALLOWED DATABASE TABLES
# --------------------------------------------------

ALLOWED_TABLES = {
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
}


# --------------------------------------------------
# FORBIDDEN SQL KEYWORDS
# --------------------------------------------------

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


# --------------------------------------------------
# SQL VALIDATION FUNCTION
# --------------------------------------------------

def validate_sql(sql_query: str) -> tuple[bool, str]:

    """
    Validate SQL queries before database execution.

    Security checks:
    1. Empty query detection.
    2. SELECT/WITH statement enforcement.
    3. SQL comment rejection.
    4. Multiple statement rejection.
    5. Forbidden keyword detection.
    6. Database table allowlist validation.

    Returns:
        (True, success message) if valid.
        (False, error message) if invalid.
    """

    # ----------------------------------------------
    # CHECK 1: Empty Input
    # ----------------------------------------------

    if not isinstance(sql_query, str) or not sql_query.strip():

        return False, "SQL query cannot be empty."

    query = sql_query.strip()

    # ----------------------------------------------
    # CHECK 2: Reject SQL Comments
    # ----------------------------------------------

    if re.search(r"--|/\*|\*/", query):

        return False, "SQL comments are not allowed."

    # ----------------------------------------------
    # CHECK 3: Allow SELECT and WITH Only
    # ----------------------------------------------

    if not re.match(
        r"^(SELECT|WITH)\b",
        query,
        re.IGNORECASE
    ):

        return False, "Only SELECT queries are allowed."

    # ----------------------------------------------
    # CHECK 4: Reject Multiple Statements
    # ----------------------------------------------

    query_without_trailing_semicolon = query.rstrip(";").strip()

    if ";" in query_without_trailing_semicolon:

        return False, "Multiple SQL statements are not allowed."

    # ----------------------------------------------
    # CHECK 5: Reject Forbidden Keywords
    # ----------------------------------------------

    keywords = re.findall(
        r"\b[A-Za-z_]+\b",
        query
    )

    for keyword in keywords:

        if keyword.upper() in FORBIDDEN_KEYWORDS:

            return False, (
                f"Forbidden SQL keyword detected: {keyword}"
            )

    # ----------------------------------------------
    # CHECK 6: Validate Referenced Tables
    # ----------------------------------------------

    table_pattern = (
        r"\b(?:FROM|JOIN)\s+"
        r"(?:[\"`\[])?"
        r"([A-Za-z_][A-Za-z0-9_]*)"
        r"(?:[\"`\]])?"
    )

    referenced_tables = re.findall(
        table_pattern,
        query,
        re.IGNORECASE
    )

    for table in referenced_tables:

        if table.lower() not in ALLOWED_TABLES:

            return False, (
                f"Unauthorized table detected: {table}"
            )

    # ----------------------------------------------
    # CHECK 7: Require a Database Table
    # ----------------------------------------------

    if not referenced_tables:

        return False, (
            "No valid database table was identified."
        )

    # ----------------------------------------------
    # VALIDATION SUCCESS
    # ----------------------------------------------

    return True, "SQL query passed validation."