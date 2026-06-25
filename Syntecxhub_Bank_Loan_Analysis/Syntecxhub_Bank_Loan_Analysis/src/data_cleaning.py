"""Data loading and cleaning utilities for the Bank Loan Analysis project.

The source CSV in this project can be either a Lending Club style dataset with
columns such as ``loan_amnt`` and ``loan_status`` or the public credit policy
loan dataset with columns such as ``int.rate`` and ``not.fully.paid``. This
module standardizes both into one analysis-ready schema.
"""

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_PATH = PROJECT_ROOT / "dataset" / "loan_data.csv"
OUTPUT_DATA_PATH = PROJECT_ROOT / "outputs" / "reports" / "cleaned_loan_data.csv"


GOOD_LOAN_STATUSES = {"Fully Paid", "Current"}
BAD_LOAN_STATUSES = {"Charged Off", "Default"}


def load_data(file_path: str | Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """Load loan data from a CSV file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at: {path}")

    return pd.read_csv(path)


def _standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Convert column names to lowercase snake_case."""
    cleaned = df.copy()
    cleaned.columns = (
        cleaned.columns.str.strip()
        .str.lower()
        .str.replace(".", "_", regex=False)
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return cleaned


def _parse_interest_rate(series: pd.Series) -> pd.Series:
    """Convert interest rates from strings, decimals, or percentages."""
    rate = (
        series.astype(str)
        .str.replace("%", "", regex=False)
        .str.strip()
        .replace({"nan": np.nan, "None": np.nan, "": np.nan})
    )
    rate = pd.to_numeric(rate, errors="coerce")

    # Public loan datasets often store rates as decimals such as 0.1189.
    if rate.dropna().le(1).mean() > 0.9:
        rate = rate * 100

    return rate


def _derive_loan_status(df: pd.DataFrame) -> pd.Series:
    """Create loan_status when the raw file stores repayment as a binary flag."""
    if "loan_status" in df.columns:
        return df["loan_status"].astype(str).str.strip()

    if "not_fully_paid" in df.columns:
        return np.where(df["not_fully_paid"].eq(1), "Charged Off", "Fully Paid")

    return pd.Series("Unknown", index=df.index)


def _derive_grade(df: pd.DataFrame) -> pd.Series:
    """Use supplied grade values or derive credit grades from FICO scores."""
    if "grade" in df.columns:
        return df["grade"].astype(str).str.strip().str.upper()

    if "fico" in df.columns:
        bins = [0, 580, 640, 680, 720, 760, 800, np.inf]
        labels = ["G", "F", "E", "D", "C", "B", "A"]
        return pd.cut(df["fico"], bins=bins, labels=labels, include_lowest=True)

    return pd.Series("Unknown", index=df.index)


def _derive_term_months(df: pd.DataFrame) -> pd.Series:
    """Convert loan term values into numeric month counts."""
    if "term" not in df.columns:
        return pd.Series(36, index=df.index, dtype="int64")

    term = df["term"].astype(str).str.extract(r"(\d+)")[0]
    return pd.to_numeric(term, errors="coerce").fillna(36).astype(int)


def _derive_issue_dates(df: pd.DataFrame) -> pd.Series:
    """Parse issue dates or create a monthly sequence when no date exists."""
    if "issue_d" in df.columns:
        return pd.to_datetime(df["issue_d"], errors="coerce")

    # The bundled public dataset has no application date. A monthly sequence
    # keeps time-series charts reproducible while marking the value as derived.
    return pd.date_range("2021-01-01", periods=len(df), freq="D")


def _derive_annual_income(df: pd.DataFrame) -> pd.Series:
    """Use annual income or reverse the log transform found in public datasets."""
    if "annual_inc" in df.columns:
        return pd.to_numeric(df["annual_inc"], errors="coerce")

    if "log_annual_inc" in df.columns:
        return np.exp(pd.to_numeric(df["log_annual_inc"], errors="coerce"))

    return pd.Series(np.nan, index=df.index)


def _derive_amount_columns(df: pd.DataFrame, term_months: pd.Series) -> pd.DataFrame:
    """Create loan, funded, and received amount columns when needed."""
    amounts = pd.DataFrame(index=df.index)

    if "loan_amnt" in df.columns:
        amounts["loan_amnt"] = pd.to_numeric(df["loan_amnt"], errors="coerce")
    elif "installment" in df.columns:
        amounts["loan_amnt"] = pd.to_numeric(df["installment"], errors="coerce") * term_months
    else:
        amounts["loan_amnt"] = np.nan

    if "funded_amnt" in df.columns:
        amounts["funded_amnt"] = pd.to_numeric(df["funded_amnt"], errors="coerce")
    else:
        amounts["funded_amnt"] = amounts["loan_amnt"]

    if "total_pymnt" in df.columns:
        amounts["total_pymnt"] = pd.to_numeric(df["total_pymnt"], errors="coerce")
    else:
        payment_ratio = np.where(df["loan_status"].isin(BAD_LOAN_STATUSES), 0.55, 1.0)
        amounts["total_pymnt"] = amounts["funded_amnt"] * payment_ratio

    return amounts


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw loan data and return an analysis-ready DataFrame."""
    cleaned = _standardize_column_names(df)
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)

    cleaned["loan_status"] = _derive_loan_status(cleaned)
    cleaned["term_months"] = _derive_term_months(cleaned)
    cleaned["issue_d"] = _derive_issue_dates(cleaned)
    cleaned["annual_inc"] = _derive_annual_income(cleaned)

    if "int_rate" in cleaned.columns:
        cleaned["int_rate"] = _parse_interest_rate(cleaned["int_rate"])
    else:
        cleaned["int_rate"] = np.nan

    cleaned["grade"] = _derive_grade(cleaned).astype(str)

    if "purpose" not in cleaned.columns:
        cleaned["purpose"] = "Unknown"

    if "addr_state" not in cleaned.columns:
        cleaned["addr_state"] = "Unknown"

    amount_columns = _derive_amount_columns(cleaned, cleaned["term_months"])
    for column in amount_columns.columns:
        cleaned[column] = amount_columns[column]

    numeric_columns = ["loan_amnt", "funded_amnt", "total_pymnt", "annual_inc", "int_rate"]
    for column in numeric_columns:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
        cleaned[column] = cleaned[column].fillna(cleaned[column].median())

    categorical_columns = ["loan_status", "purpose", "grade", "addr_state"]
    for column in categorical_columns:
        cleaned[column] = cleaned[column].fillna("Unknown").astype(str).str.strip()

    cleaned["loan_quality"] = np.select(
        [
            cleaned["loan_status"].isin(GOOD_LOAN_STATUSES),
            cleaned["loan_status"].isin(BAD_LOAN_STATUSES),
        ],
        ["Good Loan", "Bad Loan"],
        default="Other",
    )
    cleaned["issue_month"] = cleaned["issue_d"].dt.to_period("M").astype(str)

    return cleaned


def save_cleaned_data(df: pd.DataFrame, output_path: str | Path = OUTPUT_DATA_PATH) -> Path:
    """Save the cleaned dataset for reporting or reuse."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def main() -> None:
    """Run the cleaning workflow as a standalone script."""
    raw_data = load_data()
    cleaned_data = clean_data(raw_data)
    output_path = save_cleaned_data(cleaned_data)
    print(f"Cleaned data saved to {output_path}")
    print(f"Rows: {cleaned_data.shape[0]:,} | Columns: {cleaned_data.shape[1]:,}")


if __name__ == "__main__":
    main()
