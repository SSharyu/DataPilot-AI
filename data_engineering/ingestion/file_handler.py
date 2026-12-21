
import pandas as pd
from io import BytesIO


MAX_FILE_SIZE = 200 * 1024 * 1024  # 200 MB


def validate_file(uploaded_file):
    """
    Validate uploaded file format and size.
    """

    if uploaded_file is None:
        raise ValueError("Please upload a file.")

    file_name = uploaded_file.name.lower()

    allowed_extensions = (".csv", ".xlsx")

    if not file_name.endswith(allowed_extensions):
        raise ValueError(
            "Unsupported file format. Upload CSV or XLSX."
        )

    if uploaded_file.size > MAX_FILE_SIZE:
        raise ValueError(
            "File size exceeds the maximum limit of 200 MB."
        )

    return True


def load_dataset(uploaded_file):
    """
    Read an uploaded CSV or Excel file into a Pandas DataFrame.
    """

    validate_file(uploaded_file)

    file_name = uploaded_file.name.lower()

    file_content = uploaded_file.getvalue()

    try:

        if file_name.endswith(".csv"):

            encodings = ["utf-8", "utf-8-sig", "cp1252", "latin1"]

            for encoding in encodings:
                try:
                    df = pd.read_csv(
                        BytesIO(file_content),
                        encoding=encoding,
                        low_memory=False
                    )
                    break

                except UnicodeDecodeError:
                    continue

            else:
                raise ValueError("Unable to decode the CSV file.")

        elif file_name.endswith(".xlsx"):

            df = pd.read_excel(
                BytesIO(file_content),
                engine="openpyxl"
            )

        else:
            raise ValueError("Unsupported file format.")

        if df.empty:
            raise ValueError("The uploaded file contains no data.")

        if len(df.columns) == 0:
            raise ValueError("No columns found in the dataset.")

        return df

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Unable to read the uploaded file: {error}"
        ) from error
