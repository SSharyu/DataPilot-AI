import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import create_engine, text

from data_engineering.relationships.relationship_discovery import (
    discover_relationships
)


def test_relationship_discovery():

    engine = create_engine("sqlite:///:memory:")

    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT,
                city TEXT
            )
        """))

        connection.execute(text("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                order_date TEXT,
                FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
            )
        """))

        connection.execute(text("""
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                product_name TEXT
            )
        """))

        connection.execute(text("""
            CREATE TABLE order_items (
                item_id INTEGER PRIMARY KEY,
                order_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                FOREIGN KEY (order_id)
                REFERENCES orders(order_id),
                FOREIGN KEY (product_id)
                REFERENCES products(product_id)
            )
        """))

    relationships = discover_relationships(engine)

    print("\n===== DISCOVERED RELATIONSHIPS =====")
    print(relationships.to_string(index=False))

    assert len(relationships) == 3

    assert (
        relationships["Relationship Type"] == "Foreign Key"
    ).all()

    print("\nRelationship discovery test passed!")

    engine.dispose()
    


def test_suggested_relationship():

    engine = create_engine("sqlite:///:memory:")

    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT
            )
        """))

        # No FOREIGN KEY constraint intentionally.
        connection.execute(text("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                order_date TEXT
            )
        """))

    relationships = discover_relationships(engine)

    print("\n===== SUGGESTED RELATIONSHIPS =====")
    print(relationships.to_string(index=False))

    assert len(relationships) == 1

    assert relationships.iloc[0]["Relationship Type"] == "Suggested"

    assert relationships.iloc[0]["Confidence"] == "Medium"

    print("\nSuggested relationship test passed!")

    engine.dispose()

if __name__ == "__main__":
    test_relationship_discovery()
    test_suggested_relationship()