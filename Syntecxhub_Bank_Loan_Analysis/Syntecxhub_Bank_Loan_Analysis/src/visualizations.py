"""Visualization generation for the Bank Loan Analysis project."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / "outputs" / ".matplotlib"))

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

try:
    from data_cleaning import clean_data, load_data
except ModuleNotFoundError as exc:
    if exc.name != "data_cleaning":
        raise
    from src.data_cleaning import clean_data, load_data


CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"

sns.set_theme(style="whitegrid", palette="Set2")


def _save_chart(file_name: str) -> Path:
    """Save the active Matplotlib figure into the charts output folder."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    path = CHARTS_DIR / file_name
    plt.tight_layout()
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    return path


def loan_status_distribution(df: pd.DataFrame) -> Path:
    """Create loan status distribution bar chart."""
    plt.figure(figsize=(9, 5))
    order = df["loan_status"].value_counts().index
    sns.countplot(data=df, x="loan_status", order=order)
    plt.title("Loan Status Distribution")
    plt.xlabel("Loan Status")
    plt.ylabel("Number of Loans")
    plt.xticks(rotation=25, ha="right")
    return _save_chart("loan_status_distribution.png")


def monthly_loan_applications(df: pd.DataFrame) -> Path:
    """Create monthly loan applications trend chart."""
    monthly = df.groupby("issue_month").size().reset_index(name="applications")
    plt.figure(figsize=(12, 5))
    sns.lineplot(data=monthly, x="issue_month", y="applications", marker="o")
    plt.title("Monthly Loan Applications")
    plt.xlabel("Issue Month")
    plt.ylabel("Applications")
    plt.xticks(rotation=45, ha="right")
    return _save_chart("monthly_loan_applications.png")


def loan_amount_by_state(df: pd.DataFrame) -> Path:
    """Create funded loan amount by state chart."""
    state_amount = (
        df.groupby("addr_state", as_index=False)["loan_amnt"]
        .sum()
        .sort_values("loan_amnt", ascending=False)
        .head(15)
    )
    plt.figure(figsize=(11, 5))
    sns.barplot(data=state_amount, x="addr_state", y="loan_amnt")
    plt.title("Loan Amount by State")
    plt.xlabel("State")
    plt.ylabel("Total Loan Amount")
    plt.xticks(rotation=45, ha="right")
    return _save_chart("loan_amount_by_state.png")


def loan_purpose_analysis(df: pd.DataFrame) -> Path:
    """Create loan purpose analysis chart."""
    purpose = df["purpose"].value_counts().head(12).reset_index()
    purpose.columns = ["purpose", "loans"]
    plt.figure(figsize=(11, 6))
    sns.barplot(data=purpose, x="loans", y="purpose")
    plt.title("Loan Purpose Analysis")
    plt.xlabel("Number of Loans")
    plt.ylabel("Purpose")
    return _save_chart("loan_purpose_analysis.png")


def grade_analysis(df: pd.DataFrame) -> Path:
    """Create grade-level loan analysis chart."""
    grade = df.groupby(["grade", "loan_quality"]).size().reset_index(name="loans")
    plt.figure(figsize=(10, 5))
    sns.barplot(data=grade, x="grade", y="loans", hue="loan_quality")
    plt.title("Grade Analysis by Loan Quality")
    plt.xlabel("Grade")
    plt.ylabel("Number of Loans")
    return _save_chart("grade_analysis.png")


def interest_rate_distribution(df: pd.DataFrame) -> Path:
    """Create interest rate distribution histogram."""
    plt.figure(figsize=(10, 5))
    sns.histplot(df["int_rate"], bins=30, kde=True)
    plt.title("Interest Rate Distribution")
    plt.xlabel("Interest Rate (%)")
    plt.ylabel("Number of Loans")
    return _save_chart("interest_rate_distribution.png")


def good_vs_bad_loan_pie(df: pd.DataFrame) -> Path:
    """Create good vs bad loan share pie chart."""
    quality_counts = df["loan_quality"].value_counts()
    plt.figure(figsize=(7, 7))
    plt.pie(
        quality_counts,
        labels=quality_counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=sns.color_palette("Set2", len(quality_counts)),
    )
    plt.title("Good vs Bad Loan Share")
    return _save_chart("good_vs_bad_loan_pie.png")


def top_10_states_by_funded_amount(df: pd.DataFrame) -> Path:
    """Create top 10 states by funded amount chart."""
    top_states = (
        df.groupby("addr_state", as_index=False)["funded_amnt"]
        .sum()
        .sort_values("funded_amnt", ascending=False)
        .head(10)
    )
    plt.figure(figsize=(10, 5))
    sns.barplot(data=top_states, x="addr_state", y="funded_amnt")
    plt.title("Top 10 States by Funded Amount")
    plt.xlabel("State")
    plt.ylabel("Total Funded Amount")
    plt.xticks(rotation=45, ha="right")
    return _save_chart("top_10_states_by_funded_amount.png")


def generate_all_charts(df: pd.DataFrame) -> list[Path]:
    """Generate and save every chart required by the project brief."""
    return [
        loan_status_distribution(df),
        monthly_loan_applications(df),
        loan_amount_by_state(df),
        loan_purpose_analysis(df),
        grade_analysis(df),
        interest_rate_distribution(df),
        good_vs_bad_loan_pie(df),
        top_10_states_by_funded_amount(df),
    ]


def main() -> None:
    """Run chart generation as a standalone script."""
    raw_data = load_data()
    cleaned_data = clean_data(raw_data)
    chart_paths = generate_all_charts(cleaned_data)

    print("Charts generated:")
    for chart_path in chart_paths:
        print(f"- {chart_path}")


if __name__ == "__main__":
    main()
