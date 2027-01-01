# Indonesian F&B Sales & Basket Analytics

An end-to-end data analytics project on real point-of-sale (POS) transactions from a multi-outlet food and beverage business in Indonesia, built with Python and pandas.

> **Status: in progress.** Data understanding, validation, and cleaning are complete. Analysis and reporting are not yet built. See [Project Status](#project-status).

## Project Overview

This project analyzes nine months of sales transactions (January–September 2025) to understand:

- how sales perform across outlets and over time,
- which products drive sales, and
- which products are bought together.

The work follows a standard analytics workflow: understand and validate the data first, then clean it, analyze it, and communicate the results. Each stage is documented in a Jupyter notebook so that every step and decision can be reviewed.

## Business Context

The data comes from a local food and beverage micro, small, and medium enterprise (MSME) with three outlets in Indonesia. Its product catalog includes coffee, tea, snacks, and add-ons. For a business like this, transaction data can help answer practical questions:

- Which products and categories generate the most revenue?
- How does demand change by outlet, day, and hour?
- Which items are often purchased together, and could they support bundling or menu decisions?

These questions guide the analysis. The answers will come from the later stages of the project; none are claimed yet.

## Project Objectives

1. Understand the structure and quality of the raw data.
2. Validate the data against basic business rules before analysis.
3. Prepare a clean, documented dataset for analysis.
4. Analyze sales performance, product performance, and basket patterns.
5. Communicate findings clearly, with assumptions and limitations stated.

## Dataset Description

| File | Rows | Columns | Grain | Content |
|---|---:|---:|---|---|
| `Transactions.csv` | 53,820 | 11 | One row per receipt | Outlet, date, time, net sales, tax, total amount, receipt number, items, item count, payment method, loyalty card flag |
| `Products.csv` | 96 | 6 | One row per product variant | Product ID, name, variant, category, price, description (in Indonesian) |

- **Period:** 2 January 2025 – 30 September 2025 (272 days), covering 3 outlets.
- **Items format:** the items on each receipt are stored in one text field, separated by `", "` (for example, `BLACK (Arabica), Americano (Hot Arabica)`).
- **Preparation by the dataset authors:** according to the source, the data was exported from the business's POS system and cleaned by the authors. Empty and duplicated columns (including `Discount` and `Refund`) were removed before publication.

The full data dictionary is in [Section 7 of notebook 01](notebooks/01_data_understanding.ipynb).

### Getting the Data

The raw CSV files are **not included** in this repository. To run the notebooks:

1. Download `Transactions.csv` and `Products.csv` from the dataset page: [data.mendeley.com/datasets/kcgf45y24m/2](https://data.mendeley.com/datasets/kcgf45y24m/2).
2. Place both files in `data/raw/` without renaming or editing them.
3. Optionally, check that the files are identical to the version used here:

```bash
shasum -a 256 data/raw/*.csv
# 09e3d91530797fb0c2c5a214f5660a6e2235521b1cf332382343c75e7708d047  data/raw/Products.csv
# 36f2412969f8241e72b5f3eb395e5af13a7ba042de1e6ecdbe32bee23723ef90  data/raw/Transactions.csv
```

These checksums match the ones published by Mendeley Data for version 2. Notebook 01 also displays them in Section 3.

## Tools & Technologies

| Tool | Purpose | Used so far |
|---|---|:---:|
| Python 3.12 | Main language | ✅ |
| pandas | Data loading, profiling, and validation | ✅ |
| Jupyter Notebook | Documented, reproducible analysis | ✅ |
| Matplotlib, Seaborn | Visualization | Planned |
| DuckDB | SQL analysis on the prepared data | Planned |
| openpyxl | Excel export | Planned |

### Reproducing the Analysis

```bash
git clone <repository-url>
cd 01-indonesian-fnb-analytics

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Download the raw CSV files into data/raw/ first (see "Getting the Data"),
# then run the notebooks in order. Notebook 02 creates the files in data/processed/.
jupyter lab notebooks/
```

The notebooks locate the project root automatically, so they run from either the project root or the `notebooks/` folder. The exact package versions are pinned in [`requirements.txt`](requirements.txt).

## Project Structure

```text
01-indonesian-fnb-analytics/
├── data/
│   ├── raw/                # Original CSV files (download separately, not tracked)
│   └── processed/          # Cleaned CSVs created by notebook 02 (not tracked)
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   └── 02_data_cleaning.ipynb
├── sql/                    # SQL queries (planned: DuckDB analysis stage)
├── dashboard/              # Dashboard files (planned: reporting stage)
├── docs/                   # Supporting documentation (planned)
├── requirements.txt
└── README.md
```

Folders marked *planned* are currently empty placeholders for later stages.

## Analytical Workflow

| Stage | Notebook / Output | Status |
|---|---|---|
| 1. Data Understanding & Validation | [`01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) | ✅ Complete |
| 2. Data Cleaning & Preparation | [`02_data_cleaning.ipynb`](notebooks/02_data_cleaning.ipynb) | ✅ Complete |
| 3. Sales & Product Performance Analysis | — | ⏳ Next |
| 4. Basket Analysis | — | Planned |
| 5. SQL Analysis (DuckDB) | — | Planned |
| 6. Dashboard & Reporting | — | Planned |

**Stage 1** profiles the raw data without changing it. It covers:

- schema and data types,
- missing values and placeholder values,
- duplicates and key uniqueness,
- possible typos,
- 11 business-rule checks: amount reconciliation, tax rate, item counts, product matching, dates, and labels.

**Stage 2** prepares the data for analysis without removing any record (53,820 transactions and 96 products are kept). It:

- standardizes column names to `snake_case`,
- parses dates and times into a single timestamp,
- adds an `is_zero_value` flag so zero-value transactions can be analyzed separately,
- splits the `items` text into one row per item, linked to the product catalog (61,973 rows).

It produces three files in `data/processed/`:

| File | Rows | Content |
|---|---:|---|
| `transactions_cleaned.csv` | 53,820 | One row per receipt |
| `products_cleaned.csv` | 96 | Product catalog with an `item_label` join key |
| `transaction_items.csv` | 61,973 | One row per item on a receipt (no quantity column; the source does not record quantities) |

These CSV files are **not stored in Git**, because they contain the full dataset. Running notebook 02 recreates them from the raw files.

## Key Findings

These findings come from the data validation stage (notebook 01). They describe data quality and structure, not business performance.

- **The data is structurally clean.** There are no missing values and no duplicate rows, and all **53,820** receipt numbers are unique.
- **Amounts reconcile on every row.** `NetSales + Tax = TotalAmount` holds for all 53,820 transactions.
- **The observed tax rate is a consistent 11%.** `Tax / NetSales` equals 0.11 on all 52,087 taxed transactions. The tiny remaining deviations (at most about 1.2e-7) are explained by rounding the amounts to 3 decimals.
- **All items match the product catalog.** All **61,973** item entries match a catalog product exactly.
  - Two catalog add-ons (`Add on Aren`, `Add on Simple Syrup`) never appear in transactions.
  - One likely typo, `Houesblend` vs. `Houseblend`, is used consistently in both files, so matching still works.
- **Date coverage is complete.** All 3 outlets have transactions on all 272 days of the period.
- **There are 1,733 zero-value transactions (3.22%).** Their net sales, tax, and total amount are all zero.
  - They are **exactly** the transactions where `UseLoyaltyCard = 1`: every zero-value transaction has the flag, and every flagged transaction is zero-value.
  - All of them are recorded as cash payments with one regularly priced item.
  - The source does not document what the loyalty flag or these zero totals represent. They are therefore treated as an **open question** rather than interpreted as, for example, reward redemptions.
  - The loyalty flag also cannot be used to compare spending between loyalty and non-loyalty customers.
- **Baskets are small.** Every receipt contains one or two items: 45,667 single-item and 8,153 two-item receipts. There is no quantity column. Basket analysis is therefore limited to single items and item pairs.

### Open Questions for the Next Stage

- Whether the 1,733 zero-value transactions are included in transaction counts, average order value, and product sales volumes.
- Whether to correct the `Houesblend` spelling; a correction must be applied to both files.
- What `PaymentMethod` represents. Its values (`BCA`, `Cash`, `GoFood`) mix a bank, cash, and a delivery platform.
- The currency. Amounts are presumed to be Indonesian rupiah, but the source does not state it.

## Project Status

🚧 **In progress.**

- [x] Data understanding and validation (notebook 01)
- [x] Data cleaning and preparation (notebook 02)
- [ ] Sales, product, and basket analysis
- [ ] SQL analysis
- [ ] Dashboard and final report

This README will be updated as each stage is completed.

## Data Source & Attribution

This project uses the **Anonymous Transactional Dataset** published on Mendeley Data:

> Engel, M. M., Gaol, F. L., Kurniawan, A., & Budiharto, W. (2026). *Anonymous Transactional Dataset* (Version 2) [Data set]. Mendeley Data. https://doi.org/10.17632/kcgf45y24m.2

- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Distribution:** the raw files are not redistributed in this repository; they are downloaded from the source (see [Getting the Data](#getting-the-data)).
- **Changes:** the raw files are used unchanged. Cleaning and transformation are done in notebook 02. The outputs are saved locally in `data/processed/` and are not stored in Git.
- This project is independent and is not endorsed by the dataset authors or their institutions.
