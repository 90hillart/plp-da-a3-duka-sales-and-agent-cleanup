# PLP Data Analysis Assignment 3 — Duka Sales and Agent Cleanup

**Student:** Hillary Wekesa  wanjala
**GitHub:** [90hillart](https://github.com/90hillart)  
**Cohort:** 1 Million Devs for Africa Data Analysis Cohort  
**Repository:** `plp-da-a3-duka-sales-and-agent-cleanup`

## Project Overview

This project combines two practical data-analysis engagements using Python, pandas and NumPy.

### Engagement 1: Duka Electronics Sales Analysis

Duka Electronics requires an analysis of its sales performance for the first half of 2026 (January–June). The analysis examines 1,000 sales orders generated using the assignment's original random seed of `2026`.

The exploration investigates branch performance, product performance, weekday versus weekend sales, monthly revenue trends and Premium Online orders from Nairobi and Mombasa.

The analysis also produces an Excel workbook containing branch revenue calculations, a region lookup and a branch-by-channel revenue summary.

### Engagement 2: Mobile-Money Agent Data Cleaning

The second engagement focuses on auditing and cleaning an unreliable mobile-money transaction dataset.

The original generator uses random seed `44` and creates an agent register containing 20 agents and a transaction dataset containing 612 rows, including 12 deliberately appended duplicate records.

The cleaning pipeline identifies and addresses duplicate transactions, inconsistent transaction labels, missing or invalid amounts, inconsistent date formats, suspicious high-value transactions and references to unknown agents.

The cleaned transactions are merged with the agent register and summarised by county, transaction type and week.

## Repository Structure

```text
plp-da-a3-duka-sales-and-agent-cleanup/
│
├── README.md
├── generate_data.py
├── requirements.txt
│
├── duka_sales_exploration.ipynb
├── agent_cleanup.ipynb
│
├── cleaning_pipeline.py
│
├── excel/
│   └── duka_branch_summary.xlsx
│
└── outputs/
    ├── premium_online_coast_capital.csv
    └── agent_transactions_clean.csv
```

Raw generated CSV files are not committed to the repository. They are recreated locally by running the data-generation script.

## Technologies Used

- Python
- pandas
- NumPy
- Jupyter Notebook
- Matplotlib
- openpyxl
- Microsoft Excel

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/90hillart/plp-da-a3-duka-sales-and-agent-cleanup.git

cd plp-da-a3-duka-sales-and-agent-cleanup
```

Create and activate a virtual environment.

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required libraries:

```bash
pip install -r requirements.txt
```

## Data Generation

Both datasets are generated using the original assignment generators, with their specified random seeds preserved.

Run:

```bash
python generate_data.py
```

The script creates the following raw datasets in the repository root:

| File | Description |
|---|---|
| `duka_sales.csv` | 1,000 Duka Electronics sales orders |
| `agents.csv` | Mobile-money agent register |
| `agent_transactions.csv` | Raw mobile-money transaction records |

The Duka generator uses seed `2026`, while the agent generator uses seed `44`.

## Engagement 1: Running the Duka Sales Analysis

Open:

```text
duka_sales_exploration.ipynb
```

Run all cells from top to bottom.

The notebook covers:

1. Initial data inspection, including shape, data types, missing values, date range and categories.
2. Feature engineering: revenue, month, weekday, weekend indicator and price band.
3. Branch ranking by revenue and order volume.
4. Product ranking by revenue and units sold.
5. Comparison of weekday and weekend sales.
6. Identification of the best and worst revenue months.
7. Filtering and exporting Premium Online orders from Nairobi and Mombasa.
8. Validation of the Excel branch and channel summaries against pandas calculations.

### Duka Executive Summary

The analysis of the 1,000 generated orders produced the following findings:

- Duka Electronics recorded total sales revenue of **KES 71,792,500** during the January–June 2026 review period.
- Nairobi was the leading branch, generating **KES 26,106,100** from **376 orders**.
- Laptops generated the highest product revenue at **KES 41,535,000**, while tablets recorded the highest unit sales at **691 units**.
- April was the strongest sales month, recording revenue of **KES 13,518,300**.
- The Premium Online filter identified **83 orders** from Nairobi and Mombasa, with combined revenue of **KES 10,218,000**.

These findings provide management with a concise overview of sales performance, product contribution, branch performance and premium online demand.

### Duka Deliverables

| Deliverable | Description |
|---|---|
| `duka_sales_exploration.ipynb` | Complete sales exploration and business interpretation |
| `outputs/premium_online_coast_capital.csv` | Filtered Premium Online orders from Nairobi and Mombasa |
| `excel/duka_branch_summary.xlsx` | Branch revenue and branch-by-channel summary |

## Engagement 2: Running the Agent Data Cleanup

Open:

```text
agent_cleanup.ipynb
```

Run all cells from top to bottom after generating the raw datasets.

The notebook imports the reusable function from:

```text
cleaning_pipeline.py
```

The function:

```python
clean_agent_data(txns, agents)
```

returns:

```python
clean_df, log
```

The cleaning process includes:

1. Auditing the raw transaction and agent datasets.
2. Identifying and removing duplicate transaction IDs.
3. Standardising transaction types to `Deposit` and `Withdrawal`.
4. Converting transaction amounts into numeric values.
5. Handling missing and invalid amounts with documented decisions.
6. Converting transaction dates into a consistent datetime format.
7. Flagging suspicious amounts using the Interquartile Range (IQR) method.
8. Merging transactions with the agent register.
9. Validating unknown agent references.
10. Producing county-level summaries and weekly transaction pivots.

### Agent Dataset Row Counts

| Stage | Transaction rows |
|---|---:|
| Original generated transactions | 600 |
| Appended duplicate records | 12 |
| Total raw transactions | 612 |
| After duplicate removal | 600 |
| Final cleaned transactions | Reported by the cleaning notebook |

The cleaning notebook reports the final row count after applying its validation and cleaning rules. Duplicate removal is performed using transaction IDs rather than manually specified row positions.

### Agent Deliverables

| Deliverable | Description |
|---|---|
| `cleaning_pipeline.py` | Reusable transaction-cleaning function |
| `agent_cleanup.ipynb` | Audit, cleaning, merge, summaries and Data Quality Report |
| `outputs/agent_transactions_clean.csv` | Cleaned transaction dataset |

## Data Quality and Privacy

The agent-cleaning notebook documents data quality using six dimensions:

- **Completeness:** identifies missing and invalid values.
- **Uniqueness:** identifies duplicate transaction records.
- **Consistency:** standardises transaction labels and formats.
- **Validity:** checks numeric amounts and valid transaction dates.
- **Accuracy:** investigates suspicious values and unknown agent references.
- **Integrity:** validates the relationship between transactions and the agent register.

If customer phone numbers were included in the extract, they would be personal data. Access would be restricted, unnecessary identifiers excluded from analytical outputs, and sensitive fields protected through appropriate security, retention and processing controls in line with the Kenya Data Protection Act, 2019.

## Reproducing the Results

To reproduce the complete project:

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies from `requirements.txt`.
4. Run `python generate_data.py`.
5. Open `duka_sales_exploration.ipynb` and execute every cell.
6. Open `agent_cleanup.ipynb` and execute every cell.
7. Check the generated files in `outputs/` and `excel/`.
8. Confirm that notebook totals agree with the Excel summaries.

For the final submission, restart each notebook kernel and run all cells from top to bottom so that the committed notebooks contain visible outputs.

## Submission Notes

- The repository must be public.
- The repository name must be exactly `plp-da-a3-duka-sales-and-agent-cleanup`.
- Do not commit raw generated CSV files.
- Commit the required processed outputs under `outputs/` and the Excel workbook under `excel/`.
- Ensure all required scripts, notebooks and documentation are present.
- Submit the public GitHub repository URL through the PLP LMS.

---

**Project:** PLP Data Analysis Assignment 3  
**Focus:** Sales Analytics, Data Cleaning, Data Quality Auditing and Business Reporting  
**Author:** Hillary Wekesa  
**GitHub:** [90hillart](https://github.com/90hillart)