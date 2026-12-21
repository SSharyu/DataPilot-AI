import sys
import hashlib
from pathlib import Path
from io import BytesIO

import streamlit as st
import plotly.express as px

from sqlalchemy import MetaData, Table, select

# --------------------------------------------------
# PROJECT IMPORTS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from data_engineering.ingestion.file_handler import load_dataset

from database.connection import (
    create_database_connection,
    get_database_tables,
    get_table_schema,
    load_table_as_dataframe,
)

from data_engineering.recommendations.recommendation_engine import (
    generate_data_quality_recommendations,
)

from data_engineering.transformation.data_cleaner import (
    handle_missing_values,
    remove_duplicates,
    handle_outliers,
    standardize_column_names,
)

from data_engineering.validation.data_quality import (
    analyze_missing_values,
    analyze_duplicates,
    analyze_outliers,
    analyze_data_types,
    analyze_unique_values,
    calculate_data_quality_score,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="📊",
    layout="wide",
)


# --------------------------------------------------
# APPLICATION HEADING
# --------------------------------------------------

st.title("🚀 DataPilot AI")

st.subheader(
    "Intelligent Data Engineering & Predictive Analytics Platform"
)

st.write(
    "Transform your raw data into meaningful business insights "
    "using AI, Machine Learning, and Data Analytics."
)

st.divider()


# --------------------------------------------------
# PLATFORM FEATURES
# --------------------------------------------------

st.header("What can DataPilot AI do?")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("📂 Data Management")
    st.write("Upload and explore your datasets.")

with col2:
    st.subheader("🤖 AI Analytics")
    st.write("Discover patterns and generate AI insights.")

with col3:
    st.subheader("📈 Predictive Analytics")
    st.write("Build machine learning models and predictions.")

st.divider()


# --------------------------------------------------
# DATASET UPLOAD
# --------------------------------------------------

st.header("Start Your Data Analysis")

uploaded_file = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx"],
    help="Maximum file size: 200 MB",
)


# --------------------------------------------------
# SQLITE DATABASE CONNECTION
# --------------------------------------------------

st.divider()
st.header("🗄️ Database Management")

st.write(
    "Connect to an existing SQLite database, discover its tables, "
    "inspect table schemas and preview records."
)

default_database_path = "data/samples/datapilot_test.db"

database_path_input = st.text_input(
    "SQLite database file path",
    value=default_database_path,
    help=(
        "Enter a path relative to the DataPilot-AI project folder "
        "or an absolute path to an existing .db or .sqlite file."
    ),
)

connect_database = st.button(
    "Connect to SQLite Database",
    type="primary",
)

# Clear previously loaded table data when the user requests a new connection.
if connect_database:
    st.session_state.pop("database_df", None)
    st.session_state.pop("database_source_id", None)

    candidate_path = Path(database_path_input).expanduser()

    if not candidate_path.is_absolute():
        candidate_path = PROJECT_ROOT / candidate_path

    candidate_path = candidate_path.resolve()

    if not candidate_path.is_file():
        st.error(
            f"Database file not found: {candidate_path}. "
            "Run the SQLite database test first or enter a valid path."
        )
        st.session_state.pop("connected_sqlite_path", None)
    else:
        st.session_state["connected_sqlite_path"] = str(candidate_path)

connected_sqlite_path = st.session_state.get("connected_sqlite_path")

if connected_sqlite_path:
    current_input_path = Path(database_path_input).expanduser()

    if not current_input_path.is_absolute():
        current_input_path = PROJECT_ROOT / current_input_path

    current_input_path = str(current_input_path.resolve())

    if current_input_path == connected_sqlite_path:
        database_engine = None

        try:
            with st.spinner("Connecting to SQLite database..."):
                database_url = (
                    f"sqlite:///{Path(connected_sqlite_path).as_posix()}"
                )
                database_engine = create_database_connection(database_url)
                database_tables = get_database_tables(database_engine)

            st.success("SQLite database connected successfully!")

            if not database_tables:
                st.info(
                    "The connected database does not contain any tables."
                )
                st.session_state.pop("database_df", None)
                st.session_state.pop("database_source_id", None)

            else:
                st.subheader("Available Database Tables")

                selected_table = st.selectbox(
                    "Select a table to inspect",
                    options=database_tables,
                    key="selected_sqlite_table",
                )

                if selected_table:
                    st.subheader(f"Schema: {selected_table}")

                    table_schema = get_table_schema(
                        database_engine,
                        selected_table,
                    )

                    st.dataframe(
                        table_schema,
                        width="stretch",
                        hide_index=True,
                    )

                    # Load the selected table for the shared analytics pipeline.
                    with st.spinner(
                        f"Loading table '{selected_table}' for analysis..."
                    ):
                        database_df = load_table_as_dataframe(
                            database_engine,
                            selected_table,
                        )

                    database_source_id = (
                        f"{connected_sqlite_path}::{selected_table}"
                    )

                    # Keep a copy in session state so it remains available
                    # after Streamlit reruns the application.
                    st.session_state["database_df"] = database_df.copy()
                    st.session_state["database_source_id"] = (
                        database_source_id
                    )

                    st.subheader(f"Data Preview: {selected_table}")
                    st.caption(
                        "Showing up to 100 rows. Database data is read only."
                    )

                    st.dataframe(
                        database_df.head(100),
                        width="stretch",
                        hide_index=True,
                    )

                    st.success(
                        f"Loaded {len(database_df):,} rows and "
                        f"{len(database_df.columns):,} columns "
                        "for analytics."
                    )

        except Exception as error:
            st.error(f"Database operation failed: {error}")
            st.session_state.pop("database_df", None)
            st.session_state.pop("database_source_id", None)

        finally:
            if database_engine is not None:
                database_engine.dispose()

    else:
        st.info(
            "The database path has changed. Click "
            "'Connect to SQLite Database' to connect to the new file."
        )
        st.session_state.pop("database_df", None)
        st.session_state.pop("database_source_id", None)


# --------------------------------------------------
# SELECT THE ACTIVE DATA SOURCE
# --------------------------------------------------

# If a file is uploaded, use it. Otherwise, use the selected SQLite table.
# Both sources then pass through the same analytics and cleaning pipeline.

data_available = (
    uploaded_file is not None
    or st.session_state.get("database_df") is not None
)

if data_available:

    try:

        # --------------------------------------------------
        # LOAD DATASET
        # --------------------------------------------------

        with st.spinner("Processing your dataset..."):

            if uploaded_file is not None:
                df = load_dataset(uploaded_file)

                file_content = uploaded_file.getvalue()
                file_hash = hashlib.sha256(file_content).hexdigest()

                file_id = f"{uploaded_file.name}_{file_hash}"
                source_name = uploaded_file.name

            else:
                df = st.session_state["database_df"].copy()

                file_id = st.session_state["database_source_id"]
                selected_table_name = file_id.split("::")[-1]
                source_name = f"SQLite database table: {selected_table_name}"

        # --------------------------------------------------
        # STORE ORIGINAL AND CLEANED DATASETS
        # --------------------------------------------------

        if st.session_state.get("active_file_id") != file_id:
            st.session_state["active_file_id"] = file_id
            st.session_state["original_df"] = df.copy()
            st.session_state["cleaned_df"] = df.copy()

        original_df = st.session_state["original_df"].copy()
        cleaned_df = st.session_state["cleaned_df"].copy()

        st.success(f"Dataset loaded successfully: {source_name}")

        # --------------------------------------------------
        # DATASET OVERVIEW
        # --------------------------------------------------

        st.subheader("📊 Dataset Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", f"{original_df.shape[0]:,}")
        col2.metric("Total Columns", f"{original_df.shape[1]:,}")
        col3.metric(
            "Missing Values",
            f"{original_df.isna().sum().sum():,}",
        )

        st.divider()

        # --------------------------------------------------
        # ORIGINAL DATASET PREVIEW
        # --------------------------------------------------

        st.subheader("📋 Original Dataset Preview")

        st.dataframe(
            original_df.head(10),
            width="stretch",
        )

        # --------------------------------------------------
        # COLUMN INFORMATION
        # --------------------------------------------------

        st.subheader("Column Information")

        column_info = original_df.dtypes.astype(str).reset_index()
        column_info.columns = ["Column Name", "Data Type"]

        st.dataframe(
            column_info,
            width="stretch",
            hide_index=True,
        )

        st.divider()

        # --------------------------------------------------
        # DATA QUALITY DASHBOARD
        # --------------------------------------------------

        st.header("🔍 Data Quality Dashboard")

        st.write(
            "Analyze the quality, consistency and reliability "
            "of your selected dataset."
        )

        with st.spinner("Analyzing data quality..."):
            quality_report = calculate_data_quality_score(original_df)
            missing_report = analyze_missing_values(original_df)
            duplicate_report = analyze_duplicates(original_df)
            outlier_report = analyze_outliers(original_df)
            data_type_report = analyze_data_types(original_df)
            unique_report = analyze_unique_values(original_df)

        # --------------------------------------------------
        # OVERALL DATA QUALITY SCORE
        # --------------------------------------------------

        st.subheader("Overall Data Quality Score")

        score = quality_report["Data Quality Score"]

        col1, col2 = st.columns([1, 2])

        with col1:
            st.metric("Quality Score", f"{score}/100")

        with col2:
            st.progress(min(max(score, 0), 100) / 100)

            if score >= 90:
                st.success("Excellent data quality")
            elif score >= 75:
                st.info("Good data quality")
            elif score >= 50:
                st.warning("Moderate data quality")
            else:
                st.error("Poor data quality")

        # --------------------------------------------------
        # QUALITY METRICS
        # --------------------------------------------------

        st.subheader("Quality Metrics")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Missing Values",
            f'{quality_report["Missing Percentage"]}%',
        )
        col2.metric(
            "Duplicate Rows",
            f'{duplicate_report["Duplicate Percentage"]}%',
        )
        col3.metric(
            "Outlier Cells",
            f'{quality_report["Outlier Percentage"]}%',
        )

        # --------------------------------------------------
        # INTERACTIVE DATA QUALITY CHARTS
        # --------------------------------------------------

        st.divider()
        st.subheader("📊 Interactive Quality Visualizations")

        st.write("**1. Missing Values by Column**")

        missing_chart = px.bar(
            missing_report,
            x="Column Name",
            y="Missing Count",
            color="Missing Count",
            title="Missing Values Distribution",
            text="Missing Count",
            color_continuous_scale="Reds",
        )

        missing_chart.update_layout(
            xaxis_title="Dataset Columns",
            yaxis_title="Number of Missing Values",
        )

        st.plotly_chart(missing_chart, width="stretch")

        st.write("**2. Duplicate vs Unique Records**")

        total_rows = duplicate_report["Total Rows"]
        duplicate_rows = duplicate_report["Duplicate Rows"]
        unique_rows = total_rows - duplicate_rows

        duplicate_chart = px.pie(
            names=["Unique Rows", "Duplicate Rows"],
            values=[unique_rows, duplicate_rows],
            title="Dataset Record Distribution",
            hole=0.45,
        )

        st.plotly_chart(duplicate_chart, width="stretch")

        st.write("**3. Outliers by Numerical Column**")

        if not outlier_report.empty:
            outlier_chart = px.bar(
                outlier_report,
                x="Column Name",
                y="Outlier Count",
                color="Outlier Count",
                title="Numerical Outlier Distribution",
                text="Outlier Count",
                color_continuous_scale="Oranges",
            )

            st.plotly_chart(outlier_chart, width="stretch")
        else:
            st.info(
                "No numerical columns available for outlier analysis."
            )

        # --------------------------------------------------
        # DETAILED DATA QUALITY ANALYSIS
        # --------------------------------------------------

        st.divider()
        st.subheader("1. Missing Value Analysis")

        st.dataframe(
            missing_report,
            width="stretch",
            hide_index=True,
        )

        st.divider()
        st.subheader("2. Duplicate Record Analysis")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", duplicate_report["Total Rows"])
        col2.metric("Duplicate Rows", duplicate_report["Duplicate Rows"])
        col3.metric(
            "Duplicate Percentage",
            f'{duplicate_report["Duplicate Percentage"]}%',
        )

        st.divider()
        st.subheader("3. Outlier Detection")

        if not outlier_report.empty:
            st.dataframe(
                outlier_report,
                width="stretch",
                hide_index=True,
            )
        else:
            st.info(
                "No numerical columns available for outlier analysis."
            )

        st.divider()
        st.subheader("4. Data Type Analysis")

        st.dataframe(
            data_type_report,
            width="stretch",
            hide_index=True,
        )

        st.divider()
        st.subheader("5. Unique Value Analysis")

        st.dataframe(
            unique_report,
            width="stretch",
            hide_index=True,
        )

        st.caption(
            "The quality score is a project-defined heuristic based on "
            "missing values, duplicate records and potential outliers."
        )

        # --------------------------------------------------
        # AUTOMATED DATA QUALITY RECOMMENDATIONS
        # --------------------------------------------------

        st.divider()
        st.header("🧠 AI Data Quality Recommendations")

        st.write(
            "DataPilot AI automatically identifies data quality issues "
            "and recommends suitable actions."
        )

        try:
            recommendations = generate_data_quality_recommendations(
                original_df
            )

            if recommendations.empty:
                st.success(
                    "Excellent! No data quality issues requiring "
                    "recommendations were detected."
                )
            else:
                st.metric("Total Recommendations", len(recommendations))

                severity_counts = recommendations["Severity"].value_counts()

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "High Severity",
                    int(severity_counts.get("High", 0)),
                )
                col2.metric(
                    "Medium Severity",
                    int(severity_counts.get("Medium", 0)),
                )
                col3.metric(
                    "Low Severity",
                    int(severity_counts.get("Low", 0)),
                )

                st.subheader("Recommended Actions")

                for _, row in recommendations.iterrows():
                    severity = row["Severity"]

                    with st.expander(
                        f"{row['Issue']} | {row['Column']} | {severity}"
                    ):
                        st.write("**Finding:**")
                        st.write(row["Finding"])

                        st.write("**Recommendation:**")
                        st.write(row["Recommendation"])

                        st.write("**Suggested Action:**")
                        st.write(row["Suggested Action"])

        except Exception as error:
            st.error(
                f"Unable to generate recommendations: {error}"
            )

        # --------------------------------------------------
        # DATA CLEANING ENGINE
        # --------------------------------------------------

        st.divider()
        st.header("🧹 Data Cleaning Engine")

        st.write(
            "Select the cleaning operations you want to apply "
            "to your dataset."
        )

        with st.form("data_cleaning_form"):
            fill_missing = st.checkbox(
                "Handle missing values automatically",
                value=True,
            )

            remove_duplicate_rows = st.checkbox(
                "Remove duplicate rows",
                value=True,
            )

            treat_outliers = st.checkbox(
                "Handle numerical outliers using IQR capping",
                value=False,
            )

            standardize_names = st.checkbox(
                "Standardize column names",
                value=True,
            )

            apply_cleaning = st.form_submit_button(
                "Apply Data Cleaning",
                type="primary",
            )

        if apply_cleaning:
            try:
                result_df = original_df.copy()

                with st.spinner("Cleaning your dataset..."):
                    if fill_missing:
                        result_df = handle_missing_values(
                            result_df,
                            strategy="auto",
                        )

                    if remove_duplicate_rows:
                        result_df = remove_duplicates(result_df)

                    if treat_outliers:
                        result_df = handle_outliers(result_df)

                    if standardize_names:
                        result_df = standardize_column_names(result_df)

                st.session_state["cleaned_df"] = result_df.copy()
                cleaned_df = result_df.copy()

                st.success(
                    "Your dataset has been cleaned successfully!"
                )

            except Exception as error:
                st.error(f"Data cleaning failed: {error}")

        cleaned_df = st.session_state["cleaned_df"].copy()

        # --------------------------------------------------
        # ORIGINAL VS CLEANED DATASET COMPARISON
        # --------------------------------------------------

        st.divider()
        st.header("📈 Data Cleaning Impact Analysis")

        st.write(
            "Compare your dataset before and after cleaning "
            "to understand the improvements."
        )

        cleaned_quality_report = calculate_data_quality_score(cleaned_df)
        cleaned_duplicate_report = analyze_duplicates(cleaned_df)

        original_missing = int(original_df.isna().sum().sum())
        cleaned_missing = int(cleaned_df.isna().sum().sum())

        original_duplicates = duplicate_report["Duplicate Rows"]
        cleaned_duplicates = cleaned_duplicate_report["Duplicate Rows"]

        original_score = quality_report["Data Quality Score"]
        cleaned_score = cleaned_quality_report["Data Quality Score"]

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Dataset")

            st.metric("Total Rows", f"{original_df.shape[0]:,}")
            st.metric("Missing Values", f"{original_missing:,}")
            st.metric("Duplicate Rows", f"{original_duplicates:,}")
            st.metric("Data Quality Score", f"{original_score}/100")

        with col2:
            st.subheader("Cleaned Dataset")

            st.metric(
                "Total Rows",
                f"{cleaned_df.shape[0]:,}",
                delta=f"{cleaned_df.shape[0] - original_df.shape[0]:+,} rows",
            )
            st.metric(
                "Missing Values",
                f"{cleaned_missing:,}",
                delta=f"{original_missing - cleaned_missing:,} removed",
                delta_color="normal",
            )
            st.metric(
                "Duplicate Rows",
                f"{cleaned_duplicates:,}",
                delta=f"{original_duplicates - cleaned_duplicates:,} removed",
                delta_color="normal",
            )
            st.metric(
                "Data Quality Score",
                f"{cleaned_score}/100",
                delta=f"{cleaned_score - original_score:+.2f} points",
                delta_color="normal",
            )

        # --------------------------------------------------
        # QUALITY SCORE COMPARISON CHART
        # --------------------------------------------------

        st.divider()
        st.subheader("Data Quality Improvement")

        comparison_chart = px.bar(
            x=["Original Dataset", "Cleaned Dataset"],
            y=[original_score, cleaned_score],
            color=["Original Dataset", "Cleaned Dataset"],
            title="Before vs After Cleaning Quality Score",
            labels={
                "x": "Dataset",
                "y": "Quality Score",
            },
            range_y=[0, 100],
            text=[
                f"{original_score}",
                f"{cleaned_score}",
            ],
        )

        comparison_chart.update_layout(showlegend=False)

        st.plotly_chart(comparison_chart, width="stretch")

        st.caption(
            "Quality scores use DataPilot AI's project-defined heuristic. "
            "An improvement is not guaranteed for every cleaning operation."
        )

        # --------------------------------------------------
        # CLEANED DATASET PREVIEW
        # --------------------------------------------------

        st.divider()
        st.subheader("✨ Cleaned Dataset Preview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Rows After Cleaning",
            f"{cleaned_df.shape[0]:,}",
            delta=cleaned_df.shape[0] - original_df.shape[0],
        )
        col2.metric(
            "Columns After Cleaning",
            f"{cleaned_df.shape[1]:,}",
        )
        col3.metric(
            "Missing Values Remaining",
            f"{cleaned_df.isna().sum().sum():,}",
        )

        st.dataframe(
            cleaned_df.head(10),
            width="stretch",
        )

        # --------------------------------------------------
        # DOWNLOAD CLEANED DATASET
        # --------------------------------------------------

        st.divider()
        st.subheader("⬇️ Download Cleaned Dataset")

        csv_data = cleaned_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        excel_buffer = BytesIO()

        cleaned_df.to_excel(
            excel_buffer,
            index=False,
            engine="openpyxl",
        )

        safe_source_name = (
            source_name.replace(" ", "_")
            .replace(":", "")
            .replace("/", "_")
            .replace("\\", "_")
        )

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"datapilot_cleaned_{safe_source_name}.csv",
                mime="text/csv",
            )

        with col2:
            st.download_button(
                label="Download Excel",
                data=excel_buffer.getvalue(),
                file_name=f"datapilot_cleaned_{safe_source_name}.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
            )

        st.caption(f"Data source: {source_name}")

    except Exception as error:
        st.error(f"Dataset processing failed: {error}")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "DataPilot AI | Intelligent Data Engineering & Predictive Analytics"
)
