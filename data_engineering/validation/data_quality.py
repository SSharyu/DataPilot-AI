
import pandas as pd


def analyze_missing_values(df):
    """
    Analyze missing values in every dataset column.
    """

    missing_count = df.isnull().sum()

    missing_percentage = (
        df.isnull().sum() / len(df) * 100
    )

    missing_report = pd.DataFrame({
        "Column Name": df.columns,
        "Missing Count": missing_count.values,
        "Missing Percentage": missing_percentage.values
    })

    return missing_report

def analyze_duplicates(df):
    """
    Identify duplicate records in the dataset.
    """

    duplicate_count = df.duplicated().sum()

    total_rows = len(df)

    duplicate_percentage = (
        duplicate_count / total_rows * 100
        if total_rows > 0 else 0
    )

    duplicate_report = {
        "Total Rows": total_rows,
        "Duplicate Rows": int(duplicate_count),
        "Duplicate Percentage": float(round(duplicate_percentage, 2))
    }

    return duplicate_report

def analyze_outliers(df):
    """
    Detect potential outliers in numerical columns
    using the IQR method.
    """

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    outlier_results = []

    for column in numerical_columns:

        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_bound = Q1 - (1.5 * IQR)
        upper_bound = Q3 + (1.5 * IQR)

        outlier_count = (
            (df[column] < lower_bound) |
            (df[column] > upper_bound)
        ).sum()

        outlier_results.append({
            "Column Name": column,
            "Lower Bound": round(float(lower_bound), 2),
            "Upper Bound": round(float(upper_bound), 2),
            "Outlier Count": int(outlier_count)
        })

    return pd.DataFrame(outlier_results)

def analyze_data_types(df):
    """
    Analyze data types and basic column characteristics.
    """

    type_results = []

    for column in df.columns:

        data_type = str(df[column].dtype)

        unique_count = df[column].nunique()

        null_count = int(df[column].isnull().sum())

        type_results.append({
            "Column Name": column,
            "Data Type": data_type,
            "Unique Values": int(unique_count),
            "Missing Values": null_count
        })

    return pd.DataFrame(type_results)
def analyze_unique_values(df):
    """
    Analyze unique values and their frequencies
    in every dataset column.
    """

    unique_results = []

    for column in df.columns:

        unique_count = df[column].nunique()

        most_frequent = df[column].mode()

        if not most_frequent.empty:
            most_common_value = str(most_frequent.iloc[0])
            frequency = int(
                (df[column] == most_frequent.iloc[0]).sum()
            )
        else:
            most_common_value = "No values"
            frequency = 0

        unique_results.append({
            "Column Name": column,
            "Unique Values": int(unique_count),
            "Most Frequent Value": most_common_value,
            "Frequency": frequency
        })

    return pd.DataFrame(unique_results)
def calculate_data_quality_score(df):
    """
    Calculate an overall data quality score out of 100.
    """

    if df.empty or len(df.columns) == 0:
        raise ValueError("Dataset cannot be empty.")

    # 1. Missing value percentage
    total_cells = df.shape[0] * df.shape[1]

    missing_cells = df.isnull().sum().sum()

    missing_percentage = (
        missing_cells / total_cells
    ) * 100

    # 2. Duplicate percentage
    duplicate_percentage = (
        df.duplicated().sum() / len(df)
    ) * 100

    # 3. Outlier percentage
    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    total_numerical_cells = (
        len(df) * len(numerical_columns)
    )

    outlier_count = 0

    for column in numerical_columns:

        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        outlier_count += (
            (df[column] < lower_bound) |
            (df[column] > upper_bound)
        ).sum()

    outlier_percentage = (
        (outlier_count / total_numerical_cells) * 100
        if total_numerical_cells > 0 else 0
    )

    # 4. Calculate penalties
    missing_penalty = missing_percentage * 0.4
    duplicate_penalty = duplicate_percentage * 0.3
    outlier_penalty = outlier_percentage * 0.3

    # 5. Final score
    quality_score = max(
        0,
        100 - missing_penalty
        - duplicate_penalty
        - outlier_penalty
    )

    return {
        "Data Quality Score": round(float(quality_score), 2),
        "Missing Percentage": round(float(missing_percentage), 2),
        "Duplicate Percentage": round(float(duplicate_percentage), 2),
        "Outlier Percentage": round(float(outlier_percentage), 2)
    }