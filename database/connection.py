import pandas as pd
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError


def create_database_connection(database_url):
    """
    Create a connection to a database using SQLAlchemy.
    """

    try:
        engine = create_engine(database_url)

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return engine

    except SQLAlchemyError as error:
        raise ConnectionError(
            f"Database connection failed: {error}"
        ) from error


def get_database_tables(engine):
    """
    Retrieve all table names from the connected database.
    """

    try:
        inspector = inspect(engine)
        return inspector.get_table_names()

    except SQLAlchemyError as error:
        raise RuntimeError(
            f"Unable to retrieve database tables: {error}"
        ) from error


def get_table_schema(engine, table_name):
    """
    Retrieve column information for a specific table.
    """

    try:
        inspector = inspect(engine)

        if table_name not in inspector.get_table_names():
            raise ValueError(f"Table '{table_name}' does not exist.")

        columns = inspector.get_columns(table_name)

        return [
            {
                "Column Name": column["name"],
                "Data Type": str(column["type"]),
                "Nullable": column["nullable"],
            }
            for column in columns
        ]

    except SQLAlchemyError as error:
        raise RuntimeError(
            f"Unable to retrieve table schema: {error}"
        ) from error

    
def load_table_as_dataframe(engine, table_name):
    """
    Load a database table into a Pandas DataFrame.
    Only reads data; does not modify the database.
    """

    try:
        inspector = inspect(engine)
        available_tables = inspector.get_table_names()

        if table_name not in available_tables:
            raise ValueError(
                f"Table '{table_name}' does not exist."
            )

        # Safely quote the table identifier using SQLAlchemy.
        from sqlalchemy import MetaData, Table, select

        metadata = MetaData()
        table = Table(
            table_name,
            metadata,
            autoload_with=engine
        )

        query = select(table)

        with engine.connect() as connection:
            df = pd.read_sql(query, connection)

        if df.empty:
            raise ValueError(
                f"Table '{table_name}' contains no records."
            )

        return df

    except ValueError:
        raise
    except SQLAlchemyError as error:
        raise RuntimeError(
            f"Unable to load database table: {error}"
        ) from error

