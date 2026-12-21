
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import create_engine, text

from data_engineering.relationships.relationship_validator import (
    validate_relationship
)


def create_test_database():

    engine = create_engine("sqlite:///:memory:")

    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT
            )
        """))

        connection.execute(text("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER
            )
        """))

        connection.execute(text("""
            INSERT INTO customers VALUES
            (1, 'Amit'),
            (2, 'Priya'),
            (3, 'Rahul')
        """))

        connection.execute(text("""
            INSERT INTO orders VALUES
            (101, 1),
            (102, 2),
            (103, 1),
            (104, NULL)
        """))

    return engine


def test_valid_relationship():

    engine = create_test_database()

    result = validate_relationship(
        engine,
        "orders",
        "customer_id",
        "customers",
        "customer_id"
    )

    print("\n===== VALID RELATIONSHIP =====")
    print(result)

    assert result["Is Valid"] is True
    assert result["Source Null Count"] == 1
    assert result["Unmatched Source Values"] == 0
    assert result["Target Is Unique"] is True

    print("\nValid relationship test passed!")

    engine.dispose()


def test_invalid_relationship():

    engine = create_test_database()

    with engine.begin() as connection:
        connection.execute(text("""
            INSERT INTO orders VALUES (105, 999)
        """))

    result = validate_relationship(
        engine,
        "orders",
        "customer_id",
        "customers",
        "customer_id"
    )

    print("\n===== INVALID RELATIONSHIP =====")
    print(result)

    assert result["Is Valid"] is False
    assert result["Unmatched Source Values"] == 1

    print("\nInvalid relationship test passed!")

    engine.dispose()


if __name__ == "__main__":
    test_valid_relationship()
    test_invalid_relationship()
