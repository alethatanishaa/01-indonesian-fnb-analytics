# Indonesian F&B Sales & Basket Analytics

An end-to-end data analytics project on real point-of-sale (POS) transactions from a multi-outlet food and beverage business in Indonesia, built with Python, pandas, and SQL, and presented in an interactive Streamlit dashboard.

> **Status: in progress.** Data understanding, validation, cleaning, exploratory data analysis, segmented basket analysis, and SQL analysis are complete. The interactive dashboard is built and tested locally but **not yet deployed**. See [Project Status](#project-status).

## Highlights

- **Sales track transaction volume.** Monthly sales move almost exactly with transaction counts (correlation 0.9995), while the average paid transaction stays stable.
- **Evenings are busiest.** Activity from 17:00 to 22:59 is the highest of the day at all three outlets.
- **An April anomaly needs checking.** SHOP003's April sales were 55% below its other months. The analysis does not establish the cause, and the source data should be checked first.
- **No clear product favorites.** Product and product-pair frequencies are close to what random choice would produce, so they do not show clear preferences or pairings.
- **Small baskets, consistent across segments.** About 85% of transactions contain one item and the rest contain two. This share is similar across outlets, parts of the day, and weekdays vs. weekends: none of the pre-specified statistical tests found a difference (months were compared descriptively).
- **Validated in SQL.** 16 DuckDB queries reproduce the key metrics, and all 39 cross-checks against independent pandas calculations pass.
- **Interactive dashboard.** A Streamlit + Plotly dashboard shows five KPI cards and nine charts with month and outlet filters. It reads only small aggregated data files that pass 117 automated checks. See [Interactive Dashboard](#interactive-dashboard-stage-6).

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

These questions guide the analysis. Notebook 03 addresses the second and third questions, and Notebook 04 tests whether basket patterns differ across outlets and time segments. Notebook 05 re-implements the key metrics in SQL, and the Stage 6 dashboard presents the results interactively. The first cannot be answered with this dataset, because receipts are not broken down into item-level sales (see [Key Findings](#key-findings)).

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
| DuckDB 2.0.1 | In-memory SQL analysis; builds the dashboard data | ✅ |
| Streamlit 1.69.0 | Interactive dashboard | ✅ |
| Plotly 7.3.0 | Interactive dashboard charts | ✅ |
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
# which notebooks 03, 04, and 05 read. Notebook 05 runs the SQL files in sql/.
jupyter lab notebooks/
```

Run the kernel registration with the project's `.venv` activated, then select **Python 3.12 (FNB Analytics)** as the kernel in Jupyter. The notebooks are saved with this kernel name (`fnb-analytics`).

The notebooks locate the project root automatically, so they run from either the project root or the `notebooks/` folder. The exact package versions for the analysis environment are pinned in [`requirements.txt`](requirements.txt). The dashboard has its own, smaller [`dashboard/requirements.txt`](dashboard/requirements.txt).

To run the dashboard, see [Running the Dashboard Locally](#running-the-dashboard-locally).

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
│   ├── 04_segmented_basket_analysis.ipynb
│   └── 05_sql_analysis.ipynb
├── sql/                    # 16 DuckDB SQL queries, run by notebook 05
├── dashboard/
│   ├── app.py              # Streamlit dashboard (layout, filters, Plotly charts)
│   ├── metrics.py          # KPI and chart metric calculations
│   ├── build_data.py       # Builds and validates the data marts (117 checks)
│   ├── requirements.txt    # Dashboard-only dependencies (used for deployment)
│   ├── sql/                # 7 DuckDB queries, one per data mart
│   └── data/               # 7 aggregated CSV marts read by the dashboard
├── docs/
│   └── dashboard_spec.md   # Dashboard design and data specification
├── .streamlit/
│   └── config.toml         # Streamlit theme (light mode)
├── requirements.txt        # Analysis environment (notebooks, mart builder, dashboard)
└── README.md
```

## Analytical Workflow

| Stage | Notebook / Output | Status |
|---|---|---|
| 1. Data Understanding & Validation | [`01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) | ✅ Complete |
| 2. Data Cleaning & Preparation | [`02_data_cleaning.ipynb`](notebooks/02_data_cleaning.ipynb) | ✅ Complete |
| 3. Exploratory Data Analysis | [`03_exploratory_data_analysis.ipynb`](notebooks/03_exploratory_data_analysis.ipynb) | ✅ Complete |
| 4. Segmented Basket Analysis | [`04_segmented_basket_analysis.ipynb`](notebooks/04_segmented_basket_analysis.ipynb) | ✅ Complete |
| 5. SQL Analysis (DuckDB) | [`05_sql_analysis.ipynb`](notebooks/05_sql_analysis.ipynb) + [`sql/`](sql) | ✅ Complete |
| 6. Dashboard & Reporting | [`dashboard/`](dashboard) + [`docs/dashboard_spec.md`](docs/dashboard_spec.md) | 🚧 Built and tested locally; not deployed |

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

**Stage 5** re-implements the key metrics in SQL with DuckDB 2.0.1 and adds a few SQL-native views.

- **Setup:** Notebook 05 opens an **in-memory** DuckDB connection (no database file is created) and points DuckDB's temporary directory to the system temp folder, not the repository. It then defines three views over the processed CSVs: `transactions`, `products`, and `transaction_items`.
- **Source of truth:** the 16 `.sql` files in [`sql/`](sql) are the single source of truth for the queries. Notebook 05 runs each file and documents the result; no query is copied into the notebook.
- **Validation:** key results are recomputed independently with pandas and compared cell by cell. All **39 of 39** validation checks pass.
- **SQL techniques:**
  - aggregation and conditional aggregation, with `CASE` expressions;
  - `INNER JOIN`, `LEFT JOIN`, and anti-joins with `NOT EXISTS`;
  - CTEs and self-joins;
  - window functions: `LAG`, `RANK`, `DENSE_RANK`, and a cumulative `SUM`;
  - date and time functions, and `STRING_AGG`.

| # | Query | # | Query |
|---|---|---|---|
| 01 | [Row Counts and Keys](sql/01_row_counts_and_keys.sql) | 09 | [Day-Part Activity by Outlet](sql/09_day_part_by_outlet.sql) |
| 02 | [Amount Reconciliation](sql/02_amount_reconciliation.sql) | 10 | [Product Occurrence Ranking](sql/10_product_occurrence_ranking.sql) |
| 03 | [Product Matching](sql/03_product_matching.sql) | 11 | [Top 3 Occurrence Levels per Outlet](sql/11_top_products_by_outlet.sql) |
| 04 | [Headline KPIs](sql/04_headline_kpis.sql) | 12 | [Category Occurrence](sql/12_category_occurrence.sql) |
| 05 | [Monthly Trend](sql/05_monthly_trend.sql) | 13 | [Category Pairs](sql/13_category_pairs.sql) |
| 06 | [Monthly Outlet Share](sql/06_monthly_outlet_share.sql) | 14 | [Payment Labels](sql/14_payment_labels.sql) |
| 07 | [Outlet Summary](sql/07_outlet_summary.sql) | 15 | [Zero-Value Profile](sql/15_zero_value_profile.sql) |
| 08 | [Weekday Activity](sql/08_weekday_activity.sql) | 16 | [Cumulative Outlet Sales](sql/16_cumulative_outlet_sales.sql) |

## Interactive Dashboard (Stage 6)

> **Status:** built and QA-tested locally. It is **not deployed yet**, so there is no public link.

### Overview

A one-page dashboard built with **Streamlit** and **Plotly** presents the validated results of Notebooks 01–05. It is designed for a business owner or outlet manager who needs a quick view of sales, outlets, and timing, and for reviewers who want to check how each number is defined.

The dashboard is descriptive. It shows patterns in the data with the same caveats as the notebooks, and it makes no causal claims or product recommendations. The full design, including every metric and privacy decision, is documented in [`docs/dashboard_spec.md`](docs/dashboard_spec.md).

### Features

| Area | What it shows | Month filter | Outlet filter |
|---|---|:---:|:---:|
| **KPI cards (5)** | Sales (Including Tax) with Net Sales; Transactions with Paid; AOV (Paid) with AOV (All Transactions); Two-Item Share of paid transactions; Zero-Value Share | ✅ | ✅ |
| **Monthly sales** | Sales by month; the tooltip adds trading days, daily sales, and month-over-month change | ✅ | ✅ |
| **Sales by outlet** | Each outlet's sales and its share of all three outlets; AOV (Paid) in the tooltip | ✅ | ✅ |
| **Outlet share of monthly sales** | Each outlet's share of every month, with an "April: cause unknown" note for SHOP003 | ✅ | Always all three outlets |
| **Part-of-day activity** | Transactions per active trading hour in three parts of the day, by outlet | ✅ | ✅ |
| **Weekday pattern** | A short text callout with the weekday range for the current selection (descriptive only) | ✅ | ✅ |
| **Category occurrence** | Each category's share of item occurrences; catalog size in the tooltip | ✅ | ✅ |
| **Product occurrence** | One dot per product, plus a sortable product table (whole period) | Whole period | ✅ |
| **Basket size** | Two-item share of paid transactions by outlet | ✅ | ✅ |
| **Category pairs** | Top 10 category pairs on two-item receipts (whole period, all outlets) | — | — |
| **Payment labels** | Transaction share by payment label, with a small table of counts and AOV (Paid) (whole period) | Whole period | ✅ |

**Filters:** a month-range slider (whole months, January–September 2025) and outlet buttons (SHOP001, SHOP002, SHOP003). Four charts ignore one or both filters because of how their data is aggregated (see [Privacy and Data Limitations](#privacy-and-data-limitations)); each says so in its caption. An **About the data** panel lists the definitions, caveats, and links to the notebooks and the dataset.

### Architecture

```text
data/processed/*.csv            (local only; created by notebook 02)
        │
        │  dashboard/build_data.py   DuckDB (in memory) runs dashboard/sql/01–07,
        │                            then runs 117 validation checks
        ▼
dashboard/data/mart_*.csv       7 small aggregated CSV "marts" (about 76 KB in total)
        │
        │  dashboard/metrics.py      every KPI and chart metric (pandas)
        ▼
dashboard/app.py                Streamlit layout and filters, Plotly charts
```

- **`app.py`** handles only the interface. It contains no SQL and no metric formulas; every number comes from `metrics.py`.
- **`metrics.py`** computes every ratio from summed numerators and denominators after filtering, so no percentages are averaged.
- **The marts** contain only aggregates (by date, month, hour, category, product, or payment label). The dashboard does not load any transaction-level records.

### Running the Dashboard Locally

There are two ways to run the dashboard, both from the project root. It needs only the seven mart files in `dashboard/data/`, which are stored in the repository, so the raw and processed data are **not** required to view it.

**Option 1: dashboard only (lightweight).** Install just the four dashboard packages (Streamlit, Plotly, pandas, NumPy) from [`dashboard/requirements.txt`](dashboard/requirements.txt):

```bash
python3.12 -m venv .venv-dashboard
source .venv-dashboard/bin/activate
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

`.venv-dashboard/` is ignored by Git and should not be committed.

**Option 2: full analysis environment.** If you already set up `.venv` as described in [Reproducing the Analysis](#reproducing-the-analysis), it includes the dashboard packages:

```bash
source .venv/bin/activate
streamlit run dashboard/app.py
```

Streamlit opens the dashboard at `http://localhost:8501`.

**Rebuilding the marts (optional).** The marts are built from the processed CSVs, which are not in the repository. Rebuilding needs the full analysis environment (Option 2), because the builder uses DuckDB. First download the raw CSV files (see [Getting the Data](#getting-the-data)) and run notebook 02, then:

```bash
python dashboard/build_data.py
```

The script writes the marts only if all 117 checks pass; otherwise it writes nothing and exits with an error. Rebuilding from the same data produces byte-identical files.

### Deployment Preparation

- **Data:** the seven aggregated marts are kept in the repository so that the dashboard can run on **Streamlit Community Cloud** directly from GitHub. The raw and processed CSV files stay local and are ignored by Git.
- **Dependencies:** the entrypoint is `dashboard/app.py`. Community Cloud looks for a dependency file next to the entrypoint before the repository root, so it will install [`dashboard/requirements.txt`](dashboard/requirements.txt) (Streamlit 1.69.0, Plotly 7.3.0, pandas 3.1.2, NumPy 2.6.0) instead of the larger analysis `requirements.txt`. DuckDB, Jupyter, matplotlib, and seaborn are not needed at runtime.
- **Configuration:** `.streamlit/config.toml` at the repository root sets the light theme. The app was tested with Python 3.12.
- **Clean-clone test:** the dashboard was started from a fresh copy of the repository files, in a new Python 3.12 environment with only `dashboard/requirements.txt` installed and no raw or processed data (see [Validation](#validation)).
- The dashboard has **not** been deployed yet.

### Privacy and Data Limitations

- **Aggregates only.** The dashboard contains no receipt numbers, timestamps, item lists, or transaction-level rows.
- **Minimum count of 5 in the marts.** Every count published in the marts is 0 or at least 5, including counts that could be worked out by subtracting one published number from another. This is achieved by choosing coarser groupings, not by deleting cells, because a deleted cell could be recovered from a total published elsewhere. As a result:
  - product detail and the payment-label profile cover the whole period (they follow the outlet filter only);
  - category pairs cover the whole period and all outlets;
  - the payment-label view has no two-item share, because one value would be below 5.
- **Category tooltip (C5).** The tooltip shows only share of occurrences, occurrences, and catalog size. Metrics from which a count below 5 could be recovered (products recorded and occurrences per product, for example 4 recorded Add on products) were removed.
- **Product detail (C6) is a deliberate exception.** The product chart and table show each recorded product individually, so a reader can count, for example, the four recorded Add on products. The minimum count applies to aggregate metrics about transactions, not to catalog items that are the subject of the chart. The dashboard does not claim that no value below 5 can be learned from it.
- **Anonymous does not mean risk-free.** The source dataset is published as anonymous, and the dashboard shows only aggregates. This reduces, but does not remove, privacy risk: the figures still describe a real business.

### Validation

- **Data build:** 117 of 117 checks pass on every build (`dashboard/build_data.py`). They cover the mart schemas and grains, the minimum count, reconciliation with the Stage 5 SQL queries, and dashboard metrics under four filter combinations.
- **Analytical QA:** 189 of 189 checks passed in 9 filter scenarios (outlets, months, and combinations). Every KPI, chart, table, and callout was compared with direct SQL on the processed data. This QA was run with a separate script during development that is not included in the repository.
- **Visual QA:** the running dashboard was checked in a headless browser at 1440, 1280, 1024, 760, and 390 px wide, with no horizontal page overflow. The tooltips of all nine charts were checked in the browser at 1440 and 390 px.
- **Clean-clone test:** a fresh copy of the repository files was run in a new Python 3.12 environment with only [`dashboard/requirements.txt`](dashboard/requirements.txt) installed and no raw or processed CSV files. The app started without errors, loaded all seven marts, and produced the same KPI and chart data as the validated environment in all test scenarios. The KPI cards, all nine charts, the filters, and the tooltips were also checked in a headless browser.
- **Known layout limits:** on a 390 px screen, month labels in the outlet-share chart are vertical, and the product table scrolls inside its own frame.

### Screenshots

No screenshots are stored in the repository yet. A desktop screenshot (for example `docs/images/dashboard_overview.png`) and, optionally, a phone screenshot (`docs/images/dashboard_mobile.png`) can be added after deployment.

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

### SQL Analysis (Notebook 05)

*Reproduced* confirms a result from Notebooks 01–04; *SQL-native* is a metric or view added in Notebook 05.

- **Data integrity holds in SQL** *(Reproduced)*:
  - no duplicate or NULL key violations, and no amount reconciliation violations;
  - no unmatched transaction item labels;
  - two catalog add-ons are never recorded in transactions.
- **Headline KPIs** *(Reproduced)*: Sales (Including Tax) of IDR 1,315,276,000 from 53,820 transactions. AOV is IDR 24,438.42 across all transactions and IDR 25,251.52 across paid transactions.
- **Month-over-month change** *(SQL-native)*: sales and transaction counts move together. In April, sales fell 27.7% and transactions 29.0%; in June, sales rose 37.8% and transactions 38.8%.
- **Outlet contribution:**
  - SHOP001 accounts for 48.97% of total sales *(Reproduced)*.
  - Within April, SHOP001 accounts for 62.45% of sales and SHOP003 for 19.73% *(SQL-native within-month share)*.
  - The cause of SHOP003's April decline is unknown.
- **Day parts** *(Reproduced pattern; SQL-native metric)*:
  - The evening is the busiest day part at all three outlets, measured as average transactions per **active trading hour**: an outlet-date-hour with at least one recorded transaction.
  - Notebook 03 used all calendar days as the denominator, so the two notebooks' numbers should not be compared directly.
- **Product occurrence** *(Reproduced)*: the most frequently recorded product appears on 715 receipts. Occurrences are not units sold.
- **Category pairs** *(Reproduced)*:
  - A self-join finds 21 category pairs across 8,153 two-item receipts. The most frequent is Coffee + Menu Gedhe (14.63%).
  - Pair frequency does not establish customer preference or product affinity.
- **Cumulative sales** *(SQL-native)*: a window function accumulates monthly sales by outlet, and the final values reconcile with each outlet's total sales.

### Open Questions

- Whether the 1,733 zero-value transactions should be included in transaction counts, average order value, and product sales volumes. Notebook 03 reports AOV both with and without them.
- Whether the SHOP003 data for April is complete, and why its daily volume changes exactly at the month boundaries. Notebook 04 also finds that April's two-item share is partly associated with these records.
- Why product and pair frequencies are so close to an equal-probability pattern.
- Whether to correct the `Houesblend` spelling; a correction must be applied to both files.
- What `PaymentMethod` represents. Its values (`BCA`, `Cash`, `GoFood`) include a bank name, `Cash`, and a label that matches a food-delivery platform.
- The currency. Amounts are presumed to be Indonesian rupiah, but the source does not state it.

## Limitations

- **Products:**
  - Product occurrences count receipts containing a product; they do not represent units sold.
  - No item-level revenue or quantity is available.
- **Pairs:** category-pair frequency does not prove preference, affinity, or causality.
- **Undocumented fields:**
  - The meanings of the `PaymentMethod` labels are not documented.
  - `GoFood` is not confirmed as a delivery channel by the dataset documentation.
  - Zero-value transactions are not confirmed loyalty redemptions.
- **SHOP003:** the reason for SHOP003's April sales decline is unknown.
- **Query 09** uses active trading hours (hours with at least one recorded transaction), not all calendar hour slots.
- **Scope:** the analysis covers three outlets from January to September 2025 only, and the results should not be generalized beyond them.
- **Dashboard:** some dashboard views cover the whole period only, and C6 shows individual catalog products (see [Privacy and Data Limitations](#privacy-and-data-limitations)).

## Project Status

🚧 **In progress.**

- [x] Data understanding and validation (notebook 01)
- [x] Data cleaning and preparation (notebook 02)
- [x] Exploratory data analysis of sales, outlets, products, and baskets (notebook 03)
- [x] Segmented basket analysis (notebook 04)
- [x] SQL analysis with DuckDB (notebook 05)
- [x] Interactive dashboard with Streamlit + Plotly, built and QA-tested locally
- [x] Dashboard documentation ([`docs/dashboard_spec.md`](docs/dashboard_spec.md))
- [ ] Dashboard deployment to Streamlit Community Cloud
- [ ] Dashboard screenshots in this README
- [ ] Final review

This README will be updated as each stage is completed.

## Data Source & Attribution

This project uses the **Anonymous Transactional Dataset** published on Mendeley Data:

> Engel, M. M., Gaol, F. L., Kurniawan, A., & Budiharto, W. (2026). *Anonymous Transactional Dataset* (Version 2) [Data set]. Mendeley Data. https://doi.org/10.17632/kcgf45y24m.2

- **Dataset page:** [data.mendeley.com/datasets/kcgf45y24m/2](https://data.mendeley.com/datasets/kcgf45y24m/2)
- **Content:** POS transactions from a food and beverage MSME (UMKM) with three outlets in Indonesia, January–September 2025.

- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Distribution:** the raw files are not redistributed in this repository; they are downloaded from the source (see [Getting the Data](#getting-the-data)).
- **Changes:** the raw files are used unchanged. Cleaning and transformation are done in notebook 02. The outputs are saved locally in `data/processed/` and are not stored in Git.
- **Derived data in this repository:** the seven aggregated CSV files in `dashboard/data/` are derived from the dataset (see [Interactive Dashboard](#interactive-dashboard-stage-6)). They are shared under the same attribution.
- This project is independent and is not endorsed by the dataset authors or their institutions.
