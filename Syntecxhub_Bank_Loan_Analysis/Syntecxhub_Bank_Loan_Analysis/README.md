# Syntecxhub Bank Loan Analysis

A complete Python data analysis project for exploring bank loan performance, calculating business KPIs, classifying good and bad loans, and generating decision-ready insights.

## Project Overview

This project analyzes loan application and repayment data to understand lending trends, borrower behavior, repayment quality, and risk patterns. It includes reusable Python scripts, an executable Jupyter Notebook, generated charts, and business reports that make the project ready for internship submissions or GitHub portfolio use.

The included dataset uses public credit-loan fields such as `int.rate`, `log.annual.inc`, `installment`, `fico`, and `not.fully.paid`. The cleaning pipeline standardizes these into the requested analysis schema, including `loan_status`, `loan_amnt`, `funded_amnt`, `total_pymnt`, `issue_d`, `grade`, `annual_inc`, `addr_state`, `term`, and `int_rate` when possible.

## Features

- Loads loan data from `dataset/loan_data.csv`
- Handles missing values and duplicate records
- Standardizes column names and data types
- Converts interest rates into numeric percentage values
- Parses or derives issue dates for time-series analysis
- Classifies loans into Good Loans and Bad Loans
- Calculates key lending KPIs
- Generates all required visualizations into `outputs/charts`
- Creates a business insights report in `outputs/reports`
- Includes standalone scripts and a Jupyter Notebook workflow

## Project Structure

```text
Syntecxhub_Bank_Loan_Analysis/
├── dataset/
│   └── loan_data.csv
├── notebooks/
│   └── bank_loan_analysis.ipynb
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py
│   ├── kpi_analysis.py
│   ├── visualizations.py
│   └── insights.py
├── outputs/
│   ├── charts/
│   └── reports/
├── requirements.txt
└── README.md
```

## KPIs Calculated

- Total Loan Applications
- Total Funded Amount
- Total Amount Received
- Average Interest Rate
- Average Annual Income
- Good Loan Percentage
- Bad Loan Percentage

## Loan Classification Logic

Good Loans:

- Fully Paid
- Current

Bad Loans:

- Charged Off
- Default

For the bundled dataset, `not.fully.paid = 0` is mapped to `Fully Paid`, and `not.fully.paid = 1` is mapped to `Charged Off`.

## Visualizations

The project generates these charts:

- Loan status distribution
- Monthly loan applications
- Loan amount by state
- Loan purpose analysis
- Grade analysis
- Interest rate distribution
- Good vs Bad loan pie chart
- Top 10 states by funded amount

## Installation

1. Clone or download this repository.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

4. Install dependencies.

```bash
pip install -r requirements.txt
```

## How to Run

Run the complete pipeline:

```bash
python src/insights.py
```

Run individual steps:

```bash
python src/data_cleaning.py
python src/kpi_analysis.py
python src/visualizations.py
```

Open the notebook:

```bash
jupyter notebook notebooks/bank_loan_analysis.ipynb
```

## Libraries Used

- Python 3
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook

## Project Screenshots

Charts are saved in `outputs/charts/` after running the analysis pipeline. Recommended screenshots for GitHub:

- `outputs/charts/loan_status_distribution.png`
- `outputs/charts/good_vs_bad_loan_pie.png`
- `outputs/charts/loan_purpose_analysis.png`
- `outputs/charts/grade_analysis.png`

## Business Conclusion

This analysis helps identify overall lending volume, repayment quality, common borrowing purposes, interest rate distribution, and grade-level risk. The final insights report highlights the share of bad loans, the most common loan purposes, the highest funded regions where available, and the credit grades with the highest default rates.

Because the bundled dataset does not include actual state and issue-date fields, the pipeline clearly derives fallback values so all requested analysis views remain reproducible while preserving the raw dataset unchanged.
