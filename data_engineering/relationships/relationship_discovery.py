
import pandas as pd
from sqlalchemy import inspect


def _is_compatible_type(source_type, target_type):
    """Check whether two SQL column types have compatible Python types."""
    try:
        return source_type.python_type == target_type.python_type
    except (NotImplementedError, AttributeError):
        return str(source_type).lower() == str(target_type).lower()


def _singular_table_name(table_name):
    """Basic table-name normalization for relationship suggestions."""
    if table_name.endswith("ies"):
        return table_name[:-3] + "y"

    if table_name.endswith("s"):
        return table_name[:-1]

    return table_name


def discover_relationships(engine):
    """
    Discover declared and possible relationships between database tables.

    Declared foreign keys are treated as confirmed relationships.
    Column-name matches are suggestions and require validation.
    """

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    relationships = []
    discovered_pairs = set()

    # Collect primary keys and column information.
    table_details = {}

    for table in tables:
        columns = inspector.get_columns(table)
        primary_key = inspector.get_pk_constraint(table)

        table_details[table] = {
            "columns": {
                column["name"]: column
                for column in columns
            },
            "primary_keys": primary_key.get(
                "constrained_columns", []
            )
        }

    # STEP 1: Discover explicitly declared foreign keys.
    for source_table in tables:
        foreign_keys = inspector.get_foreign_keys(source_table)

        for fk in foreign_keys:
            target_table = fk.get("referred_table")
            source_columns = fk.get("constrained_columns") or []
            target_columns = fk.get("referred_columns") or []

            if not target_table or target_table not in tables:
                continue

            if len(source_columns) != len(target_columns):
                continue

            for source_column, target_column in zip(
                source_columns, target_columns
            ):
                pair = (
                    source_table,
                    source_column,
                    target_table,
                    target_column
                )

                discovered_pairs.add(pair)

                relationships.append({
                    "Source Table": source_table,
                    "Source Column": source_column,
                    "Target Table": target_table,
                    "Target Column": target_column,
                    "Relationship Type": "Foreign Key",
                    "Confidence": "High",
                    "Evidence": "Declared database foreign key"
                })

    # STEP 2: Suggest relationships using column names.
    for source_table in tables:
        for target_table in tables:

            if source_table == target_table:
                continue

            target_primary_keys = table_details[
                target_table
            ]["primary_keys"]

            if not target_primary_keys:
                continue

            source_columns = table_details[
                source_table
            ]["columns"]

            target_columns = table_details[
                target_table
            ]["columns"]

            expected_foreign_key = (
                _singular_table_name(target_table) + "_id"
            )

            for source_column, source_info in source_columns.items():
                for target_column in target_primary_keys:

                    pair = (
                        source_table,
                        source_column,
                        target_table,
                        target_column
                    )

                    if pair in discovered_pairs:
                        continue

                    target_info = target_columns[target_column]

                    if not _is_compatible_type(
                        source_info["type"],
                        target_info["type"]
                    ):
                        continue

                    # Avoid generic id-to-id suggestions.
                    exact_key_match = (
                        source_column == target_column
                        and source_column.lower() != "id"
                    )

                    table_name_match = (
                        source_column.lower()
                        == expected_foreign_key.lower()
                    )

                    if exact_key_match or table_name_match:
                        discovered_pairs.add(pair)

                        relationships.append({
                            "Source Table": source_table,
                            "Source Column": source_column,
                            "Target Table": target_table,
                            "Target Column": target_column,
                            "Relationship Type": "Suggested",
                            "Confidence": "Medium",
                            "Evidence": (
                                "Matching column name and "
                                "compatible primary-key type"
                            )
                        })

    result_columns = [
        "Source Table",
        "Source Column",
        "Target Table",
        "Target Column",
        "Relationship Type",
        "Confidence",
        "Evidence"
    ]

    return pd.DataFrame(
        relationships,
        columns=result_columns
    )
