
import sqlite3

import pytest

import database.query_executor as query_executor
from chains.sql_validation import validate_sql
from database.schema import SCHEMA


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """Create an isolated temporary database for testing."""

    db_path = tmp_path / "test_querymind.db"

    connection = sqlite3.connect(db_path)
    connection.executescript(SCHEMA)

    connection.execute(
        """
        INSERT INTO customers (name, email, city, signup_date)
        VALUES (?, ?, ?, ?)
        """,
        (
            "Test User",
            "test@example.com",
            "Vijayawada",
            "2026-01-01"
        )
    )

    connection.commit()
    connection.close()

    monkeypatch.setattr(
        query_executor,
        "DATABASE_PATH",
        db_path
    )

    return db_path


# SQL Validation Tests

def test_valid_select_query():
    valid, message = validate_sql(
        "SELECT name FROM customers"
    )

    assert valid is True


def test_empty_query_rejected():
    valid, message = validate_sql("")

    assert valid is False
    assert "empty" in message.lower()


def test_delete_query_rejected():
    valid, message = validate_sql(
        "DELETE FROM customers"
    )

    assert valid is False


def test_drop_query_rejected():
    valid, message = validate_sql(
        "DROP TABLE customers"
    )

    assert valid is False


def test_unauthorized_table_rejected():
    valid, message = validate_sql(
        "SELECT * FROM unauthorized_table"
    )

    assert valid is False
    assert "unauthorized" in message.lower()


def test_sql_comments_rejected():
    valid, message = validate_sql(
        "SELECT * FROM customers -- comment"
    )

    assert valid is False


def test_multiple_statements_rejected():
    valid, message = validate_sql(
        "SELECT * FROM customers; SELECT * FROM products"
    )

    assert valid is False


# Database Execution Tests

def test_database_execution(test_database):
    result = query_executor.execute_query(
        "SELECT name, city FROM customers"
    )

    assert result["success"] is True
    assert result["row_count"] == 1

    assert result["data"][0]["name"] == "Test User"
    assert result["data"][0]["city"] == "Vijayawada"


def test_database_rejects_delete(test_database):
    result = query_executor.execute_query(
        "DELETE FROM customers"
    )

    assert result["success"] is False
    assert result["data"] is None


def test_database_missing(tmp_path, monkeypatch):
    missing_db = tmp_path / "missing.db"

    monkeypatch.setattr(
        query_executor,
        "DATABASE_PATH",
        missing_db
    )

    result = query_executor.execute_query(
        "SELECT name FROM customers"
    )

    assert result["success"] is False
    assert "Database file not found" in result["error"]
