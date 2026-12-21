
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from data_engineering.validation.data_quality import (
    analyze_missing_values,
    analyze_duplicates,
    analyze_outliers,
    analyze_data_types,
    analyze_unique_values,
    calculate_data_quality_score
)

# Sample dataset
data = {
    "Product": [
        "Laptop",
        "Mouse",
        None,
        "Keyboard",
        "Laptop",
        "Monitor",
        "Phone"
    ],

    "Sales": [
        50000,
        800,
        1500,
        2500,
        50000,
        12000,
        1000000
    ],

    "Quantity": [
        1, 2, 3, 4, 1, 2, 1
    ]
}

df = pd.DataFrame(data)


# Missing value analysis
print("\n===== MISSING VALUE ANALYSIS =====")
print(analyze_missing_values(df))


# Duplicate analysis
print("\n===== DUPLICATE ANALYSIS =====")
print(analyze_duplicates(df))


# Outlier analysis
print("\n===== OUTLIER ANALYSIS =====")
print(analyze_outliers(df))

# Data type analysis
print("\n===== DATA TYPE ANALYSIS =====")
print(analyze_data_types(df))

# Unique value analysis
print("\n===== UNIQUE VALUE ANALYSIS =====")
print(analyze_unique_values(df))

# Overall data quality score
print("\n===== OVERALL DATA QUALITY SCORE =====")
print(calculate_data_quality_score(df))