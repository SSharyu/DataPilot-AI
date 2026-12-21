import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from data_engineering.recommendations.recommendation_engine import (
    generate_data_quality_recommendations
)


def test_recommendation_engine():

    df = pd.DataFrame({
        "Product": [
            "Laptop",
            "Mouse",
            "Keyboard",
            "Monitor",
            "Laptop",
            "Tablet",
            "Printer",
            "Camera"
        ],
        "Sales": [
            50000,
            800,
            None,
            15000,
            50000,
            25000,
            12000,
            999999
        ],
        "Quantity": [
            2,
            5,
            3,
            2,
            2,
            None,
            1,
            2
        ],
        "Category": [
            "Electronics",
            "Accessories",
            "Accessories",
            "Electronics",
            "Electronics",
            "Electronics",
            "Electronics",
            "Electronics"
        ]
    })

    recommendations = generate_data_quality_recommendations(df)

    print("\n===== DATA QUALITY RECOMMENDATIONS =====")
    print(recommendations.to_string(index=False))

    assert not recommendations.empty

    assert "Missing Values" in recommendations["Issue"].values
    assert "Duplicate Records" in recommendations["Issue"].values
    assert "Potential Outliers" in recommendations["Issue"].values

    print("\nAll recommendation checks passed!")


if __name__ == "__main__":
    test_recommendation_engine()
