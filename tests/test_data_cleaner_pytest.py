
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from data_engineering.transformation.data_cleaner import (
    handle_missing_values,
    remove_duplicates,
    handle_outliers,
    standardize_column_names,
    convert_data_types
)


def test_handle_missing_values():
    df = pd.DataFrame({
        "Product": ["Laptop", None, "Mouse"],
        "Sales": [50000, None, 800]
    })

    cleaned = handle_missing_values(df)

    assert cleaned.isnull().sum().sum() == 0
    assert df.isnull().sum().sum() == 2


def test_remove_duplicates():
    df = pd.DataFrame({
        "Product": ["Laptop", "Mouse", "Laptop"],
        "Sales": [50000, 800, 50000]
    })

    cleaned = remove_duplicates(df)

    assert len(cleaned) == 2
    assert cleaned.duplicated().sum() == 0
    assert len(df) == 3


def test_handle_outliers():
    df = pd.DataFrame({
        "Sales": [10, 20, 30, 40, 1000]
    })

    cleaned = handle_outliers(df)

    assert cleaned["Sales"].max() < 1000
    assert df["Sales"].max() == 1000


def test_standardize_column_names():
    df = pd.DataFrame({
        "Product Name": ["Laptop"],
        "Total Sales": [50000]
    })

    cleaned = standardize_column_names(df)

    assert list(cleaned.columns) == [
        "product_name",
        "total_sales"
    ]


def test_convert_data_types():
    df = pd.DataFrame({
        "Customer ID": ["101", "102"],
        "Sales": ["500.50", "800.00"]
    })

    cleaned = convert_data_types(
        df,
        {
            "Customer ID": "int",
            "Sales": "float"
        }
    )

    assert str(cleaned["Customer ID"].dtype) == "Int64"
    assert cleaned["Sales"].dtype == "float64"
    assert str(df["Customer ID"].dtype) in ["object", "str", "string"]


def test_invalid_column_name():
    df = pd.DataFrame({
        "Product": ["Laptop"]
    })

    with pytest.raises(ValueError):
        convert_data_types(
            df,
            {"Unknown Column": "int"}
        )


def test_invalid_data_conversion():
    df = pd.DataFrame({
        "Sales": ["abc", "xyz"]
    })

    with pytest.raises(ValueError):
        convert_data_types(
            df,
            {"Sales": "float"}
        )


def test_duplicate_column_names_after_standardization():
    df = pd.DataFrame({
        "Product Name": ["Laptop"],
        "Product-Name": ["Mouse"]
    })

    with pytest.raises(ValueError):
        standardize_column_names(df)


def test_invalid_missing_value_strategy():
    df = pd.DataFrame({
        "Product": ["Laptop", None]
    })

    with pytest.raises(ValueError):
        handle_missing_values(
            df,
            strategy="invalid"
        )
