
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from data_engineering.transformation.data_cleaner import (
    handle_missing_values,
    remove_duplicates,
    handle_outliers,
    standardize_column_names,
    convert_data_types
)

# Create sample dataset
data = {
    "Product": [
        "Laptop",
        "Mouse",
        None,
        "Keyboard",
        "Laptop"
    ],
    "Sales": [
        50000,
        800,
        1500,
        None,
        50000
    ]
}

df = pd.DataFrame(data)

# Preserve original dataset
original_df = df.copy()

# Display original dataset
print("\n===== ORIGINAL DATASET =====")
print(df)

# Handle missing values
cleaned_df = handle_missing_values(
    df,
    strategy="auto"
)

# Display cleaned dataset
print("\n===== CLEANED DATASET =====")
print(cleaned_df)

# Check missing values
print("\n===== MISSING VALUES AFTER CLEANING =====")
print(cleaned_df.isnull().sum())

# Verify original dataset is unchanged
print("\n===== ORIGINAL DATA PRESERVED =====")
print(df.equals(original_df))

# Test duplicate removal
print("\n===== DUPLICATE REMOVAL =====")

duplicate_cleaned_df = remove_duplicates(
    df,
    keep="first"
)

print("\nDataset Before Removing Duplicates:")
print(df)

print("\nDataset After Removing Duplicates:")
print(duplicate_cleaned_df)

print("\nOriginal Dataset Preserved:")
print(df.equals(original_df))

print("\nDuplicate Rows Remaining:")
print(duplicate_cleaned_df.duplicated().sum())

# Test outlier treatment
print("\n===== OUTLIER TREATMENT =====")

outlier_data = {
    "Product": [
        "Laptop",
        "Mouse",
        "Keyboard",
        "Monitor",
        "Phone",
        "Tablet"
    ],
    "Sales": [
        50000,
        800,
        2500,
        12000,
        1000000,
        15000
    ]
}

outlier_df = pd.DataFrame(outlier_data)

outlier_original_df = outlier_df.copy()

print("\nDataset Before Outlier Treatment:")
print(outlier_df)

outlier_cleaned_df = handle_outliers(outlier_df)

print("\nDataset After Outlier Treatment:")
print(outlier_cleaned_df)

print("\nOriginal Dataset Preserved:")
print(outlier_df.equals(outlier_original_df))

# Test column name standardization
print("\n===== COLUMN NAME STANDARDIZATION =====")

messy_data = {
    "Product Name": ["Laptop", "Mouse", "Keyboard"],
    "Total Sales": [50000, 800, 2500],
    "Customer-ID": [101, 102, 103],
    "Order Date!": ["2026-01-01", "2026-01-02", "2026-01-03"]
}

messy_df = pd.DataFrame(messy_data)

original_messy_df = messy_df.copy()

print("\nOriginal Column Names:")
print(messy_df.columns.tolist())

standardized_df = standardize_column_names(messy_df)

print("\nStandardized Column Names:")
print(standardized_df.columns.tolist())

print("\nOriginal Dataset Preserved:")
print(messy_df.equals(original_messy_df))

# Test data type conversion

type_data = {
    "Customer ID": ["101", "102", "103"],
    "Sales": ["50000.50", "800.00", "2500.75"],
    "Order Date": [
        "2026-01-01",
        "2026-01-02",
        "2026-01-03"
    ]
}

type_df = pd.DataFrame(type_data)
original_type_df = type_df.copy()

converted_df = convert_data_types(
    type_df,
    {
        "Customer ID": "int",
        "Sales": "float",
        "Order Date": "datetime"
    }
)

print("\n===== DATA TYPE CONVERSION =====")
print(converted_df)

print("\nConverted Data Types:")
print(converted_df.dtypes)

print("\nOriginal Dataset Preserved:")
print(type_df.equals(original_type_df))