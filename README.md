# 🚀 DataPilot AI

### Intelligent Data Engineering & Predictive Analytics Platform

DataPilot AI is a Python-based data engineering and analytics platform designed to transform raw datasets into clean, structured, and meaningful business insights.

The platform combines data ingestion, data quality assessment, automated cleaning, database integration, relationship discovery, and interactive analytics through a Streamlit interface.

## ✨ Current Features

### 1. Data Ingestion
- Upload CSV and Excel datasets.
- Load tables from SQLite databases.
- Preview uploaded datasets.
- Inspect database tables and schemas.

### 2. Data Quality Assessment
- Missing value detection.
- Duplicate record identification.
- Outlier detection using the IQR method.
- Data type analysis.
- Unique value analysis.
- Data quality score calculation.

### 3. Data Cleaning
- Handle missing values using different strategies.
- Remove duplicate records.
- Detect and handle outliers.
- Standardize column names.
- Convert data types.

### 4. Intelligent Recommendations
- Automatically identify data quality issues.
- Classify issues by severity.
- Generate actionable cleaning recommendations.

### 5. Relationship Discovery
- Discover potential relationships between database tables.
- Identify foreign key relationships.
- Validate relationships between columns.
- Detect unmatched records.

### 6. Multi-Table Data Integration
- Perform LEFT JOIN operations.
- Perform INNER JOIN operations.
- Combine related datasets for further analysis.

### 7. Interactive Application
- Streamlit-based user interface.
- Dataset exploration and analysis.
- Original and cleaned data previews.
- Download cleaned datasets in CSV and Excel formats.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / Interface | Streamlit |
| Data Processing | Pandas, NumPy |
| Database | SQLite, SQLAlchemy |
| Data Visualization | Plotly |
| File Handling | OpenPyXL |
| Testing | Pytest |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
DataPilot-AI/
│
├── app/
│   ├── main.py
│   ├── components/
│   └── pages/
│
├── data/
│   ├── processed/
│   └── samples/
│
├── data_engineering/
│   ├── ingestion/
│   ├── validation/
│   ├── transformation/
│   ├── recommendations/
│   └── relationships/
│
├── database/
│   └── connection.py
│
├── ai_engine/
├── ml_engine/
├── analytics/
├── reporting/
│
├── tests/
├── config/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/SSharyu/DataPilot-AI.git
```

### Step 2: Navigate to the project

```bash
cd DataPilot-AI
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the environment (Windows)

```powershell
.venv\Scripts\Activate
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the application

```bash
streamlit run app/main.py
```

The application will open in your browser.

## 🧪 Running Tests

Run the automated tests using:

```bash
python -m pytest tests/ -v
```

## 🔮 Future Enhancements

- AI-powered natural language data analysis.
- Gemini API integration.
- Natural language to SQL querying.
- Predictive analytics and automated machine learning.
- Explainable AI using SHAP.
- Interactive business intelligence dashboards.
- Automated PDF and Excel reports.
- Model monitoring and data drift detection.
- FastAPI backend and cloud deployment.

## 🎯 Project Objective

The objective of DataPilot AI is to simplify complex data engineering and analytics workflows by building an intelligent, user-friendly platform that helps users prepare, integrate, analyze, and eventually predict outcomes from their data.

## 👩‍💻 Author

**Sharyu Sawanand**

GitHub: [@SSharyu](https://github.com/SSharyu)

Project Repository: [DataPilot-AI](https://github.com/SSharyu/DataPilot-AI)

---

*DataPilot AI — Transforming Raw Data into Intelligent Insights.*