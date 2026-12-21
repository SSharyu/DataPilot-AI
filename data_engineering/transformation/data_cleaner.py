
import pandas as pd
import re


def handle_missing_values(df, strategy="auto"):
    """
    Handle missing values without modifying
    the original DataFrame.

    Strategies:
    - auto: median for numerical columns,
            mode for categorical columns.
    - mean: mean for numerical columns.
    - median: median for numerical columns.
    - mode: most frequent value.
    - drop: remove rows containing missing values.
    """

    cleaned_df = df.copy()

    if strategy == "drop":
        return cleaned_df.dropna()

    for column in cleaned_df.columns:

        if cleaned_df[column].isnull().sum() == 0:
            continue

        if strategy == "auto":

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                fill_value = cleaned_df[column].median()
            else:
                mode_values = cleaned_df[column].mode()

                if mode_values.empty:
                    continue

                fill_value = mode_values.iloc[0]

        elif strategy == "mean":
            if not pd.api.types.is_numeric_dtype(cleaned_df[column]):
                raise ValueError(
                    f"Mean strategy cannot be used on '{column}'."
                )

            fill_value = cleaned_df[column].mean()

        elif strategy == "median":
            if not pd.api.types.is_numeric_dtype(cleaned_df[column]):
                raise ValueError(
                    f"Median strategy cannot be used on '{column}'."
                )

            fill_value = cleaned_df[column].median()

        elif strategy == "mode":
            mode_values = cleaned_df[column].mode()

            if mode_values.empty:
                continue

            fill_value = mode_values.iloc[0]

        else:
            raise ValueError("Invalid missing value strategy.")

        cleaned_df[column] = cleaned_df[column].fillna(fill_value)

    return cleaned_df

def remove_duplicates(df, keep="first"):
    """
    Remove duplicate rows without modifying
    the original DataFrame.

    keep:
    - first: Keep the first occurrence.
    - last: Keep the last occurrence.
    - False: Remove all duplicated occurrences.
    """

    cleaned_df = df.copy()

    if keep not in ["first", "last", False]:
        raise ValueError(
            "keep must be 'first', 'last', or False."
        )

    cleaned_df = cleaned_df.drop_duplicates(
        keep=keep
    )

    return cleaned_df

def handle_outliers(df):
    """
    Handle numerical outliers using IQR capping.

    Values below the lower bound are replaced
    with the lower bound.

    Values above the upper bound are replaced
    with the upper bound.
    """

    cleaned_df = df.copy()

    numerical_columns = cleaned_df.select_dtypes(
        include="number"
    ).columns

    for column in numerical_columns:

        Q1 = cleaned_df[column].quantile(0.25)
        Q3 = cleaned_df[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_bound = Q1 - (1.5 * IQR)
        upper_bound = Q3 + (1.5 * IQR)

        cleaned_df[column] = cleaned_df[column].clip(
            lower=lower_bound,
            upper=upper_bound
        )

    return cleaned_df

import re


def standardize_column_names(df):
    """
    Standardize column names into lowercase
    snake_case format.
    """

    cleaned_df = df.copy()

    standardized_columns = []

    for column in cleaned_df.columns:

        column_name = str(column).strip().lower()

        column_name = re.sub(
            r"[^a-z0-9]+",
            "_",
            column_name
        )

        column_name = column_name.strip("_")

        if not column_name:
            raise ValueError(
                "Column names cannot be empty after standardization."
            )

        standardized_columns.append(column_name)

    if len(set(standardized_columns)) != len(standardized_columns):
        raise ValueError(
            "Standardization creates duplicate column names."
        )

    cleaned_df.columns = standardized_columns

    return cleaned_df

def convert_data_types(df, column_types):
    """
    Convert dataset columns into specified data types.

    Example:
    {
        "Sales": "float",
        "Quantity": "int",
        "Order Date": "datetime"
    }
    """

    cleaned_df = df.copy()

    for column, data_type in column_types.items():

        if column not in cleaned_df.columns:
            raise ValueError(
                f"Column '{column}' does not exist."
            )

        try:
            if data_type == "datetime":
                cleaned_df[column] = pd.to_datetime(
                    cleaned_df[column],
                    errors="raise"
                )

            elif data_type == "int":
                cleaned_df[column] = pd.to_numeric(
                    cleaned_df[column],
                    errors="raise"
                ).astype("Int64")

            elif data_type == "float":
                cleaned_df[column] = pd.to_numeric(
                    cleaned_df[column],
                    errors="raise"
                ).astype(float)

            elif data_type == "str":
                cleaned_df[column] = cleaned_df[column].astype("string")

            elif data_type == "bool":
                cleaned_df[column] = cleaned_df[column].astype("bool")

            else:
                raise ValueError(
                    f"Unsupported data type: {data_type}"
                )

        except (ValueError, TypeError) as error:
            raise ValueError(
                f"Cannot convert column '{column}' to {data_type}: {error}"
            ) from error

    return cleaned_df
