import sqlite3
from pathlib import Path

from database.schema import SCHEMA
from database.sample_data import SAMPLE_DATA


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "querymind.db"


def get_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def seed_database(connection):
    """Insert sample data when the database is empty."""

    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM customers")
    customer_count = cursor.fetchone()[0]

    if customer_count > 0:
        print("Sample data already exists. Skipping seeding.")
        return

    cursor.executemany(
        """
        INSERT INTO customers (name, email, city, signup_date)
        VALUES (?, ?, ?, ?)
        """,
        SAMPLE_DATA["customers"]
    )

    cursor.executemany(
        """
        INSERT INTO products (product_name, category, price, stock)
        VALUES (?, ?, ?, ?)
        """,
        SAMPLE_DATA["products"]
    )

    cursor.executemany(
        """
        INSERT INTO orders
        (customer_id, order_date, status, total_amount)
        VALUES (?, ?, ?, ?)
        """,
        SAMPLE_DATA["orders"]
    )

    cursor.executemany(
        """
        INSERT INTO order_items
        (order_id, product_id, quantity, unit_price)
        VALUES (?, ?, ?, ?)
        """,
        SAMPLE_DATA["order_items"]
    )

    cursor.executemany(
        """
        INSERT INTO payments
        (order_id, payment_method, payment_status, amount, payment_date)
        VALUES (?, ?, ?, ?, ?)
        """,
        SAMPLE_DATA["payments"]
    )

    print("Sample data inserted successfully!")


def initialize_database():
    """Create tables and initialize sample data."""

    connection = get_connection()

    try:
        connection.executescript(SCHEMA)
        seed_database(connection)
        connection.commit()
        print(f"Database initialized successfully: {DB_PATH}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()