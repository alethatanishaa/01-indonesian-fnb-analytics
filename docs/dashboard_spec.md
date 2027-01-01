# Stage 6 — Dashboard Design Specification

Project: Indonesian F&B Sales & Basket Analytics
Stage: 6 — Reporting & Dashboard
Status: Phases 1–5 complete (specification, data preparation, dashboard development, visual and analytical QA, documentation). Phase 6A (dependency isolation and clean-clone validation) complete. Phase 6B (Streamlit Community Cloud deployment) and Phase 7 (final portfolio review) not started. **The dashboard is not deployed.**

---

## 0. Decision Log

| # | Decision | Status |
|---|---|---|
| D1 | Technology: Streamlit + Plotly, with DuckDB as the aggregation layer | Approved (Phase 1) |
| D2 | Small aggregated CSV marts in `dashboard/data/` may be committed so the dashboard can be deployed. Raw and processed CSVs stay out of Git. | Approved (Phase 1) |
| D3 | This specification is stored in `docs/dashboard_spec.md` | Approved (Phase 1) |
| D4 | Light mode only | Approved (Phase 1) |
| D5 | Strict aggregation: payment labels at outlet × label and category pairs for the whole period | Approved (Phase 2) |
| D6 | Minimum count of 5 for every published count field in the marts and every count derivable within a row; 0 is allowed | Approved (Phase 2, extended in the Phase 2 revision) |
| D7 | `dashboard/metrics.py` (KPI formulas, pandas only) written in Phase 2, so that `build_data.py` can test the dashboard's filtered calculations | Implemented (Phase 2) |
| D8 | C2 outlet shares use all three outlets in the selected months as the denominator | Implemented (Phase 2) |
| D9 | Seven marts. KPI counts at month × outlet; the daily mart keeps only transactions and sales; category detail at month × outlet × category; product detail at outlet × product | Implemented (Phase 2 revision) |
| D10 | No cell suppression: small counts are avoided by grain and column choices, because a deleted cell could be recovered from a published total. The paid two-item count by payment label is not published, so C9 has no two-item share. | Implemented (Phase 2 revision) |
| D11 | Outlet filter uses pills (`st.pills`, multi-select) instead of a multiselect box, so the three options wrap instead of being cut off on narrow screens | Implemented (Phase 4) |
| D12 | The weekday callout (C4b) is descriptive only: its range follows the active filters, and it makes no "no weekday stands out" claim for untested selections | Implemented (Phase 4) |
| D13 | C5 tooltip shows only share of occurrences, occurrences, and catalog products. "Products recorded" and "average occurrences per product recorded" were removed from the tooltip and from the chart data, because Add on has 4 recorded products. | Decided and implemented (after Phase 4) |
| D14 | C6 keeps one dot per product and one table row per product. The four recorded Add on products are visible as individual catalog entities; Add on is not merged. | Decided (after Phase 4) |

**Why D5, D6, D9 and D10 were needed.**
- **Single-transaction rows.** The first planned grain for daily sales, date × outlet × payment label, produced 87 rows that each described a single transaction (84 GoFood, 3 Cash). At outlet × month × pair, the category-pair mart also had pairs that appeared on a single receipt. A row that describes one transaction is individual transaction data, even without a receipt number.
- **Small counts inside published rows.** The first Phase 2 build still published counts of 1–4 inside rows that met the threshold (daily zero-value and two-item counts; GoFood's two-item count at SHOP002). It also suppressed three product cells that could be recovered by subtraction. The revision removes both (Section 9.3).

**Why D13 and D14 differ.** The minimum count applies to published aggregate metrics: counts of transactions, receipts, occurrences, and derived counts such as "products recorded in a category". C6 deliberately shows each recorded product as an individual catalog entity, so the number of products in a category can be counted there. This is an accepted exception for catalog detail, not a count of transactions (Section 9.6).

---

## 1. Executive Summary

The dashboard turns the results of Notebooks 01–05 into one page for a business owner with three outlets. It shows the following, with the caveats the analysis requires:

- five headline KPI cards;
- the monthly sales trend and each outlet's share of it;
- outlet contribution;
- activity by part of day and by weekday;
- category and product occurrence;
- basket size;
- the payment-label profile.

It is descriptive. It makes no causal claim and no recommendation that the data cannot support.

- **Technology:** Streamlit 1.69.0 + Plotly 7.3.0, reading seven small aggregated CSV marts built with DuckDB.
- **Validation:** the marts are checked automatically (117 checks) against the Stage 5 SQL queries before they are published. The dashboard was then checked against direct SQL in 9 filter scenarios and in a browser at five screen widths (Section 10).
- **Privacy:** the dashboard reads only aggregated marts. No receipt numbers or transaction-level rows are published. Every published count in the marts is 0 or at least 5; the C6 product detail is a documented exception for catalog entities (Section 9.6).

---

## 2. Dashboard Audience

| Role | Audience | Needs |
|---|---|---|
| Primary | Business owner (three outlets) | Overall performance, outlet contribution, monthly trend |
| Secondary | Outlet manager | Outlet filter, part-of-day pattern |
| Secondary | Portfolio reviewer / recruiter | A clean dashboard, clear metric definitions, honest caveats, reproducibility |

A business analyst is not a target audience. Notebooks 03–05 serve deeper analysis, and the dashboard links to them.

**Decisions the dashboard can support (descriptively):**
- **Which outlet contributes most.** SHOP001 contributes 48.97% of sales. The difference between outlets is mainly transaction volume, not order value: AOV (Paid) ranges only from Rp25,133 to Rp25,292 across outlets.
- **Which months deserve a closer look.** The peak is June (Rp182.8M) and the low is April (Rp110.2M, −27.7% month over month).
- **Which parts of the day are busiest at each outlet**, as input to staff planning. The evening is busiest per active trading hour at every outlet.

**What the dashboard cannot decide:**
- Product promotion: product occurrence is close to an equal-probability pattern, and there are no item-level sales.
- Payment or delivery strategy: payment labels are undocumented.

**The first 30 seconds (above the fold on a desktop screen):** title, period and "Sales include 11% tax" note; filters; five KPI cards; monthly sales and sales by outlet side by side.

**Needs exploration (below the fold):** outlet share over time, parts of day, weekday callout, category and product occurrence, basket size, category pairs, payment profile, and the "About the data" panel.

---

## 3. Business Questions

| # | Question | Decision | Reason |
|---|---|---|---|
| A1–A3 | Total sales, transactions, AOV | Keep | KPI cards |
| A4 / C1 | Monthly sales trend | Keep, merged | A4 and C1 ask the same question; one chart |
| B1 | Which outlet contributes most? | Keep | SHOP001 48.97% |
| B2 | How do outlets compare? | Keep | Tooltip shows the almost identical AOV |
| B3 | How does contribution change? | Keep | Monthly share shows the April pattern |
| C2 | Which part of the day is busiest? | Keep, per outlet | Query 09 definition (active trading hour); SHOP003 opens at 09:00 |
| C3 | Weekday pattern | Text callout | Almost flat over the full period (194.97–200.77 transactions per day); a chart would add noise |
| D1 | Most frequently recorded products | Adapt | Sortable table with a caveat, not a "Top 10" bar that implies winners |
| D2 | Occurrence distribution | Keep | The real finding is uniformity |
| D3 | Occurrence by outlet | Through the filter | No separate chart needed |
| E1–E2 | One- vs two-item baskets, by outlet | Keep | Differences between outlets are not significant (Notebook 04) |
| E3 | Category pairs | Keep, with caveat | Co-occurrence, not affinity |
| F1 | Payment label distribution | Keep | — |
| F2 | AOV by payment label | Table only | GoFood n = 102 is too small for a bar next to the other labels |

---

## 4. KPI Definitions

Definitions are identical to `sql/04_headline_kpis.sql`, `sql/07_outlet_summary.sql`, and `sql/14_payment_labels.sql`. Every ratio is computed from sums after filtering. Stored ratios and percentages are never averaged.

| KPI | Formula | Source column | Population / denominator | Value (no filter) | Caveat |
|---|---|---|---|---|---|
| Sales (Including Tax) | `SUM(total_amount)` | `total_amount` | All transactions | Rp1.32B (1,315,276,000) | Includes 11% tax; never called "Revenue" |
| Net Sales (Excluding Tax) | `SUM(net_sales)` | `net_sales` | All transactions | Rp1.18B (1,184,933,340.54) | The 11% rate is observed in the data, not documented by the source; never mixed with `total_amount` |
| Total Transactions | `COUNT(*)` | `receipt_number` | All | 53,820 | Includes 1,733 zero-value transactions |
| Paid Transactions | `COUNT(*) WHERE NOT is_zero_value` | `is_zero_value` | All | 52,087 | — |
| AOV (All Transactions) | Sales (Incl. Tax) / Total Transactions | `total_amount` | All | Rp24,438 (24,438.42) | Pulled down by zero-value transactions |
| AOV (Paid) | Sales (Incl. Tax) / Paid Transactions | `total_amount`, `is_zero_value` | Paid | Rp25,252 (25,251.52) | Primary AOV on the dashboard |
| Zero-Value Share | Zero-value / Total Transactions | `is_zero_value` | All | 3.22% | Not confirmed redemptions; all are labeled Cash and carry the loyalty flag |
| Two-Item Share (Paid) | Paid with `total_items = 2` / Paid | `total_items` | Paid | 15.65% | At most two items per receipt; items are not units |

**Filters:** the month range and the outlet filter apply to every KPI. All KPI counts come from `mart_monthly_kpis`.

**KPI cards:** five cards, each with a sub-line, so all eight KPIs are visible.

| Card | Main value | Sub-line |
|---|---|---|
| Sales (Including Tax) | Rp1.32B | Net Sales Rp1.18B |
| Transactions | 53,820 | Paid 52,087 |
| AOV (Paid) | Rp25,252 | All Transactions Rp24,438 |
| Two-Item Share | 15.65% | Of paid transactions |
| Zero-Value Share | 3.22% | 1,733 transactions |

A line under the cards repeats the active selection (for example, "Jan 2025 – Sep 2025 · SHOP001, SHOP002, SHOP003").

---

## 5. Filters and Filter Behavior

There are two global filters, placed in one row under the header:
- **Month range:** a range slider over whole months, Jan 2025 – Sep 2025. The default is the full period.
- **Outlet:** pills (multi-select) for SHOP001, SHOP002, and SHOP003. All three are selected by default. If none is selected, the dashboard shows "Select at least one outlet." and stops.

A caption under the filters summarizes the exceptions, and every chart that ignores a filter says so in its own caption.

| Section | Visuals | Month filter | Outlet filter | Mart |
|---|---|---|---|---|
| KPI cards | 5 cards | Yes | Yes | `mart_monthly_kpis` |
| Sales trend | C1 | Yes | Yes | `mart_monthly_kpis`; trading days from `mart_daily_sales` |
| Outlet performance | C2 | Yes | Yes (shares keep all three outlets in the denominator) | `mart_monthly_kpis` |
| Outlet performance | C3 | Yes | **No**: a share of the month needs all three outlets | `mart_monthly_kpis` |
| Transaction patterns | C4 | Yes | Yes | `mart_hourly_activity` |
| Transaction patterns | C4b | Yes | Yes | `mart_daily_sales` |
| Category and product | C5 | Yes | Yes | `mart_category_occurrence` |
| Category and product | C6, C6b | **No**: whole-period product mart | Yes | `mart_product_occurrence` |
| Basket and category | C7 | Yes | Yes | `mart_monthly_kpis` |
| Basket and category | C8 | **No** | **No**: whole-period mart | `mart_category_pairs` |
| Payment profile | C9 | **No** | Yes: outlet-level mart | `mart_payment_labels` |

---

## 6. Chart Specifications (as implemented)

All charts use Plotly, have a tooltip, and have a one-line caption with the definition or caveat.

| ID | Title on the dashboard | Chart | Axes | Tooltip | Caption (summary) |
|---|---|---|---|---|---|
| C1 | Monthly sales (including tax) | Column, one series | X: month (Jan … Sep; "2025" as axis title). Y: Sales (Incl. Tax), Rp | Month, sales, transactions, trading days, daily sales, month over month | January starts on 2 Jan; month over month compares with the calendar month before |
| C2 | Sales by outlet (including tax) | Horizontal bar, outlet colors, label "Rp644.1M · 49.0%" | X: Sales (Incl. Tax). Y: outlet | Sales, share of all outlets, transactions, AOV (Paid) | Share = share of all three outlets in the selected months |
| C3 | Outlet share of monthly sales (%) | Line, three series, direct labels at the line ends, no legend | X: month. Y: share of the month's sales (%) | Outlet, month, share | Always compares all three outlets; "SHOP003 April: cause unknown" annotation when April is selected |
| C4 | Transactions per active trading hour, by part of day | Grouped bar, outlet colors, legend, value labels | X: part of day (07:00–09:59, 10:00–16:59, 17:00–22:59). Y: average transactions per active trading hour | Outlet, part of day, average, transactions, active trading hours | Active trading hour definition (Query 09); SHOP003's first part of day covers 09:00 only |
| C4b | Weekday pattern | Text callout | — | — | See below |
| C5 | Category share of item occurrences | Horizontal bar | X: share of occurrences (%). Y: category | Share of occurrences, occurrences, catalog products | Occurrences are not units sold; over the full period, categories that list more products record more occurrences (Query 12) |
| C6 | Occurrences per product, Jan – Sep 2025 | Dot plot, one dot per product, fixed vertical offset per product within its category | X: occurrences (axis starts at 0). Y: category | Product, category, occurrences | Whole period, outlet filter only; occurrences are not units sold; not a best-seller list |
| C6b | Product table (expander under C6) | Sortable table | — | — | Rank, product, category, occurrences, share |
| C7 | Two-item share of paid transactions, by outlet | Bar, value labels | X: outlet. Y: two-item share (%) | Share, paid two-item transactions, paid transactions | Over the full period, Notebook 04 found no significant difference (Holm correction); no test for other selections |
| C8 | Top 10 category pairs on two-item receipts | Horizontal bar | X: share of two-item receipts (%). Y: category pair | Share, receipts | Whole period, all outlets; co-occurrence does not establish product affinity or customer preference |
| C9 | Payment labels, Jan – Sep 2025 | Horizontal bar and a compact table | X: share of transactions (%). Y: payment label | Share, transactions | Whole period, outlet filter only; labels undocumented; GoFood is not a confirmed delivery channel; GoFood count for the selection |

**C4b weekday callout (D12).** The callout states the range of average daily transactions across weekdays for the active filters, with the lowest and highest weekday and the number of dates per weekday. It adds:
- "Descriptive only: no statistical test has been run for this selection."
- Full-period context (all outlets): Notebook 03 described daily transactions as nearly flat across weekdays (194.97–200.77 per day). Notebook 04 tested weekdays against weekends for basket size (two-item share), not transaction volume, and detected no difference.

**C9 table columns:** payment label, transactions, zero-value, paid, AOV (Paid). There is no two-item share by label (D10).

**Merged or removed:**
- The weekday chart is replaced by a text callout.
- There is no sales-by-product chart, because item-level sales do not exist in the data.
- There is no two-item share by payment label (D10), and no "products recorded" or "occurrences per product" in C5 (D13).

---

## 7. Visual Design System

**Title:** Indonesian F&B Sales & Basket Dashboard
**Subtitle:** Three outlets · 2 Jan – 30 Sep 2025 · Sales include 11% tax · Source: Mendeley Anonymous Transactional Dataset (CC BY 4.0), with links to the dataset DOI and the license.

**Color:**

| Role | Value | Note |
|---|---|---|
| Background | `#FFFFFF` | — |
| Card | `#F7F8FA`, border `#E4E7EC` | — |
| Text | `#191919` primary, `#666666` secondary | — |
| Single-series | Neutral slate `#4A5A6A` | Used in C1 and C5–C9, so that a single series does not look like one outlet |
| Outlets | SHOP001 `#257de0`, SHOP002 `#f47230`, SHOP003 `#00b894` | The first three slots of a categorical palette validated as colorblind-safe for all pairs |

- Outlet colors are used only in C2, C3 and C4, and stay the same when filters change.
- The orange and aqua steps have less than 3:1 contrast on white, so they are always paired with direct labels or tooltip values.
- Status colors (red / green) are not used: the dashboard is descriptive, not a "good / bad" judgment.

**Typography:** Streamlit's default font (Source Sans).
- Title 28 px; chart titles as Markdown level-5 headings.
- KPI value 28 px semibold; KPI label and sub-line 13 px.
- Chart text 12 px; captions in Streamlit's caption style.

**KPI cards:** left-aligned label, large value, gray sub-line, in a responsive grid (five per row on wide screens, two per row on phones). There are no delta arrows, because there is no fair comparison period.

**Charts:**
- Thin grid on the value axis only; no borders; bar axes start at zero.
- Axis ticks for rupiah use M and B (for example, Rp150M, Rp0.5B).
- Month axes show "Jan" … "Sep" with "2025" as the axis title; tooltips show the full month ("May 2025").
- The Plotly mode bar is hidden.

**Layout:** one scrolling page, in this order: header → filter row → KPI cards → [C1 | C2] → C3 → [C4 | C4b] → [C5 | C6] → [C7 | C8] → C9 (bar | table) → About the data → attribution line. Streamlit stacks paired columns into one column on narrow screens.

**Theme:** light only, set in `.streamlit/config.toml` (usage statistics are also turned off there).

**Number formats** (rounding only at display):

| Type | Format |
|---|---|
| Total sales | Rp1.32B |
| Monthly sales | Rp182.8M |
| AOV | Rp25,252 (no decimals) |
| Shares in chart labels | 1 decimal |
| Shares in KPI cards and tooltips | 2 decimals |
| Transaction counts | 53,820 |
| Month | Jan 2025 |

### Wireframe

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Indonesian F&B Sales & Basket Dashboard                                  │
│ Three outlets · 2 Jan – 30 Sep 2025 · Sales include 11% tax · CC BY 4.0  │
├──────────────────────────────────────────────────────────────────────────┤
│ Month range [Jan 2025 ━━━━━━━━━━━━ Sep 2025]  Outlet (SHOP001)(SHOP002)(SHOP003) │
│ Caption: filter exceptions                                               │
├──────────────┬──────────────┬──────────────┬──────────────┬──────────────┤
│ Sales (Incl. │ Transactions │ AOV (Paid)   │ Two-Item     │ Zero-Value   │
│ Tax) Rp1.32B │ 53,820       │ Rp25,252     │ Share 15.65% │ Share 3.22%  │
│ Net Rp1.18B  │ Paid 52,087  │ All Rp24,438 │ of paid      │ 1,733 txns   │
├──────────────────────────────────────┬───────────────────────────────────┤
│ C1 Monthly sales (incl. tax)         │ C2 Sales by outlet                │
│  ▆ ▇ ▇ ▄ ▆ █ █ ▇ ▆                  │  SHOP001 ████████████ 49.0%       │
│  J F M A M J J A S                   │  SHOP003 ███████ 31.1%            │
│                                      │  SHOP002 █████ 19.9%              │
├──────────────────────────────────────┴───────────────────────────────────┤ ← fold
│ C3 Outlet share of monthly sales (%)  — April SHOP003: cause unknown     │
│    (all outlets; ignores the outlet filter)                              │
├──────────────────────────────────────┬───────────────────────────────────┤
│ C4 Transactions per active trading   │ C4b Weekday callout               │
│    hour, by part of day × outlet     │ (descriptive; filter-aware)       │
├──────────────────────────────────────┼───────────────────────────────────┤
│ C5 Category share of occurrences     │ C6 Occurrences per product (dots, │
│                                      │    whole period)                  │
│                                      │ ▸ C6b Product table (expander)    │
├──────────────────────────────────────┼───────────────────────────────────┤
│ C7 Two-item share by outlet          │ C8 Top 10 category pairs          │
│                                      │    (whole period, all outlets)    │
├──────────────────────────────────────┼───────────────────────────────────┤
│ C9 Payment labels: bar               │ C9 table (whole period)           │
├──────────────────────────────────────┴───────────────────────────────────┤
│ ▸ About the data: definitions · caveats · min. count 5 · links           │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 8. Technology

| Criterion | Tableau Public | **Streamlit (+ Plotly)** | Plotly (static HTML) | DuckDB | Python / matplotlib |
|---|---|---|---|---|---|
| Portfolio visibility | High (public gallery) | High (live URL and code on GitHub) | Medium | — (data layer) | Low (static images) |
| Deployment | Free, manual upload | Free (Streamlit Community Cloud from the GitHub repo) | GitHub Pages | — | — |
| Interactivity | High | High (filters, tooltips) | Tooltips only | — | None |
| Reproducibility | Low (manual clicks, binary file) | High (code and SQL under version control) | High | High | High |
| Maintenance | Manual | One Python codebase | Easy | Easy | Easy |
| Fit with this project | Low (outside the stack) | **High** (Python and DuckDB already used) | High | Already used | Already used |

**Chosen: Streamlit + Plotly, with DuckDB as the aggregation layer.**
- It keeps one stack (Python, SQL, Git), so the project can be reproduced from raw data to dashboard.
- Metric definitions stay in one place and match Stage 5.
- The code level is appropriate for a junior analyst.

**Installed in Phase 3:** `streamlit==1.69.0` and `plotly==7.3.0`, pinned in `requirements.txt`. A dry run confirmed that no existing package version changed.

**Dependency files (Phase 6A).** The project has two requirements files:

| File | Used for | Contents |
|---|---|---|
| `requirements.txt` (root) | Analysis environment: notebooks 01–05, rebuilding the marts with `dashboard/build_data.py`, and running the dashboard locally | pandas, numpy, jupyter, ipykernel, matplotlib, seaborn, duckdb, streamlit, plotly, openpyxl |
| `dashboard/requirements.txt` | Dashboard runtime and deployment | `streamlit==1.69.0`, `plotly==7.3.0`, `pandas==3.1.2`, `numpy==2.6.0` |

- The dashboard pins are the versions the dashboard was validated with, and they match the root file.
- `dashboard/app.py` imports only Streamlit, Plotly, pandas, and `metrics.py`; `metrics.py` imports only pandas and NumPy (checked from the import statements). The dashboard runtime therefore does not need DuckDB, Jupyter, ipykernel, matplotlib, seaborn, or openpyxl. DuckDB is needed only to rebuild the marts.
- Streamlit Community Cloud looks for a dependency file in the entrypoint's directory before the repository root, so a deployment with the entrypoint `dashboard/app.py` uses `dashboard/requirements.txt`. The configuration file stays at the repository root (`.streamlit/config.toml`).

---

## 9. Data Architecture

### 9.1 Flow

```mermaid
flowchart LR
    R[data/raw/*.csv<br/>local, gitignored] --> N2[Notebook 02]
    N2 --> P[data/processed/*.csv<br/>local, gitignored]
    P --> B[dashboard/build_data.py<br/>DuckDB in-memory]
    S[dashboard/sql/01–07<br/>mart queries] --> B
    Q[sql/01, 04–16<br/>Stage 5, unchanged] -->|reconciliation| B
    K[dashboard/metrics.py<br/>KPI formulas] --> B
    B -->|all checks pass| M[dashboard/data/*.csv<br/>7 aggregated marts]
    M --> A[dashboard/app.py<br/>Streamlit]
    K --> A
    A --> V[Plotly charts]
```

**Responsibilities:**
- `dashboard/sql/01–07`: one query per mart (the single source of truth for the marts).
- `dashboard/build_data.py`: builds, checks, and publishes the marts.
- `dashboard/metrics.py`: every KPI and chart metric (pandas only, no Streamlit).
- `dashboard/app.py`: UI, filters, layout, formatting, and charts. It contains no SQL and no metric formula; it reads the seven marts once per session (`st.cache_data`).
- `dashboard/requirements.txt`: the four runtime packages for the dashboard (Section 8).

### 9.2 Published marts

All count and sales columns are additive, so any filter can be re-aggregated by summing. The dashboard's filters select whole months, so every KPI can be computed from counts published at month × outlet.

No mart contains receipt numbers, timestamps, item lists, or per-transaction rows. Every published count is 0 or at least 5 (Section 9.3).

| Mart | Grain | Rows | Smallest non-zero count | Used by | Filters it supports |
|---|---|---|---|---|---|
| `mart_daily_sales` | transaction_date × outlet | 816 | 14 transactions | C4b; trading days in C1 | Month, outlet |
| `mart_monthly_kpis` | month × outlet | 27 | 28 days; 33 zero-value transactions | KPI cards, C1, C2, C3, C7 | Month, outlet |
| `mart_hourly_activity` | month × outlet × hour_of_day | 414 | 10 active trading hours; 12 transactions | C4 | Month, outlet |
| `mart_category_occurrence` | month × outlet × category | 162 | 6 catalog products; 26 occurrences | C5 | Month, outlet |
| `mart_product_occurrence` | outlet × product (whole period) | 282 | 107 occurrences | C6, C6b | Outlet only |
| `mart_payment_labels` | outlet × payment_label (whole period) | 9 | 16 transactions | C9 | Outlet only |
| `mart_category_pairs` | category pair (whole period) | 21 | 12 receipts | C8 | None |

**Columns:**
- `mart_daily_sales`: `transaction_date`, `month`, `weekday_number`, `weekday`, `outlet`, `transactions`, `sales_incl_tax`
- `mart_monthly_kpis`: `month`, `outlet`, `days`, `transactions`, `paid_transactions`, `zero_value_transactions`, `two_item_transactions`, `paid_two_item_transactions`, `sales_incl_tax`, `net_sales_excl_tax`
- `mart_hourly_activity`: `month`, `outlet`, `hour_of_day`, `day_part`, `transactions`, `active_trading_hours`
- `mart_category_occurrence`: `month`, `outlet`, `category`, `category_catalog_products`, `occurrences`
- `mart_product_occurrence`: `outlet`, `product_id`, `item_label`, `category`, `occurrences`
- `mart_payment_labels`: `outlet`, `payment_label`, `transactions`, `paid_transactions`, `zero_value_transactions`, `sales_incl_tax`, `net_sales_excl_tax`
- `mart_category_pairs`: `category_a`, `category_b`, `category_pair`, `receipts`

**Grain decisions:**

| Candidate grain | Problem | Chosen instead |
|---|---|---|
| date × outlet × payment label | 87 rows describe a single transaction (84 GoFood, 3 Cash) | outlet × payment label |
| month × outlet × payment label | 4 GoFood rows hold 1 transaction | outlet × payment label |
| date × outlet with zero-value, paid, and two-item counts | Daily zero-value counts are 1–4 in 643 rows, two-item counts in 113 rows; paid = transactions − zero-value would also reveal them | Daily mart keeps only transactions and sales; the counts move to `mart_monthly_kpis` (smallest 33) |
| month × outlet × product | 3 rows below 5 (SHOP002 Jan Soft Tea 4; SHOP002 Apr Extra Shot (Arabica) 3; SHOP003 Apr Espresso Arabica (Basic Espresso) 4). Deleting them would not protect them: monthly items (transactions + two-item transactions) minus the published products gives them back. | Category detail at month × outlet × category (smallest 26); product detail at outlet × product (smallest 107) |
| outlet × payment label with paid two-item count | GoFood at SHOP002 = 3; deleting only that value would not protect it (the outlet's two-item total in `mart_monthly_kpis` minus BCA and Cash gives it back), and a GoFood share built without it would be wrong | The two-item count is not published by payment label; C9 has no two-item share |
| outlet × month × pair, outlet × pair | Pairs that appear on a single receipt | Category pair, whole period |

### 9.3 Minimum count threshold (marts)

**Rule.** Every published count in the marts, and every count that can be derived by subtracting published counts in the same row, is **0 or at least 5** (`MIN_CELL_SIZE = 5` in `build_data.py`).
- **Counts covered:** transactions, paid, zero-value, two-item, and paid two-item transactions; days; active trading hours; occurrences; catalog products; receipts.
- **Derived counts covered (in `mart_monthly_kpis`):** one-item, paid one-item, zero-value two-item, and zero-value one-item transactions.
- **Why 0 is allowed.** A zero reveals no transaction. The only zeros published are the six zero-value counts for BCA and GoFood in `mart_payment_labels`, because every zero-value transaction is labeled Cash; they also follow from transactions = paid transactions.

**How the rule is met: by design, not by deleting cells.**
- Small counts are avoided by choosing grains and columns (Section 9.2).
- No published cell is suppressed, because a deleted cell can be recovered by subtraction from a total published elsewhere, and it would make filtered KPIs wrong.
- The build checks that totals shared by two marts match exactly, so no hidden remainder exists:
  - daily = monthly (transactions, sales, trading days per month × outlet);
  - hourly = monthly (transactions);
  - categories = monthly items;
  - products = categories (per outlet × category);
  - payment = monthly (transactions, paid, zero-value, sales per outlet);
  - pairs = all two-item transactions.
- If any count is 1–4, the build fails and nothing is published.

**What was removed, and its impact:**

| Removed | Where | Impact |
|---|---|---|
| Daily zero-value, paid, and two-item counts | `mart_daily_sales` | None on KPIs: they are published at month × outlet, and the filters select whole months |
| Monthly product detail | `mart_product_occurrence` | C6 and C6b follow the outlet filter only (whole period). C5 still follows both filters. |
| Paid two-item count by payment label | `mart_payment_labels` | C9 has no two-item share by label. It was descriptive only (Query 14, Notebook 04 Q7), and Notebook 04 reports it. |

**Totals:** all published totals equal the Stage 5 results exactly: 53,820 transactions; Rp1,315,276,000 Sales (Including Tax); 61,973 item occurrences; 8,153 two-item receipts. Nothing is suppressed, so no dashboard total differs from the notebooks.

**Scope:** the rule applies to the published marts. The source data and the results of Notebooks 01–05 are unchanged. The notebooks in the repository print some detailed results that the marts do not publish (for example, Query 14's two-item share by label); the threshold governs the dashboard data, not the notebooks.

### 9.4 Metric layer (`dashboard/metrics.py`)

- **Ratios** are always `SUM(numerator) / SUM(denominator)` after filtering; percentages are never averaged.
- **Filters** are passed as lists (`months` as `"YYYY-MM"`, `outlets` as codes). A filter a chart must ignore is not a parameter:
  - `monthly_outlet_share(monthly, months)` has no outlet parameter, so C3 always uses all three outlets.
  - `product_occurrence(products, outlets)` and `payment_profile(payment, outlets)` have no month parameter.
  - `category_pairs(pairs)` has no filter parameters.
- **KPI cards, C2, C3, and C7** use `mart_monthly_kpis`.
- **C1** uses `mart_monthly_kpis` for sales and AOV, and `mart_daily_sales` for trading days. Month-over-month change is computed before the month filter, so the first selected month is still compared with the month before it (as in Query 05).
- **C2 shares** use all three outlets in the selected months as the denominator.
- **`category_occurrence`** still returns "products recorded" and "occurrences per product recorded", because `build_data.py` uses them to reconcile with Query 12. The dashboard does not display them (D13).

### 9.5 Build and validation (`dashboard/build_data.py`)

The build runs these steps:
1. Opens an in-memory DuckDB database (temp directory set to the system temp folder, `threads = 1`) with views over `data/processed/*.csv`, as in Notebook 05.
2. Runs `dashboard/sql/01–07`.
3. Writes the marts to a temporary folder and reads them back.
4. Runs all checks on the files that will be published. Full data is used only inside the script, for the internal and filter checks; it is never written to a published file.
5. Only if every check passes, copies the files to `dashboard/data/` and removes any other `mart_*.csv` there. Otherwise it writes nothing and exits with status 1.

**Checks (117):**

| Group | Checks | What they verify |
|---|---|---|
| Publication | 42 | Exact schema; no receipt-level columns; no receipt numbers in any value; no duplicate keys on the grain; complete grain (expected row count); no missing values |
| Disclosure | 15 | Every count is 0 or ≥ 5 (7 marts); every count derived within a row is 0 or ≥ 5; totals shared by two marts match exactly (7 checks) |
| Internal (full data) | 1 | Every recorded product appears in every month × outlet (94 × 27) |
| Stage 5 reconciliation | 15 | Q01, Q04–Q16 reproduced from the published marts through `metrics.py`. Q14's two-item share is not compared because it is not published. Q02 and Q03 are source-quality checks with no mart equivalent. |
| Filter checks | 40 | For four filter scenarios (no filter; SHOP002; SHOP001 + SHOP003 Feb–Apr; SHOP003 Apr), the KPI cards, C1, C2, C3, C4, C4b, C5, C6, C7, and C9 are compared with direct SQL on the full processed data |
| Filter design | 4 | C3 has no outlet parameter; C6 and C9 have no month parameter; C8 has no filter parameters |

**Negative tests (run during Phase 2 with a script outside the repository):** 14 deliberate faults were each caught, and the build wrote nothing: a changed value; a duplicate key; a `receipt_number` column; a receipt number as a value; a published count of 3; a count of 2 derivable within a row; the GoFood paid two-item column re-added; cells deleted, leaving a remainder; a missing product row; a missing value; C3 following the outlet filter; AOV (Paid) with the wrong denominator; an average of monthly percentages; C2 shares of selected outlets only.

**Reproducibility:** consecutive builds produce byte-identical CSVs.

```bash
source .venv/bin/activate
python dashboard/build_data.py     # needs data/processed/*.csv (Notebook 02)
streamlit run dashboard/app.py     # needs only dashboard/data/*.csv
```

The build needs the analysis environment (root `requirements.txt`, which includes DuckDB). The dashboard also runs in a dashboard-only environment installed from `dashboard/requirements.txt` (Section 10.5).

### 9.6 Privacy decisions for the dashboard

- **What is published:** seven aggregated marts. There are no receipt numbers, timestamps, item lists, or transaction-level rows, in the marts or in the dashboard.
- **Minimum count:** the rule in Section 9.3 applies to published aggregate metrics.
- **C5 (D13):** the tooltip shows only share of occurrences, occurrences, and catalog products (Add on: 4.27%, 2,649, 6). "Products recorded" (4 for Add on) and "occurrences per product recorded" (from which 4 could be recovered) were removed from the tooltip and from the chart data sent to the browser.
- **C6 (D14):** C6 and its table show each recorded product as an individual catalog entity, with its whole-period occurrences (at least 107 per outlet). A reader can therefore count the four recorded Add on products in C6. This is an accepted exception: the minimum count applies to aggregate metrics about transactions, not to the number of catalog entities that are themselves the subject of the chart. The dashboard does not claim that no value of 1–4 can be learned from it.
- **Residual risk:** the source dataset is described as anonymous, and the dashboard publishes only aggregates. This lowers, but does not remove, all privacy risk; the aggregates still describe a real business.

---

## 10. Implementation and QA Results (Phases 3–4 and 6A)

### 10.1 Implementation (Phase 3)

- `dashboard/app.py` and `.streamlit/config.toml` created; `requirements.txt` updated with the two pinned packages (its older comments were refreshed at the same time).
- The app runs with `streamlit run dashboard/app.py` without errors or warnings in the server log.

### 10.2 Analytical QA (Phase 4)

The QA was run with Streamlit's testing API (`streamlit.testing.v1.AppTest`) and a separate script outside the repository. It computed every value with direct SQL on the processed data (without `metrics.py`) and compared it with the values the app actually sends to the KPI cards, charts, tables, and callout.

- **Result:** 189 of 189 checks passed (21 checks in each of 9 filter scenarios).
- **Scenarios:** default; one outlet (SHOP002); two outlets (SHOP001 + SHOP003); all outlets selected explicitly; one month (Apr); several months (Feb–Jun); SHOP003 Apr; SHOP001 + SHOP002 Jul–Sep; SHOP002 Jan. A tenth run with no outlet selected shows the expected warning.
- **Confirmed:** all eight KPIs; ratios from sums; Sales (Including Tax) and Net Sales never mixed; C3 always uses all three outlets; C6 does not change with the month filter; C8 never changes; C9 follows the outlet filter only.
- **Chart data scan:** all Plotly figure data was decoded, including numeric arrays that Plotly stores in base64, and every table was scanned. No count of 1–4 is displayed (product ranks excluded). The first Phase 3 scan had missed base64-encoded arrays; the corrected scan found the C5 "products recorded" value that led to D13.

### 10.3 Browser QA (Phase 4)

Headless Chrome, driven through the DevTools Protocol, loaded the running app.

| Width | Horizontal page overflow | Notes |
|---|---|---|
| 1440 px (desktop) | None | Reference layout |
| 1280 px (laptop) | None | — |
| 1024 px (tablet) | None | Pills wrap; C9 table fits |
| 760 px | None | C9 table fits with wrapped headers |
| 390 px (phone) | None | One column; KPI cards two per row |

- **Tooltips:** the mouse was moved over a data point in each of the nine charts at 1440 px and 390 px, and the tooltip text was read from the page. All nine tooltips appear and match the metric definitions. After D13, all six C5 bars were checked at both widths.
- **Fixes made during Phase 4:** header hidden behind Streamlit's top bar; C6 dots forming a misleading diagonal; C2 labels cut off; "G" instead of "B" on axis ticks; outlet chips cut off (D11); slanted month labels (short month labels); C9 table overflow (compact HTML table); tall stacked KPI cards on phones (responsive grid); month names missing in C1 and C3 tooltips; C4b wording (D12); C5 and C7 captions made precise.
- **Content audit:** claim-prone words ("best-seller", "delivery", "redemption", "affinity", "preference", "revenue") appear only in negations or caveats.

### 10.4 Known limitations of the implementation

- At 390 px, C3's month labels are vertical; they remain readable.
- The product table (C6b) is a scrollable `st.dataframe`, so on narrow screens it scrolls inside its own frame.
- At 390 px, the browser reports one input element wider than the screen, but the page does not scroll horizontally (likely the slider's hidden input; not confirmed).
- The QA scripts from Phase 4 are not part of the repository; `build_data.py` is the automated check that ships with the project.

### 10.5 Clean-clone validation (Phase 6A)

The dashboard was tested from a copy of the repository that simulates the state after the Stage 6 commit. This is a local test; it does not mean the dashboard is deployed.

- **Repository copy:** a `git clone` of the local repository (HEAD `b9be6bc`) into a temporary folder, plus the Stage 6 files that were pending commit at the time, selected with Git so that ignored files were excluded. (The one-line `.gitignore` change for `.venv-dashboard/` was made afterwards and does not affect the app.) In the copy, `data/raw/` and `data/processed/` held only `.gitkeep`: no raw or processed CSV files.
- **Environment:** a fresh virtual environment on Python 3.12.16, without system site packages, with only `dashboard/requirements.txt` installed (36 packages listed by `pip list`, including dependencies). `pip check` reported no broken requirements. DuckDB, Jupyter, ipykernel, matplotlib, seaborn, and openpyxl were not installed.
- **Start-up:** `streamlit run dashboard/app.py` from the root of the copy, as Community Cloud does. The health check returned `ok`, the page returned HTTP 200, and the server log had no errors, warnings, or `ModuleNotFoundError`.

| Check | Result |
|---|---|
| AppTest smoke test in the fresh environment (10 scenarios: 9 filter combinations and no outlet selected) | 54 of 54 passed: 5 KPI cards, 9 charts, filters and filter exceptions (C3, C6, C8, C9), C5 tooltip fields, 4 Add on products in C6 |
| Same smoke test in the validated environment | Identical output in all 10 scenarios |
| Analytical QA of the copy's code against direct SQL (Section 10.2 method; run from the analysis environment, because direct SQL needs DuckDB and the processed data) | 189 of 189 passed; no count of 1–4 in any chart data or table |
| Browser QA of the copy's running app at 1440 px and 390 px | 5 KPI cards and 9 charts rendered; all nine chart tooltips and all six C5 tooltips correct; no horizontal page overflow; deselecting SHOP002 changed the KPIs to the validated values while C3 and C8 stayed unchanged |
| Marts | The seven mart files in the copy were identical to the validated build (117 of 117 checks) |

The temporary copy and the test environment were deleted after the test.

---

## 11. Implementation Roadmap

| Phase | Objective | Deliverables | Status |
|---|---|---|---|
| 1. Specification | Lock the design | `docs/dashboard_spec.md` | Done |
| 2. Data preparation | Validated marts | `dashboard/sql/01–07`, `dashboard/build_data.py`, `dashboard/metrics.py`, `dashboard/data/*.csv` (7) | Done |
| 3. Development | Working dashboard | `dashboard/app.py`, `.streamlit/config.toml`, updated `requirements.txt` | Done |
| 4. QA | Correct numbers and visuals | Analytical and browser QA (Section 10) | Done |
| 5. Documentation | README and specification reflect the implementation | README Stage 6 section; this document | Done |
| 6A. Dependency isolation and clean-clone validation | The dashboard runs from the repository files alone, with a minimal environment | `dashboard/requirements.txt`; clean-clone test (Section 10.5) | Done |
| 6B. Streamlit Community Cloud deployment | Live URL | Deployment from GitHub; the URL and a dashboard screenshot in the README | Not started |
| 7. Final portfolio review | Portfolio-ready | Independent review of the deployed dashboard and repository | Not started |

The dashboard is not deployed.

---

## 12. Risks and Limitations

### Mandatory caveats (visible on the dashboard)
- Product occurrence is not units sold, and there is no item-level revenue or quantity.
- Category pairs are co-occurrence, not affinity or preference.
- Payment labels are undocumented; GoFood is a payment label, not a confirmed delivery channel (only 102 transactions).
- Zero-value transactions are not confirmed redemptions.
- The cause of SHOP003's April drop (April sales 55.1% below its average for the other months) is unknown.
- The data covers three outlets, January–September 2025, only.

### Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Product ranks read as "best sellers" | False claim | Dot plot; caption "not units sold; not a best-seller list" |
| Category pairs read as affinity | False claim | Caption "co-occurrence does not establish product affinity or customer preference" |
| April drop read as a closure or operational issue | Causal claim | "Cause unknown" annotation on C3 |
| GoFood read as a delivery channel | Unsupported claim | Called a "payment label"; transaction count shown |
| Full-period test results read as applying to any selection | Overstated claim | C4b and C7 captions say no test was run for other selections |
| Filters produce wrong ratios | Wrong numbers | Ratios from sums; 40 build filter checks; 189 QA checks |
| C3, C6, C8, C9 ignore some filters | User confusion | Captions; filter behavior table (Section 5) |
| A small count is published or derivable | Disclosure | Minimum count on every mart count and derived count; matching totals across marts; C5 tooltip reduced (D13); C6 exception documented (D14) |
| Dashboard too complex | Not junior-appropriate | One page, two filters, nine visuals, no extra toggles |

### Other limitations
- The tax rate and the payment labels are undocumented by the source.
- The six Holm-family tests in Notebook 04 were all non-significant, so no segment difference is claimed.

---

## 13. Acceptance Criteria

| # | Criterion | Status |
|---|---|---|
| 1 | With no filter, every KPI equals Query 04: 53,820 transactions; Rp1,315,276,000; AOV (Paid) Rp25,251.52; 3.22%; 15.65% | Met |
| 2 | Outlet, payment label, category, and pair values equal Queries 07, 14 (except the unpublished two-item share), 12, and 13; part-of-day values equal Query 09 | Met |
| 3 | Sales (Including Tax) and Net Sales (Excluding Tax) are never mixed; "Revenue" does not appear as a metric name | Met |
| 4 | The mandatory caveats, the minimum-count note, and the filter exceptions (C3, C6, C8, C9) are visible on the dashboard | Met |
| 5 | The build and the app run without errors (the build needs the processed CSVs) | Met locally; the app also ran from a clean copy of the repository with only `dashboard/requirements.txt` (Section 10.5) |
| 6 | Raw and processed CSVs, Notebooks 01–05, and `sql/01–16` are unchanged, verified by checksums | Met |
| 7 | Outlet colors are consistent, number formats follow Section 7, and no labels collide at 1440 px | Met (see Section 10.4 for narrow screens) |
| 8 | Every published count in the marts, and every count derivable within a row or by subtraction across marts, is 0 or at least 5; no mart contains receipt-level information; the C6 catalog exception is documented | Met |

---

## Appendix — Audit Findings (Stage 6 planning)

**Data available (processed CSVs):**

| Table | Rows | Key columns |
|---|---|---|
| `transactions_cleaned` | 53,820 | `receipt_number`, `outlet`, `transaction_date`, `transaction_datetime`, `net_sales`, `tax`, `total_amount`, `is_zero_value`, `total_items`, `payment_method`, `use_loyalty_card` |
| `transaction_items` | 61,973 | `receipt_number`, `item_position` (1–2), `product_id`, `item_label` |
| `products_cleaned` | 96 | `product_id`, `product_name`, `variant`, `item_label`, `category`, `price` |

**Dimensions:**
- **Outlets:** SHOP001 (26,250 transactions), SHOP002 (10,817), SHOP003 (16,753); no location or size attributes.
- **Dates:** 2 Jan – 30 Sep 2025, 272 dates at every outlet; hours 07–22; SHOP003 trades from 09:00.
- **Products:** 96 item labels, 70 product names, 16 variants, 6 categories (Coffee 34, Menu Gedhe 19, Other 15, Tea 13, Snacks 9, Add on 6).
- **Payment labels:** BCA 42,805; Cash 10,913; GoFood 102.
- **Baskets:** 45,667 one-item and 8,153 two-item receipts; at most two items per receipt.
- **Flags:** `is_zero_value` and `use_loyalty_card` overlap 1:1 (1,733 transactions, all Cash).
