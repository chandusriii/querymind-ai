import sqlite3
import time
from pathlib import Path

import pandas as pd

from chains.sql_validation import validate_sql


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DATABASE_PATH = Path(__file__).resolve().parent.parent / "querymind.db"

ALLOWED_TABLES = {
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
}

MAX_ROWS = 1000
QUERY_TIMEOUT_SECONDS = 10


# --------------------------------------------------
# SQLITE SECURITY AUTHORIZER
# --------------------------------------------------

def database_authorizer(action, arg1, arg2, database, trigger):

    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ:

        if arg1 and arg1.lower() in ALLOWED_TABLES:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    if action == sqlite3.SQLITE_FUNCTION:

        function_name = (arg2 or arg1 or "").lower()

        allowed_functions = {
            "count",
            "sum",
            "avg",
            "min",
            "max",
            "total",
            "group_concat",
            "lower",
            "upper",
            "length",
            "round",
            "abs",
            "coalesce",
            "ifnull",
            "substr",
            "trim",
            "ltrim",
            "rtrim",
            "replace",
            "typeof",
            "date",
            "time",
            "datetime",
            "strftime",
            "julianday",
            "cast"
        }

        if function_name in allowed_functions:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    recursive_action = getattr(
        sqlite3,
        "SQLITE_RECURSIVE",
        None
    )

    if recursive_action is not None and action == recursive_action:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


# --------------------------------------------------
# EXECUTE SQL QUERY SAFELY
# --------------------------------------------------

def execute_query(sql_query: str) -> dict:

    # Step 1: Validate SQL

    is_valid, message = validate_sql(sql_query)

    if not is_valid:

        return {
            "success": False,
            "data": None,
            "row_count": 0,
            "truncated": False,
            "error": message
        }

    connection = None

    try:

        # Step 2: Verify database availability

        if not DATABASE_PATH.exists():
            raise FileNotFoundError(
                "Database file not found."
            )

        # Step 3: Open database in read-only mode

        database_uri = DATABASE_PATH.as_uri() + "?mode=ro"

        connection = sqlite3.connect(
            database_uri,
            uri=True,
            timeout=5
        )

        # Step 4: Enable SQLite authorizer

        connection.set_authorizer(
            database_authorizer
        )

        # Step 5: Configure query timeout

        start_time = time.monotonic()

        connection.set_progress_handler(
            lambda: int(
                time.monotonic() - start_time
                > QUERY_TIMEOUT_SECONDS
            ),
            1000
        )

        # Step 6: Execute SQL

        cursor = connection.cursor()

        cursor.execute(sql_query)

        # Step 7: Verify result set

        if cursor.description is None:

            raise ValueError(
                "Query did not return a result set."
            )

        # Step 8: Extract column names

        columns = [
            column[0]
            for column in cursor.description
        ]

        # Step 9: Fetch limited results

        rows = cursor.fetchmany(
            MAX_ROWS + 1
        )

        truncated = len(rows) > MAX_ROWS

        rows = rows[:MAX_ROWS]

        # Step 10: Convert to DataFrame

        dataframe = pd.DataFrame(
            rows,
            columns=columns
        )

        # Step 11: Return structured response

        return {
            "success": True,
            "data": dataframe.to_dict(
                orient="records"
            ),
            "row_count": len(rows),
            "truncated": truncated,
            "error": None
        }

    except sqlite3.Error as error:

        error_message = str(error)

        if "interrupted" in error_message.lower():

            error_message = (
                f"Query execution exceeded the "
                f"{QUERY_TIMEOUT_SECONDS}-second time limit."
            )

        return {
            "success": False,
            "data": None,
            "row_count": 0,
            "truncated": False,
            "error": error_message
        }

    except Exception as error:

        return {
            "success": False,
            "data": None,
            "row_count": 0,
            "truncated": False,
            "error": str(error)
        }

    finally:

        if connection:
            connection.close()