
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from database.connection import (
    create_database_connection,
    load_table_as_dataframe
)

DATABASE_URL = "sqlite:///data/samples/datapilot_test.db"

engine = create_database_connection(DATABASE_URL)

df = load_table_as_dataframe(engine, "sales")

print("\n===== DATABASE DATAFRAME =====")
print(df)

print("\n===== DATAFRAME INFORMATION =====")
print(df.info())

print("\nRows:", len(df))
print("Columns:", len(df.columns))

engine.dispose()
