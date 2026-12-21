
import pandas as pd

from data_engineering.validation.data_quality import (
    analyze_missing_values,
    analyze_duplicates,
    analyze_outliers,
)


def generate_data_quality_recommendations(df):
    """
    Analyze a dataset and generate actionable
    data quality recommendations.

    Returns:
        pandas.DataFrame: List of detected issues
        and recommended actions.
    """

    if df is None or df.empty:
        raise ValueError("Dataset cannot be empty.")

    recommendations = []

    # 1. Missing value analysis
    missing_report = analyze_missing_values(df)

    for _, row in missing_report.iterrows():

        column = row["Column Name"]
        missing_count = int(row["Missing Count"])
        missing_percentage = float(row["Missing Percentage"])

        if missing_count > 0:

            if missing_percentage >= 50:
                severity = "High"
            elif missing_percentage >= 10:
                severity = "Medium"
            else:
                severity = "Low"

            if pd.api.types.is_numeric_dtype(df[column]):
                suggestion = (
                    "Consider median imputation for numerical data. "
                    "Review the distribution before choosing a strategy."
                )
            else:
                suggestion = (
                    "Consider mode imputation or an explicit "
                    "'Unknown' category, depending on the meaning "
                    "of the missing values."
                )

            recommendations.append({
                "Issue": "Missing Values",
                "Column": column,
                "Severity": severity,
                "Finding": (
                    f"{missing_count} missing values "
                    f"({missing_percentage:.2f}%)."
                ),
                "Recommendation": suggestion,
                "Suggested Action": "Handle Missing Values"
            })

    # 2. Duplicate record analysis
    duplicate_report = analyze_duplicates(df)

    duplicate_count = int(duplicate_report["Duplicate Rows"])
    duplicate_percentage = float(
        duplicate_report["Duplicate Percentage"]
    )

    if duplicate_count > 0:

        recommendations.append({
            "Issue": "Duplicate Records",
            "Column": "All Columns",
            "Severity": "High" if duplicate_percentage >= 10 else "Medium",
            "Finding": (
                f"{duplicate_count} duplicate records "
                f"({duplicate_percentage:.2f}%)."
            ),
            "Recommendation": (
                "Review duplicate records and remove accidental "
                "duplicates while preserving legitimate repeated transactions."
            ),
            "Suggested Action": "Remove Duplicates"
        })

    # 3. Outlier analysis
    outlier_report = analyze_outliers(df)

    if not outlier_report.empty:

        for _, row in outlier_report.iterrows():

            column = row["Column Name"]
            outlier_count = int(row["Outlier Count"])

            if outlier_count > 0:

                recommendations.append({
                    "Issue": "Potential Outliers",
                    "Column": column,
                    "Severity": "Medium",
                    "Finding": (
                        f"{outlier_count} potential outlier values detected."
                    ),
                    "Recommendation": (
                        "Investigate unusual values. Consider IQR-based "
                        "capping only when supported by business context."
                    ),
                    "Suggested Action": "Review Outliers"
                })

    # 4. Check constant columns
    for column in df.columns:

        if df[column].nunique(dropna=True) <= 1:

            recommendations.append({
                "Issue": "Constant Column",
                "Column": column,
                "Severity": "Low",
                "Finding": (
                    "This column contains only one unique value "
                    "or no non-missing values."
                ),
                "Recommendation": (
                    "Check whether this column is useful for analysis. "
                    "Consider removing it only if it has no business purpose."
                ),
                "Suggested Action": "Review Column"
            })

    # 5. Return recommendations
    columns = [
        "Issue",
        "Column",
        "Severity",
        "Finding",
        "Recommendation",
        "Suggested Action"
    ]

    return pd.DataFrame(recommendations, columns=columns)
