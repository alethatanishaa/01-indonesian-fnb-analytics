# Indonesian F&B Sales & Basket Analytics

An end-to-end data analytics project on real point-of-sale (POS) transactions from a multi-outlet food and beverage business in Indonesia, built with Python and pandas.

> **Status: in progress.** Data understanding, validation, cleaning, exploratory data analysis, and segmented basket analysis are complete. SQL analysis and reporting are not yet built. See [Project Status](#project-status).

## Highlights

- **Sales track transaction volume.** Monthly sales move almost exactly with transaction counts (correlation 0.9995), while the average paid transaction stays stable.
- **Evenings are busiest.** Activity from 17:00 to 22:59 is the highest of the day at all three outlets.
- **An April anomaly needs checking.** SHOP003's April sales were 55% below its other months. The analysis does not establish the cause, and the source data should be checked first.
- **No clear product favorites.** Product and product-pair frequencies are close to what random choice would produce, so they do not show clear preferences or pairings.
- **Small baskets, consistent across segments.** About 85% of transactions contain one item and the rest contain two. This share is similar across outlets, parts of the day, and weekdays vs. weekends: none of the pre-specified statistical tests found a difference (months were compared descriptively).

Details and caveats are in [Key Findings](#key-findings).

## Project Overview

This project analyzes nine months of sales transactions (January–September 2025) to understand:

- how sales perform across outlets and over time,
- how often products and categories appear on receipts, and
- which products are bought together.

The work follows a standard analytics workflow: understand and validate the data first, then clean it, analyze it, and communicate the results. Each stage is documented in a Jupyter notebook so that every step and decision can be reviewed.

## Business Context

The data comes from a local food and beverage micro, small, and medium enterprise (MSME) with three outlets in Indonesia. Its product catalog includes coffee, tea, snacks, and add-ons. For a business like this, transaction data can help answer practical questions:

- Which products and categories generate the most revenue?
- How does demand change by outlet, day, and hour?
- Which items are often purchased together, and could they support bundling or menu decisions?

These questions guide the analysis. Notebook 03 addresses the second and third questions, and Notebook 04 tests whether basket patterns differ across outlets and time segments. The first cannot be answered with this dataset, because receipts are not broken down into item-level sales (see [Key Findings](#key-findings)).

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
| pandas | Data loading, profiling, validation, and analysis | ✅ |
| NumPy | Permutation tests and simulations | ✅ |
| Jupyter Notebook | Documented, reproducible analysis | ✅ |
| Matplotlib, Seaborn | Visualization | ✅ |
| DuckDB | SQL analysis on the prepared data | Planned |
| openpyxl | Excel export | Planned |

### Reproducing the Analysis

```bash
git clone <repository-url>
cd 01-indonesian-fnb-analytics

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Register the activated .venv as a Jupyter kernel
python -m ipykernel install --user --name fnb-analytics --display-name "Python 3.12 (FNB Analytics)"

# Download the raw CSV files into data/raw/ first (see "Getting the Data"),
# then run the notebooks in order. Notebook 02 creates the files in data/processed/,
# which notebooks 03 and 04 read.
jupyter lab notebooks/
```

Run the kernel registration with the project's `.venv` activated, then select **Python 3.12 (FNB Analytics)** as the kernel in Jupyter. The notebooks are saved with this kernel name (`fnb-analytics`).

The notebooks locate the project root automatically, so they run from either the project root or the `notebooks/` folder. The exact package versions are pinned in [`requirements.txt`](requirements.txt).

## Project Structure

```text
01-indonesian-fnb-analytics/
├── data/
│   ├── raw/                # Original CSV files (download separately, not tracked)
│   └── processed/          # Cleaned CSVs created by notebook 02 (not tracked)
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   └── 04_segmented_basket_analysis.ipynb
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
| 3. Exploratory Data Analysis | [`03_exploratory_data_analysis.ipynb`](notebooks/03_exploratory_data_analysis.ipynb) | ✅ Complete |
| 4. Segmented Basket Analysis | [`04_segmented_basket_analysis.ipynb`](notebooks/04_segmented_basket_analysis.ipynb) | ✅ Complete |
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

**Stage 3** explores the processed data from notebook 02. It reads those files only, and does not modify any data or write new files. It covers:

- overall and monthly sales performance,
- outlet performance,
- hourly and day-of-week transaction patterns,
- product and category frequency,
- payment method labels,
- basket size and product pairs,
- zero-value transactions.

It includes 9 charts. Product and pair frequencies are compared with simple random baselines to judge whether the differences between them are meaningful.

**Stage 4** tests whether the overall basket patterns from Stage 3 hold across segments. It uses paid transactions for basket size, because all zero-value transactions are single-item. It covers:

- basket size (one vs. two items) by outlet, by part of the day within each outlet, and on weekdays vs. weekends,
- basket size by month, with a sensitivity comparison that excludes SHOP003's April transactions (descriptive),
- basket size by payment label (descriptive only),
- category-pair mix by outlet,
- a random-pairing simulation for product pairs at each outlet (a diagnostic, not a hypothesis test).

**Method:**

- Wilson confidence intervals for shares and Newcombe intervals for differences.
- Stratified permutation tests (5,000 permutations) for six pre-specified tests, with Holm correction across those six.
- Practical importance judged separately from p-values, using question-specific thresholds fixed in advance. For example, 1 percentage point of two-item share is about IDR 222 per paid transaction.

It includes 4 charts. Because baskets contain at most two items and there are no quantities, the stage does not include association-rule mining, bundle recommendations, or product-level quantity or revenue analysis.

## Key Findings

### Data Validation (Notebook 01)

These findings describe data quality and structure, not business performance.

- **The data is structurally clean.** There are no missing values and no duplicate rows, and all **53,820** receipt numbers are unique.
- **Amounts reconcile on every row.** `NetSales + Tax = TotalAmount` holds for all 53,820 transactions.
- **The observed tax rate is a consistent 11%.** `Tax / NetSales` equals 0.11 on all 52,087 taxed transactions. The tiny remaining deviations (at most about 1.2e-7) are explained by rounding the amounts to 3 decimals.
- **All items match the product catalog.** All **61,973** item entries match a catalog product exactly.
  - Two catalog add-ons (`Add on Aren`, `Add on Simple Syrup`) never appear in transactions.
  - One likely typo, `Houesblend` vs. `Houseblend`, is used consistently in both files, so matching still works.
- **Date coverage is complete.** All 3 outlets have transactions on all 272 days of the period.
- **There are 1,733 zero-value transactions (3.22%).** Their net sales, tax, and total amount are all zero.
  - They are **exactly** the transactions where `UseLoyaltyCard = 1`: every zero-value transaction has the flag, and every flagged transaction is zero-value.
  - All of them are labeled `Cash` and contain one regularly priced item.
  - The source does not document what the loyalty flag or these zero totals represent. They are therefore treated as an **open question** rather than interpreted as, for example, reward redemptions.
  - The loyalty flag also cannot be used to compare spending between loyalty and non-loyalty customers.
- **Baskets are small.** Every receipt contains one or two items: 45,667 single-item and 8,153 two-item receipts. There is no quantity column. Basket analysis is therefore limited to single items and item pairs.

### Exploratory Analysis (Notebook 03)

These findings are descriptive. They show associations and patterns in the data, not causes.

- **Sales move with transaction volume.** Sales including tax total IDR 1.32 billion (IDR 1.18 billion excluding tax) over 272 days.
  - Monthly sales are strongly associated with monthly transaction counts (correlation 0.9995).
  - AOV for paid transactions stays between IDR 25,096 and IDR 25,657 every month.
  - Sales peak in June (IDR 182.8M) and are lowest in April (IDR 110.2M).
- **Outlets differ in volume, not in amount per transaction.** SHOP001 accounts for 49.0% of sales. AOV for paid transactions is similar at all outlets (IDR 25,133–25,292).
- **The evening is the busiest period at all three outlets.**
  - Comparing average transactions per trading hour, evening (17:00–22:59) activity is 27.1%, 24.8%, and 15.7% higher than midday at SHOP001, SHOP002, and SHOP003.
  - SHOP003 records transactions only from 09:00, so hourly patterns are compared per outlet.
  - There is no clear weekday vs. weekend difference (195–201 transactions per day on every weekday).
- **SHOP003 shows a sharp sales decline in April.**
  - Its April sales were 55.1% below its average for the other months, accounting for 66.1% of April's total shortfall.
  - The outlet still recorded transactions on all 30 days, in every hour from 09:00 to 22:59.
  - Daily volume dropped on 1 April and recovered on 1 May.
  - The analysis does not establish a cause. Source-data completeness and recording practices should be checked before treating the decline as a change in demand.
- **Product and pair frequencies are close to random baselines.**
  - Product frequencies range from 590 to 715 receipts. Their spread (coefficient of variation 0.0401) is close to what equal product probabilities would produce (0.0389), and product rankings do not repeat across outlets.
  - The 3,687 distinct product pairs are close to the roughly 3,694 expected under random pairing. Category-pair lift ranges from 0.81 to 1.11 (0.85–1.22 after adjusting for no repeated products on a receipt).
  - These results do not show clear menu preferences or strong product associations, although they do not prove that none exist. Item frequency counts receipts containing a product; it is not units sold, revenue, or customer preference.
- **Baskets are limited to one or two items.** 84.85% of transactions contain one item and 15.15% contain two. Without quantities or larger baskets, the data supports only simple pair counts, not broader market basket analysis.
- **Payment labels are dominated by `BCA`.** `BCA` appears on 79.5% of transactions, `Cash` on 20.3%, and `GoFood` on 0.2%. The meaning of these labels is not documented.
- **Zero-value transactions are steady.** They make up 2.8–3.5% of transactions every month and lower the all-transaction AOV by IDR 813 (3.2%). Their meaning remains undocumented, and they are not treated as confirmed loyalty redemptions.
- **Product-level revenue and profit cannot be calculated.** Receipts are not broken down into item-level sales, and the data contains no cost information.

### Segmented Basket Analysis (Notebook 04)

These results describe the three outlets during January–September 2025. "Not detected" means the data shows no evidence of a difference, not that the segments are proven equal.

- **No segment difference in basket size was detected.**
  - The two-item share of paid transactions is 15.04–15.98% across outlets.
  - None of the five basket-size tests or the category-pair test is significant after Holm correction; the smallest raw p-value is 0.1186.
- **Differences are small, but the data is not precise enough to call them negligible.**
  - Estimated gaps are mostly below 1 percentage point, with confidence intervals of about ±1–2 pp.
  - For example, weekday minus weekend is +0.43 pp (95% CI −0.26 to +1.11).
- **No monthly deviation met the predefined notable-effect criteria.** April's +1.25 pp deviation falls to +0.69 pp when SHOP003's April transactions are excluded. This is a lack of evidence, not evidence that months are equal.
- **The category-pair mix does not differ detectably by outlet.**
  - Cramér's V = 0.0539, classified as *Small* under the predefined rule; permutation p = 0.2130.
  - This lies within the range that chance alone produces for a table of this size (about 0.0390–0.0604, centered near 0.0495).
- **Product-pair distribution shows no strong concentration under the random-pairing diagnostic.**
  - SHOP001 and SHOP002 are consistent with the simulation.
  - SHOP003 has slightly more distinct pairs than expected (98.7th percentile), meaning its pairs are slightly more spread out, not concentrated.
  - This is a diagnostic result, not evidence of specific product preferences or avoidance.
- **Payment labels (descriptive):** two-item shares are similar for `BCA` (15.66%) and `Cash` (15.58%). `GoFood` (20.59%) is based on only 102 transactions (95% CI 13.88–29.43%), so no conclusion is drawn.
- **What this means:**
  - The overall basket-size pattern remains broadly similar across the segments examined.
  - No statistically significant differences were detected in the pre-specified tests, although some estimates remain uncertain.
  - The data does not identify an outlet, month, part of day, or day type where two-item baskets are more common.

### Open Questions

- Whether the 1,733 zero-value transactions should be included in transaction counts, average order value, and product sales volumes. Notebook 03 reports AOV both with and without them.
- Whether the SHOP003 data for April is complete, and why its daily volume changes exactly at the month boundaries. Notebook 04 also finds that April's two-item share is partly associated with these records.
- Why product and pair frequencies are so close to an equal-probability pattern.
- Whether to correct the `Houesblend` spelling; a correction must be applied to both files.
- What `PaymentMethod` represents. Its values (`BCA`, `Cash`, `GoFood`) include a bank name, `Cash`, and a label that matches a food-delivery platform.
- The currency. Amounts are presumed to be Indonesian rupiah, but the source does not state it.

## Project Status

🚧 **In progress.**

- [x] Data understanding and validation (notebook 01)
- [x] Data cleaning and preparation (notebook 02)
- [x] Exploratory data analysis of sales, outlets, products, and baskets (notebook 03)
- [x] Segmented basket analysis (notebook 04)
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
