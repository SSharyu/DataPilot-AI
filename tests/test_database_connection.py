
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text

from database.connection import (
    create_database_connection,
    get_database_tables,
    get_table_schema
)

# Create a sample SQLite database
DATABASE_URL = "sqlite:///data/samples/datapilot_test.db"

# Connect to database
engine = create_database_connection(DATABASE_URL)

print("\n===== DATABASE CONNECTION =====")
print("SQLite connection successful!")

# Create a sample table and insert records
with engine.begin() as connection:
    connection.execute(text("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            product TEXT,
            sales REAL,
            quantity INTEGER,
            category TEXT
        )
    """))

    connection.execute(text("""
        INSERT INTO sales (product, sales, quantity, category)
        SELECT 'Laptop', 50000, 2, 'Electronics'
        WHERE NOT EXISTS (
            SELECT 1 FROM sales WHERE product = 'Laptop'
        )
    """))

    connection.execute(text("""
        INSERT INTO sales (product, sales, quantity, category)
        SELECT 'Mouse', 800, 5, 'Accessories'
        WHERE NOT EXISTS (
            SELECT 1 FROM sales WHERE product = 'Mouse'
        )
    """))

# Retrieve table names
tables = get_database_tables(engine)

print("\n===== DATABASE TABLES =====")
print(tables)

# Retrieve table schema
schema = get_table_schema(engine, "sales")

print("\n===== TABLE SCHEMA =====")

for column in schema:
    print(column)

# Read sample records
with engine.connect() as connection:
    result = connection.execute(
        text("SELECT * FROM sales")
    )

    print("\n===== SALES RECORDS =====")

    for row in result:
        print(row)

engine.dispose()

print("\nAll database connection checks completed!")
