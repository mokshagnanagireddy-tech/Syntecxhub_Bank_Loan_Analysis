"""Business insight generation for the Bank Loan Analysis project."""

from pathlib import Path

import pandas as pd

try:
    from data_cleaning import BAD_LOAN_STATUSES, clean_data, load_data, save_cleaned_data
    from kpi_analysis import calculate_kpis, save_kpis
    from visualizations import generate_all_charts
except ModuleNotFoundError as exc:
    if exc.name not in {"data_cleaning", "kpi_analysis", "visualizations"}:
        raise
    from src.data_cleaning import BAD_LOAN_STATUSES, clean_data, load_data, save_cleaned_data
    from src.kpi_analysis import calculate_kpis, save_kpis
    from src.visualizations import generate_all_charts


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = PROJECT_ROOT / "outputs" / "reports" / "business_insights.md"


def state_loan_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize funded amount and application volume by state."""
    return (
        df.groupby("addr_state", as_index=False)
        .agg(applications=("loan_status", "size"), funded_amount=("funded_amnt", "sum"))
        .sort_values("funded_amount", ascending=False)
    )


def purpose_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize most common loan purposes."""
    return (
        df.groupby("purpose", as_index=False)
        .agg(applications=("loan_status", "size"), funded_amount=("funded_amnt", "sum"))
        .sort_values("applications", ascending=False)
    )


def grade_default_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate default rate by loan grade."""
    grade_summary = (
        df.assign(is_bad_loan=df["loan_status"].isin(BAD_LOAN_STATUSES))
        .groupby("grade", as_index=False)
        .agg(applications=("loan_status", "size"), bad_loans=("is_bad_loan", "sum"))
    )
    grade_summary["bad_loan_rate"] = (
        grade_summary["bad_loans"] / grade_summary["applications"] * 100
    ).round(2)
    return grade_summary.sort_values("bad_loan_rate", ascending=False)


def generate_business_insights(df: pd.DataFrame) -> list[str]:
    """Create plain-English business insights from cleaned data."""
    kpis = calculate_kpis(df)
    states = state_loan_summary(df)
    purposes = purpose_summary(df)
    grades = grade_default_rates(df)

    top_state = states.iloc[0]
    top_purpose = purposes.iloc[0]
    riskiest_grade = grades.iloc[0]

    return [
        f"Total loan applications analyzed: {kpis['Total Loan Applications']:,}.",
        (
            f"Total funded amount is ${kpis['Total Funded Amount']:,.2f}, "
            f"while total amount received is ${kpis['Total Amount Received']:,.2f}."
        ),
        (
            f"{top_state['addr_state']} receives the highest funded amount "
            f"(${top_state['funded_amount']:,.2f})."
        ),
        (
            f"The most common loan purpose is {top_purpose['purpose']} "
            f"with {int(top_purpose['applications']):,} applications."
        ),
        f"Bad loans represent {kpis['Bad Loan Percentage']:.2f}% of all loans.",
        (
            f"Grade {riskiest_grade['grade']} has the highest bad loan rate "
            f"at {riskiest_grade['bad_loan_rate']:.2f}%."
        ),
        (
            "Where fields such as state, issue date, and amount are missing from the raw CSV, "
            "the project derives analysis-ready values so every required dashboard view can run."
        ),
    ]


def save_business_report(
    df: pd.DataFrame, output_path: str | Path = REPORT_PATH
) -> Path:
    """Save a Markdown report with KPIs and business insights."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    kpis = calculate_kpis(df)
    insights = generate_business_insights(df)
    grades = grade_default_rates(df)

    lines = [
        "# Bank Loan Business Insights",
        "",
        "## KPI Summary",
        "",
    ]
    lines.extend([f"- **{name}:** {value}" for name, value in kpis.items()])
    lines.extend(["", "## Key Insights", ""])
    lines.extend([f"- {insight}" for insight in insights])
    lines.extend(["", "## Grade Default Rates", ""])
    lines.extend(["| Grade | Applications | Bad Loans | Bad Loan Rate (%) |", "|---|---:|---:|---:|"])
    for row in grades.itertuples(index=False):
        lines.append(
            f"| {row.grade} | {row.applications:,} | {row.bad_loans:,} | {row.bad_loan_rate:.2f} |"
        )

    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main() -> None:
    """Run the complete analysis pipeline as a standalone script."""
    raw_data = load_data()
    cleaned_data = clean_data(raw_data)

    cleaned_path = save_cleaned_data(cleaned_data)
    kpi_path = save_kpis(calculate_kpis(cleaned_data))
    chart_paths = generate_all_charts(cleaned_data)
    report_path = save_business_report(cleaned_data)

    print(f"Cleaned data: {cleaned_path}")
    print(f"KPI summary: {kpi_path}")
    print(f"Business report: {report_path}")
    print("Charts:")
    for chart_path in chart_paths:
        print(f"- {chart_path}")


if __name__ == "__main__":
    main()
