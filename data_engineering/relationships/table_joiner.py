
import pandas as pd

from sqlalchemy import MetaData, Table, select

from data_engineering.relationships.relationship_validator import (
    validate_relationship
)


def join_tables(
    engine,
    source_table,
    source_column,
    target_table,
    target_column,
    join_type="left"
):
    """
    Join two database tables after validating their relationship.

    Supported joins: left and inner.
    """

    if join_type not in ("left", "inner"):
        raise ValueError(
            "Unsupported join type. Use 'left' or 'inner'."
        )

    validation = validate_relationship(
        engine,
        source_table,
        source_column,
        target_table,
        target_column
    )

    if not validation["Is Valid"]:
        raise ValueError(
            "Relationship validation failed: "
            + validation["Validation Message"]
        )

    metadata = MetaData()

    source = Table(
        source_table,
        metadata,
        autoload_with=engine
    )

    target = Table(
        target_table,
        metadata,
        autoload_with=engine
    )

    # Prefix column names to prevent collisions.
    selected_columns = []

    for column in source.columns:
        selected_columns.append(
            column.label(f"{source_table}__{column.name}")
        )

    for column in target.columns:
        selected_columns.append(
            column.label(f"{target_table}__{column.name}")
        )

    # Build the join condition.
    condition = (
        source.c[source_column] == target.c[target_column]
    )

    if join_type == "left":
        joined_tables = source.outerjoin(target, condition)
    else:
        joined_tables = source.join(target, condition)

    query = (
        select(*selected_columns)
        .select_from(joined_tables)
    )

    with engine.connect() as connection:
        dataframe = pd.read_sql(query, connection)

    return dataframe
