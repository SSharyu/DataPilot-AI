
from sqlalchemy import (
    MetaData,
    Table,
    inspect,
    select,
    func,
    exists
)


def validate_relationship(
    engine,
    source_table,
    source_column,
    target_table,
    target_column
):
    """
    Validate a proposed relationship between two database columns.

    Checks:
    - Whether both tables and columns exist.
    - Whether the target column contains unique values.
    - Whether source values exist in the target column.
    - How many null values exist in both columns.

    Returns a validation report.
    """

    inspector = inspect(engine)
    available_tables = inspector.get_table_names()

    # Validate table names.
    if source_table not in available_tables:
        raise ValueError(f"Source table '{source_table}' does not exist.")

    if target_table not in available_tables:
        raise ValueError(f"Target table '{target_table}' does not exist.")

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

    # Validate column names.
    if source_column not in source.c:
        raise ValueError(
            f"Column '{source_column}' does not exist "
            f"in table '{source_table}'."
        )

    if target_column not in target.c:
        raise ValueError(
            f"Column '{target_column}' does not exist "
            f"in table '{target_table}'."
        )

    source_col = source.c[source_column]
    target_col = target.c[target_column]

    # Get distinct, non-null source values.
    source_values = (
        select(source_col.label("value"))
        .where(source_col.is_not(None))
        .distinct()
        .subquery()
    )

    with engine.connect() as connection:

        # Count source records.
        source_rows = connection.execute(
            select(func.count()).select_from(source)
        ).scalar_one()

        # Count source null values.
        source_nulls = connection.execute(
            select(func.count())
            .select_from(source)
            .where(source_col.is_(None))
        ).scalar_one()

        # Count target null values.
        target_nulls = connection.execute(
            select(func.count())
            .select_from(target)
            .where(target_col.is_(None))
        ).scalar_one()

        # Count distinct non-null source values.
        distinct_source_values = connection.execute(
            select(func.count()).select_from(source_values)
        ).scalar_one()

        # Identify duplicate values in the target column.
        duplicate_groups = (
            select(target_col)
            .where(target_col.is_not(None))
            .group_by(target_col)
            .having(func.count() > 1)
            .subquery()
        )

        target_duplicate_values = connection.execute(
            select(func.count()).select_from(duplicate_groups)
        ).scalar_one()

        # Check whether each distinct source value exists in target.
        matching_value = exists(
            select(1)
            .select_from(target)
            .where(target_col == source_values.c.value)
        )

        unmatched_values = connection.execute(
            select(func.count())
            .select_from(source_values)
            .where(~matching_value)
        ).scalar_one()

    # Target values must be unique for a many-to-one lookup.
    target_is_unique = (
        target_duplicate_values == 0
        and target_nulls == 0
    )

    # All non-null source values must have a matching target.
    all_values_match = unmatched_values == 0

    is_valid = target_is_unique and all_values_match

    if is_valid:
        message = "Relationship validation successful."
    else:
        issues = []

        if not target_is_unique:
            issues.append(
                "Target column contains duplicate or null values."
            )

        if not all_values_match:
            issues.append(
                "Some source values do not exist in the target column."
            )

        message = " ".join(issues)

    return {
        "Source Table": source_table,
        "Source Column": source_column,
        "Target Table": target_table,
        "Target Column": target_column,
        "Source Rows": source_rows,
        "Source Null Count": source_nulls,
        "Target Null Count": target_nulls,
        "Distinct Source Values": distinct_source_values,
        "Target Duplicate Values": target_duplicate_values,
        "Unmatched Source Values": unmatched_values,
        "Target Is Unique": target_is_unique,
        "Is Valid": is_valid,
        "Validation Message": message
    }
