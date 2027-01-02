# Indonesian F&B Sales & Basket Analytics

This project analyzes 53,820 point-of-sale transactions from a food and beverage business with three outlets in Indonesia, covering January–September 2025. It looks at sales performance, product and category contribution, basket composition, and outlet activity. The data is cleaned and explored in Python, the key metrics are checked in DuckDB SQL, and the results are presented in a Streamlit dashboard. The findings describe these three outlets only, not the wider Indonesian F&B industry.

**Tools:** Python, pandas, NumPy, DuckDB (SQL), Matplotlib, Seaborn, Streamlit, Plotly, Jupyter

## Dashboard Preview

**🔗 [Open the live dashboard](https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/)** (public, no login needed)

If the app is asleep after a period without visitors, wake it and wait a moment.

[![Dashboard overview with filters, five KPI cards, monthly sales, and sales by outlet](docs/images/dashboard_overview.png)](https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/)

*Overview for the full period and all three outlets: filters, five KPI cards, monthly sales, and sales by outlet.*

![Bar chart comparing each category's share of item occurrences with its share of sales value](docs/images/category_value.png)

*Menu Gedhe makes up 20.3% of item occurrences but 26.1% of sales value, which is reconstructed from catalog prices.*

## Key Business Questions

1. How does sales performance vary across months and outlets?
2. Which products and categories contribute most to sales value?
3. How does basket composition vary across outlets and transaction segments?
4. Are there meaningful differences between weekdays and weekends, or between parts of the day?
5. Which patterns and data limitations should be considered before making business decisions?

## Key Findings

### 1. Menu Gedhe contributes more to sales value than its frequency suggests

| Category | Share of item occurrences | Share of sales value |
|---|---:|---:|
| Coffee | 36.18% | 35.98% |
| **Menu Gedhe** | **20.30%** | **26.08%** |
| Other | 16.13% | 16.45% |
| Tea | 13.71% | 13.16% |
| Snacks | 9.41% | 6.98% |
| Add on | 4.27% | 1.35% |

- Coffee is the largest category on both measures. Snacks and Add on contribute less to value than to frequency.
- Sales value here means **reconstructed product sales value (catalog-price-based, incl. tax)**: catalog price × product occurrences on paid transactions. It is not directly recorded item-level revenue, and it is not profit.
- Catalog prices add up to the recorded total on all 52,087 paid receipts, which supports the reconstruction.
- Occurrence share uses all items, while sales value share uses paid items only. Using paid items for both leads to the same conclusions.

### 2. Sales differ by outlet and month, mainly through transaction volume

- Total sales are IDR 1,315,276,000 including tax. The average paid transaction (AOV) is about IDR 25,252 and changes little across months and outlets.
- SHOP001 contributes about 49.0% of sales, SHOP003 31.1%, and SHOP002 19.9%.
- June is the highest month (IDR 182.8 million) and April the lowest (IDR 110.2 million).
- SHOP003's April sales were 55.1% below its average for the other months. The cause is unknown.

### 3. The evening uplift is not a consistent pattern

- Evening uplift is concentrated in specific outlet-month combinations: SHOP001 in June, and SHOP002 and SHOP003 in March.
- Over the full period, evenings (17:00–22:59) have 14–24% more transactions per active trading hour than midday. Without those three outlet-months, the difference is only 0.3–3.3%.
- Average daily transactions are similar on every day of the week (195–201).

### 4. Baskets are small, and no segment differences were detected

- 84.85% of transactions contain one item and 15.15% contain two.
- None of the six pre-specified tests was statistically significant after Holm correction. They covered basket size by outlet, part of day, and weekday vs. weekend, and category pairs by outlet.
- This means no difference was detected, not that the groups are proven identical.

### 5. No product clearly stands out

- Each recorded product appears on 590–715 receipts, close to what equal product probabilities would produce.
- Product rankings do not repeat across outlets, and no product accounts for more than about 1.5% of sales value. The data therefore does not support naming a single best seller.

### 6. Zero-value transactions need an explanation

- 1,733 transactions (3.22%) have a total of zero. All of them have the loyalty flag and the `Cash` label.
- Their cause is unconfirmed, so they are kept in the data, flagged, and excluded from paid AOV.
- Their items have a catalog value of IDR 44,258,000. This is not a measured loss.

## Business Recommendations

### 1. Verify month-boundary changes before using monthly trends

- **Recommendation:** Check the POS exports and outlet records around month boundaries, starting with SHOP003 in April.
- **Evidence:** SHOP003's April sales were 55.1% below its average for the other months. Its seven-day average fell from 78 to 29 transactions per day around 1 April and rose from 27 to 60 around 1 May.
- **Business rationale:** Incomplete or inconsistent records could distort monthly comparisons.
- **Limitation:** The cause is unknown. It may reflect actual demand or recording processes.

### 2. Track categories by frequency and sales value, and collect cost data

- **Recommendation:** Report both measures for each category, and record product costs before making menu or price decisions.
- **Evidence:** Menu Gedhe has 20.30% of occurrences but 26.08% of sales value. Add on has 4.27% of occurrences but 1.35% of sales value.
- **Business rationale:** Frequency alone does not show how much a category contributes to value.
- **Limitation:** Sales value is reconstructed and profit is unknown. These figures alone do not support promoting or removing products.

### 3. Document zero-value transactions

- **Recommendation:** Confirm what these transactions represent, and add a reason code when they are recorded.
- **Evidence:** There are 1,733 cases (3.22%), all with the loyalty flag and the `Cash` label. Their items have a catalog value of IDR 44,258,000.
- **Business rationale:** Clear transaction definitions make transaction counts and AOV more reliable.
- **Limitation:** They are not confirmed loyalty redemptions, and the catalog value is not a measured loss.

**The available data is not sufficient to recommend discounts, bundles, price changes, or staffing changes.**

## Dashboard

The [dashboard](https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/) is a one-page view for a business owner or outlet manager. It has month and outlet filters, five KPI cards, and ten charts.

| KPI | Meaning | Full period |
|---|---|---:|
| Sales (Including Tax) | Total amount of all transactions | IDR 1.32 billion |
| Transactions | All receipts, including zero-value ones | 53,820 |
| AOV (Paid) | Sales divided by paid transactions | IDR 25,252 |
| Two-Item Share | Paid transactions with two items | 15.65% |
| Zero-Value Share | Transactions with a total of zero | 3.22% |

The charts cover:

- **Sales:** monthly sales, sales by outlet, and each outlet's monthly share
- **Timing:** activity by part of day, plus a short weekday summary
- **Products and categories:** category frequency, product frequency, and category frequency vs. sales value
- **Baskets and payments:** two-item share, category pairs, and payment labels

Some charts ignore one or both filters because of how their data is aggregated; their captions say so. The dashboard reads only aggregated files, with no receipt-level records. Aggregate transaction counts below 5 are not published, although the product chart lists individual catalog products.

See the [dashboard specification](docs/dashboard_spec.md) for [KPI definitions](docs/dashboard_spec.md#4-kpi-definitions), [chart details](docs/dashboard_spec.md#6-chart-specifications-as-implemented), and [privacy decisions](docs/dashboard_spec.md#96-privacy-decisions-for-the-dashboard).

## Dataset

The project uses the **Anonymous Transactional Dataset** (Version 2) from Mendeley Data.

| File | Rows | One row per | Main content |
|---|---:|---|---|
| `Transactions.csv` | 53,820 | Receipt | Outlet, date and time, amounts, items, payment label, loyalty flag |
| `Products.csv` | 96 | Product variant | Name, variant, category, price |

- **Period:** 2 January – 30 September 2025 (272 days), with transactions at all three outlets every day.
- **Items:** 61,973 product occurrences. 94 of the 96 catalog products appear in transactions.
- **Currency:** amounts are presumed to be Indonesian rupiah; the source does not state it.
- **Data dictionary:** see Section 7 of [Notebook 01](notebooks/01_data_understanding.ipynb).

### Getting the Data

The raw files are not included in this repository.

1. Download `Transactions.csv` and `Products.csv` from the [dataset page](https://data.mendeley.com/datasets/kcgf45y24m/2).
2. Place both files in `data/raw/` without renaming or editing them.
3. Optionally, check that they match the version used here:

```bash
shasum -a 256 data/raw/*.csv
# 09e3d91530797fb0c2c5a214f5660a6e2235521b1cf332382343c75e7708d047  data/raw/Products.csv
# 36f2412969f8241e72b5f3eb395e5af13a7ba042de1e6ecdbe32bee23723ef90  data/raw/Transactions.csv
```

## Analytical Methodology

| Notebook | Purpose and method |
|---|---|
| [01 Data Understanding](notebooks/01_data_understanding.ipynb) | Profiles the raw data and checks keys, missing values, and 11 business rules, such as amount reconciliation and product matching. |
| [02 Data Cleaning](notebooks/02_data_cleaning.ipynb) | Standardizes names and dates, flags zero-value transactions, and splits receipts into one row per item. No records are removed. |
| [03 Exploratory Analysis](notebooks/03_exploratory_data_analysis.ipynb) | Explores sales, timing, products, and baskets. Compares product frequencies with random baselines and reconstructs sales value. |
| [04 Segmented Basket Analysis](notebooks/04_segmented_basket_analysis.ipynb) | Compares baskets across segments using confidence intervals and permutation tests with Holm correction. |
| [05 SQL Analysis](notebooks/05_sql_analysis.ipynb) | Recalculates the key metrics in DuckDB and compares them with pandas. |

Association rule mining was not used, because receipts contain at most two items and no quantities.

## SQL Analysis

DuckDB runs SQL directly on the processed CSV files, without a database server. The [`sql/`](sql) folder contains 19 queries that use joins, aggregations, CTEs, self-joins, and window functions (`LAG`, `RANK`, cumulative `SUM`).

Three representative queries:

- [Monthly Trend](sql/05_monthly_trend.sql): month-over-month changes in sales and transactions.
- [Day-Part Activity by Outlet and Month](sql/17_day_part_by_outlet_month.sql): shows where the evening uplift is concentrated.
- [Catalog-Price Reconciliation](sql/18_catalog_price_reconciliation.sql): compares catalog prices with every paid receipt.

Notebook 05 runs 18 of the queries, and all **43 SQL validation checks** against pandas pass. Query 17 is a standalone follow-up and is not part of those checks.

## Project Structure

| Path | Content |
|---|---|
| [`notebooks/`](notebooks) | Five analysis notebooks, run in order |
| [`sql/`](sql) | 19 DuckDB queries |
| [`dashboard/`](dashboard) | Streamlit app, metric functions, data builder, and eight aggregated data files |
| [`docs/`](docs) | [Dashboard specification](docs/dashboard_spec.md) and [deployment guide](docs/deployment_guide.md) |
| `data/` | Raw and processed CSV files (local only, not tracked by Git) |

## Data Characteristics & Limitations

The source describes this dataset as real, anonymized transaction data. It does not fully explain the anonymization method or how the dataset was prepared. Some patterns should be kept in mind when reading the results:

- **Even patterns:** product frequencies are close to equal, and weekday and weekend volumes are nearly the same.
- **Month-boundary changes:** daily volume shifts at the start of several months at more than one outlet. The cause is unknown.
- **Small baskets:** no receipt has more than two items, which limits basket analysis.
- **Missing fields:** there is no customer ID, cost, quantity, or recorded amount per item. Sales value is reconstructed from catalog prices.
- **Undocumented labels:** the meanings of the payment labels, the loyalty flag, and zero-value transactions are not confirmed.

The findings describe these records and should not be generalized to other businesses. They show patterns, not causes, and item occurrences are not units sold.

## How to Run

### Dashboard only

The aggregated data files are included, so no download is needed. Python 3.12 is required.

```bash
git clone https://github.com/alethatanishaa/01-indonesian-fnb-analytics.git
cd 01-indonesian-fnb-analytics

python3.12 -m venv .venv-dashboard
source .venv-dashboard/bin/activate
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

### Full analysis

[Download the raw data](#getting-the-data) first, then run these commands from the project root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m ipykernel install --user --name fnb-analytics --display-name "Python 3.12 (FNB Analytics)"
jupyter lab notebooks/
```

Select the **Python 3.12 (FNB Analytics)** kernel and run the notebooks in order. Notebook 02 creates the processed files that the later notebooks need.

To rebuild the dashboard data after running Notebook 02:

```bash
python dashboard/build_data.py
```

Deployment steps are in the [deployment guide](docs/deployment_guide.md).

## Reproducibility

- **Pinned versions:** the main packages are pandas 3.1.2, NumPy 2.6.0, DuckDB 2.0.1, Streamlit 1.69.0, and Plotly 7.3.0. The [analysis](requirements.txt) and [dashboard](dashboard/requirements.txt) environments have separate requirements files.
- **Data build:** `build_data.py` writes the dashboard files only if all **130 checks** pass.
- **Test results:** dashboard QA results and known limits are in the [specification](docs/dashboard_spec.md).

## Acknowledgements

This project uses the following dataset:

> Engel, M. M., Gaol, F. L., Kurniawan, A., & Budiharto, W. (2026). *Anonymous Transactional Dataset* (Version 2) [Data set]. Mendeley Data. https://doi.org/10.17632/kcgf45y24m.2

### License and Data Attribution

- **Project code:** the original code in this repository is licensed under the [MIT License](LICENSE).
- **Dataset:** the [Anonymous Transactional Dataset](https://data.mendeley.com/datasets/kcgf45y24m/2) is a third-party dataset licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It is not relicensed under the MIT License.
- **Derived data:** the files in `dashboard/data/` are aggregated from the dataset after cleaning in Notebook 02. They are shared under the same CC BY 4.0 attribution, not under the MIT License.
- This project is independent and is not endorsed by the dataset authors or their institutions.
