
import pandas as pd
import numpy as np


def clean_agent_data(txns, agents):
    """
    Clean mobile-money transaction data and attach agent information.

    Parameters
    ----------
    txns : pandas.DataFrame
        Raw mobile-money transaction records.
    agents : pandas.DataFrame
        Agent registration records containing agent_id and county.

    Returns
    -------
    tuple
        clean_df : pandas.DataFrame
            Cleaned transaction data.
        log : pandas.DataFrame
            Data-quality audit log containing issue, dimension,
            column and rows affected.
    """

    clean_df = txns.copy()
    agents_df = agents.copy()

    audit_records = []

    def record_audit(issue, dimension, column, rows_affected):
        audit_records.append({
            "issue": issue,
            "dimension": dimension,
            "column": column,
            "rows_affected": int(rows_affected)
        })

    # --------------------------------------------------
    # 1. Remove duplicate transactions
    # --------------------------------------------------

    duplicate_count = clean_df["txn_id"].duplicated().sum()

    record_audit(
        "Duplicate transaction IDs",
        "Uniqueness",
        "txn_id",
        duplicate_count
    )

    clean_df = clean_df.drop_duplicates(
        subset="txn_id",
        keep="first"
    ).copy()

    # --------------------------------------------------
    # 2. Standardize transaction types
    # --------------------------------------------------

    original_types = clean_df["txn_type"].copy()

    clean_df["txn_type"] = (
        clean_df["txn_type"]
        .astype("string")
        .str.strip()
        .str.title()
    )

    valid_types = ["Deposit", "Withdrawal"]

    invalid_types = ~clean_df["txn_type"].isin(valid_types)

    record_audit(
        "Invalid or non-standard transaction types",
        "Consistency",
        "txn_type",
        (original_types != clean_df["txn_type"]).sum()
        + invalid_types.sum()
    )

    clean_df.loc[invalid_types, "txn_type"] = pd.NA

    # --------------------------------------------------
    # 3. Convert transaction amounts to numeric
    # --------------------------------------------------

    original_amount = clean_df["amount"].copy()

    clean_df["amount"] = pd.to_numeric(
        clean_df["amount"],
        errors="coerce"
    )

    invalid_amounts = clean_df["amount"].isna()

    record_audit(
        "Missing or invalid transaction amounts",
        "Completeness and Validity",
        "amount",
        invalid_amounts.sum()
    )

    # --------------------------------------------------
    # 4. Impute missing amounts using transaction median
    # --------------------------------------------------

    clean_df["amount_imputed"] = invalid_amounts

    median_amount = clean_df["amount"].median()

    clean_df["amount"] = clean_df["amount"].fillna(
        median_amount
    )

    # --------------------------------------------------
    # 5. Standardize transaction dates
    # --------------------------------------------------

    original_dates = clean_df["txn_date"].copy()

    clean_df["txn_date"] = pd.to_datetime(
        clean_df["txn_date"],
        errors="coerce"
    )

    invalid_dates = clean_df["txn_date"].isna()

    record_audit(
        "Invalid or missing transaction dates",
        "Validity",
        "txn_date",
        invalid_dates.sum()
    )

    # --------------------------------------------------
    # 6. Detect outliers using IQR
    # --------------------------------------------------

    q1 = clean_df["amount"].quantile(0.25)
    q3 = clean_df["amount"].quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    clean_df["is_outlier"] = (
        (clean_df["amount"] < lower_bound) |
        (clean_df["amount"] > upper_bound)
    )

    outlier_count = clean_df["is_outlier"].sum()

    record_audit(
        "Transaction amounts outside IQR bounds",
        "Accuracy",
        "amount",
        outlier_count
    )

    # --------------------------------------------------
    # 7. Merge agent registration information
    # --------------------------------------------------

    clean_df = clean_df.merge(
        agents_df[["agent_id", "county"]],
        on="agent_id",
        how="left",
        indicator=True
    )

    unknown_agents = clean_df["_merge"] == "left_only"

    record_audit(
        "Transactions belonging to unknown agents",
        "Referential Integrity",
        "agent_id",
        unknown_agents.sum()
    )

    clean_df["unknown_agent"] = unknown_agents

    clean_df = clean_df.drop(columns=["_merge"])

    # --------------------------------------------------
    # 8. Prepare final audit log
    # --------------------------------------------------

    log = pd.DataFrame(
        audit_records,
        columns=[
            "issue",
            "dimension",
            "column",
            "rows_affected"
        ]
    )

    return clean_df, log
