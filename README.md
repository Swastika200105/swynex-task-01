@'
# Task 01: Clean Transaction Records (Swynex Technologies Internship)

## Overview
Simulated retail profitability data-cleaning task using the synthetic dataset `data/raw/retail-sales-raw.csv` (525 rows, 8 fields). Raw files are left untouched; exact duplicates are removed (keeping the first copy), invalid dates and missing `unit_price` rows are quarantined, and `quantity * unit_price` is computed for valid non-returned rows.

## Project Structure
- `data/raw/` — `retail-sales-raw.csv`, `data-dictionary.xlsx`, `validation-template.csv`
- `src/clean_transactions.py` — Reproducible CLI cleaning script
- `data/processed/retail-sales-clean.csv` — Cleaned records with `gross_sales`, `cogs`, and `gross_profit`
- `data/processed/quality-log.csv` — Removed duplicates and quarantined rows with reasons
- `validation/validation-results.csv` — Validation results (`T01`–`T03`)

## How to Run
```bash
python -m pip install pandas numpy openpyxl
python src/clean_transactions.py --input data/raw/retail-sales-raw.csv --clean-out data/processed/retail-sales-clean.csv --log-out data/processed/quality-log.csv