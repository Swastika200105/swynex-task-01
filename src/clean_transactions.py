import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def clean_transactions(input_path: Path, clean_out: Path, log_out: Path) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    raw = pd.read_csv(input_path, dtype={"order_id": str})
    n_raw = len(raw)
    if n_raw == 0:
        pd.DataFrame().to_csv(clean_out, index=False)
        pd.DataFrame(columns=["status", "reason"]).to_csv(log_out, index=False)
        return {"raw_rows": 0, "duplicates_removed": 0, "quarantined": 0, "accepted": 0}

    dup_mask = raw.duplicated(keep="first")
    duplicates_df = raw[dup_mask].copy()
    duplicates_df["status"] = "duplicate_removed"
    duplicates_df["reason"] = "exact_duplicate_keep_first"

    df = raw[~dup_mask].copy()
    df["region_clean"] = df["region"].astype(str).str.strip().str.title()
    df["category_clean"] = df["category"].astype(str).str.strip().str.title()
    df["parsed_date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")

    reasons = []
    for _, row in df.iterrows():
        r = []
        if pd.isna(row["parsed_date"]):
            r.append("invalid_date")
        if pd.isna(row["unit_price"]):
            r.append("missing_unit_price")
        if pd.notna(row["quantity"]) and float(row["quantity"]) <= 0:
            r.append("non_positive_quantity")
        if pd.notna(row["unit_price"]) and float(row["unit_price"]) <= 0:
            r.append("non_positive_unit_price")
        if row["returned"] not in (0, 1, "0", "1"):
            r.append("invalid_returned_flag")
        reasons.append(";".join(r))

    df["reason"] = reasons
    quarantine_df = df[df["reason"] != ""].copy()
    quarantine_df["status"] = "quarantined"

    accepted = df[df["reason"] == ""].copy()
    returned_num = pd.to_numeric(accepted["returned"], errors="coerce")
    accepted["gross_sales"] = np.where(returned_num == 0, accepted["quantity"] * accepted["unit_price"], 0.0)
    accepted["cogs"] = np.where(returned_num == 0, accepted["quantity"] * accepted["unit_cost"], 0.0)
    accepted["gross_profit"] = accepted["gross_sales"] - accepted["cogs"]

    clean_cols = [
        "order_id", "date", "region_clean", "category_clean",
        "quantity", "unit_price", "unit_cost", "returned",
        "gross_sales", "cogs", "gross_profit",
    ]
    clean_out_df = accepted[clean_cols].rename(
        columns={"region_clean": "region", "category_clean": "category"}
    )
    clean_out_df.to_csv(clean_out, index=False)

    log_cols = ["order_id", "date", "region", "category", "quantity", "unit_price", "unit_cost", "returned", "status", "reason"]
    log_df = pd.concat([duplicates_df[log_cols], quarantine_df[log_cols]], ignore_index=True)
    log_df.to_csv(log_out, index=False)

    return {
        "raw_rows": n_raw,
        "duplicates_removed": int(dup_mask.sum()),
        "quarantined": int(len(quarantine_df)),
        "accepted": int(len(accepted)),
        "gross_sales": float(accepted["gross_sales"].sum()),
    }


def main():
    parser = argparse.ArgumentParser(description="Clean retail transaction records.")
    parser.add_argument("--input", type=Path, default=Path("retail-sales-raw.csv"))
    parser.add_argument("--clean-out", type=Path, default=Path("retail-sales-clean.csv"))
    parser.add_argument("--log-out", type=Path, default=Path("quality-log.csv"))
    args = parser.parse_args()
    summary = clean_transactions(args.input, args.clean_out, args.log_out)
    print(summary)


if __name__ == "__main__":
    main()
