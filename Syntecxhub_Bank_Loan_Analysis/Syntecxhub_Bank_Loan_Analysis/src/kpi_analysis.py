"""KPI calculations for the Bank Loan Analysis project."""

from pathlib import Path

import pandas as pd

try:
    from data_cleaning import BAD_LOAN_STATUSES, GOOD_LOAN_STATUSES, clean_data, load_data
except ModuleNotFoundError as exc:  # Supports imports from notebooks as src.kpi_analysis.
    if exc.name != "data_cleaning":
        raise
    from src.data_cleaning import BAD_LOAN_STATUSES, GOOD_LOAN_STATUSES, clean_data, load_data


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KPI_OUTPUT_PATH = PROJECT_ROOT / "outputs" / "reports" / "kpi_summary.csv"


def calculate_kpis(df: pd.DataFrame) -> dict[str, float]:
    """Calculate headline business KPIs from cleaned loan data."""
    total_applications = len(df)
    good_loans = df["loan_status"].isin(GOOD_LOAN_STATUSES).sum()
    bad_loans = df["loan_status"].isin(BAD_LOAN_STATUSES).sum()

    return {
        "Total Loan Applications": total_applications,
        "Total Funded Amount": round(df["funded_amnt"].sum(), 2),
        "Total Amount Received": round(df["total_pymnt"].sum(), 2),
        "Average Interest Rate (%)": round(df["int_rate"].mean(), 2),
        "Average Annual Income": round(df["annual_inc"].mean(), 2),
        "Good Loan Percentage": round((good_loans / total_applications) * 100, 2),
        "Bad Loan Percentage": round((bad_loans / total_applications) * 100, 2),
    }


def kpis_to_dataframe(kpis: dict[str, float]) -> pd.DataFrame:
    """Convert KPI dictionary into a reporting-friendly table."""
    return pd.DataFrame({"KPI": kpis.keys(), "Value": kpis.values()})


def save_kpis(kpis: dict[str, float], output_path: str | Path = KPI_OUTPUT_PATH) -> Path:
    """Save KPI summary to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    kpis_to_dataframe(kpis).to_csv(path, index=False)
    return path


def main() -> None:
    """Run KPI calculations as a standalone script."""
    raw_data = load_data()
    cleaned_data = clean_data(raw_data)
    kpis = calculate_kpis(cleaned_data)
    output_path = save_kpis(kpis)

    print("Bank Loan KPI Summary")
    print(kpis_to_dataframe(kpis).to_string(index=False))
    print(f"\nKPI summary saved to {output_path}")


if __name__ == "__main__":
    main()
