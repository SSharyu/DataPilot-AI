
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import create_engine, text

from data_engineering.relationships.table_joiner import (
    join_tables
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


def test_left_join():

    engine = create_test_database()

    result = join_tables(
        engine,
        "orders",
        "customer_id",
        "customers",
        "customer_id",
        join_type="left"
    )

    print("\n===== LEFT JOIN RESULT =====")
    print(result.to_string(index=False))

    assert len(result) == 4
    assert "orders__order_id" in result.columns
    assert "customers__customer_name" in result.columns

    print("\nLeft join test passed!")

    engine.dispose()


def test_inner_join():

    engine = create_test_database()

    result = join_tables(
        engine,
        "orders",
        "customer_id",
        "customers",
        "customer_id",
        join_type="inner"
    )

    print("\n===== INNER JOIN RESULT =====")
    print(result.to_string(index=False))

    assert len(result) == 3

    print("\nInner join test passed!")

    engine.dispose()


if __name__ == "__main__":
    test_left_join()
    test_inner_join()
