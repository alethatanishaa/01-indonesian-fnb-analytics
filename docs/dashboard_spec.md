# Stage 6 — Dashboard Design Specification

Project: Indonesian F&B Sales & Basket Analytics
Stage: 6 — Reporting & Dashboard
Status: Phases 1–5 complete (specification, data preparation, dashboard development, visual and analytical QA, documentation). Phase 6A (dependency isolation and clean-clone validation) complete. Phase 6B (Streamlit Community Cloud deployment) **Completed**. Phase 7 (final portfolio review) in progress. **The dashboard is deployed and publicly accessible.** The current version (commit `6d86491`) was verified publicly on 2 January 2027 (Section 10.9).
Deployment URL: <https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/>
Deployment environment: Streamlit Community Cloud, Python 3.12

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
| D12 | The weekday callout (C4b) is descriptive only. Its selection range follows the active filters, and it makes no "no weekday stands out" claim for untested selections. Since Stage 7.3.2 it opens with a statement that is explicitly about the full period. | Implemented (Phase 4, wording revised in Stage 7.3.2) |
| D13 | C5 tooltip shows only share of occurrences, occurrences, and catalog products. "Products recorded" and "average occurrences per product recorded" were removed from the tooltip and from the chart data, because Add on has 4 recorded products. | Decided and implemented (after Phase 4) |
| D14 | C6 keeps one dot per product and one table row per product. The four recorded Add on products are visible as individual catalog entities; Add on is not merged. | Decided (after Phase 4) |
| D15 | C10 compares each category's occurrence share with its share of reconstructed product sales value (catalog-price-based, incl. tax). It covers the whole period and all outlets and follows no filter. Paid occurrences are not published. | Implemented (Stage 7.2.1) |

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
- category and product occurrence, and category sales value reconstructed from catalog prices;
- basket size;
- the payment-label profile.

It is descriptive. It makes no causal claim and no recommendation that the data cannot support.

- **Technology:** Streamlit 1.69.0 + Plotly 7.3.0, reading eight small aggregated CSV marts built with DuckDB.
- **Validation:** the marts are checked automatically (130 checks) against the Stage 5 SQL queries before they are published. The dashboard was then checked against direct SQL in 9 filter scenarios and in a browser at five screen widths (Section 10).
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
- **How activity is spread over the day at each outlet, and whether that holds across months.** Over the full period, the evening has the highest average per active trading hour at every outlet, but the uplift is concentrated in three outlet-months (SHOP001 in June; SHOP002 and SHOP003 in March). After excluding those three outlet-months, the evening is 0.3%, 3.3%, and 0.5% above midday at SHOP001, SHOP002, and SHOP003 (`sql/17_day_part_by_outlet_month.sql`).

- **Which categories weigh more in sales value than in frequency.** Menu Gedhe has 20.3% of occurrences but 26.1% of reconstructed sales value; Snacks and Add on have less sales value than their frequency suggests (`sql/19_category_sales_value.sql`).

**What the dashboard cannot decide:**
- Staffing by part of day: the evening pattern is not consistent across months, its cause is unknown, and the data has no staffing or service-time information.
- Product promotion: product occurrence is close to an equal-probability pattern, and product sales value (reconstructed in Notebook 03) mainly follows catalog price. There is no cost data, so profitability is unknown.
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

**KPI cards:** five cards, each with a sub-line, so all eight KPIs are visible. A short explanation is always shown under the sub-line, so it does not depend on hovering.

| Card | Main value | Sub-line | Explanation on the card |
|---|---|---|---|
| Sales (Including Tax) | Rp1.32B | Net Sales Rp1.18B | Total of all receipts. Net sales exclude tax. |
| Transactions | 53,820 | Paid 52,087 | All receipts, including those with a total of zero. |
| AOV (Paid) | Rp25,252 | All Transactions Rp24,438 | Average transaction value for paid receipts. Zero-value transactions are excluded. |
| Two-Item Share | 15.65% | Of paid transactions | Paid receipts that list two items. No receipt lists more. |
| Zero-Value Share | 3.22% | 1,733 transactions | Share of all transactions with a total of zero. The cause is not confirmed. |

**C10 category metrics.** These are chart metrics, not KPI cards, and no filter applies to them (D15).

| Metric | Formula | Denominator |
|---|---|---|
| Occurrence share | Category product occurrences across all transactions / all product occurrences | 61,973 occurrences, including items on zero-value transactions |
| Sales value share | Category reconstructed sales value from paid product occurrences / total reconstructed sales value | Rp1,315,276,000, paid transactions only |
| Difference (pp) | Sales value share − occurrence share (all items) | — |

- The two shares use **different denominators**, so the difference reflects mainly catalog prices but also, slightly, the items on zero-value transactions. Occurrence share keeps all items so that it matches C5.
- Paid occurrence share (category paid occurrences / 60,240) has the same basis as sales value share. It is a supplementary analysis in Notebook 03, Section 7.4, and is not shown in C10. The conclusions are the same: no difference changes sign, and the largest change is 0.29 pp (Tea).

A line under the cards repeats the active selection (for example, "Jan 2025 – Sep 2025 · SHOP001, SHOP002, SHOP003").

---

## 5. Filters and Filter Behavior

There are two global filters, placed in one row under the header:
- **Month range:** a range slider over whole months, Jan 2025 – Sep 2025. The default is the full period.
- **Outlet:** pills (multi-select) for SHOP001, SHOP002, and SHOP003. All three are selected by default. If none is selected, the dashboard shows "Select at least one outlet." and stops.

The KPI cards and C1, C2, C4, C4b, C5, and C7 follow both filters. The other charts do not, and fall into three groups. A caption under the filters names these groups, and each of these charts also states its scope in its own caption.

| Group | Charts | Why |
|---|---|---|
| Month range only | C3 | A share of the month's sales needs all three outlets in the denominator |
| Outlet only | C6 (with C6b), C9 | Monthly detail would publish counts below 5, so these marts cover the whole period (Section 9.2) |
| No filter | C8, C10 | Detail by month or outlet would publish or reveal counts below 5, so these marts cover the whole period and all outlets (Section 9.2) |

Full detail by section:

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
| Category and product | C10 | **No** | **No**: whole-period mart | `mart_category_sales_value` |
| Basket and category | C7 | Yes | Yes | `mart_monthly_kpis` |
| Basket and category | C8 | **No** | **No**: whole-period mart | `mart_category_pairs` |
| Payment profile | C9 | **No** | Yes: outlet-level mart | `mart_payment_labels` |

**Full-period statements.** Some captions state a full-period finding that does not change with the filters, even when the chart above it does:
- **Written as fixed text in `app.py`:** the findings in C3, C4 (including 0.3%, 3.3%, and 0.5%), C5, C7, C8, and C10. They must be reviewed by hand if the data changes.
- **Calculated from the full-period marts:** the 195–201 range in C4b and the 590–715 range in C6.

The C4, C4b, C5, and C7 texts say "full period", and the C6, C8, and C10 captions say "whole period". C3 names April 2025.

---

## 6. Chart Specifications (as implemented)

C1–C10 use Plotly and have a tooltip and a short caption. Where there is a clear finding, the caption opens with it in bold, followed by the definition or caveat. Statistical terms such as Holm correction are kept in the "About the data" panel. The table summarizes the captions; the notes below it cover C4, C4b, C6, C7, C8, and C10 in more detail.

| ID | Title on the dashboard | Chart | Axes | Tooltip | Caption (summary) |
|---|---|---|---|---|---|
| C1 | Monthly sales (including tax) | Column, one series | X: month (Jan … Sep; "2025" as axis title). Y: Sales (Incl. Tax), Rp | Month, sales, transactions, trading days, daily sales, month over month | Months differ in length and January starts on 2 January; hover to compare daily sales and see the change from the month before |
| C2 | Sales by outlet (including tax) | Horizontal bar, outlet colors, label "Rp644.1M · 49.0%" | X: Sales (Incl. Tax). Y: outlet | Sales, share of all outlets, transactions, AOV (Paid) | Each percentage is the outlet's share of sales from all three outlets in the selected months, even when an outlet is deselected |
| C3 | Outlet share of monthly sales (%) | Line, three series, direct labels at the line ends, no legend | X: month. Y: share of the month's sales (%) | Outlet, month, share | SHOP003's share dropped in April 2025 and the cause is unknown; always shows all three outlets and follows the month range only. The chart also carries a "SHOP003 April: cause unknown" annotation when April is selected |
| C4 | Transactions per active trading hour, by part of day | Grouped bar, outlet colors, legend, value labels | X: part of day (07:00–09:59, 10:00–16:59, 17:00–22:59). Y: average transactions per active trading hour | Outlet, part of day, average, transactions, active trading hours | Evening activity is not consistently higher across all outlet-months; the full-period uplift is concentrated in three combinations. A second caption defines the active trading hour and notes that SHOP003 records no transactions before 09:00 |
| C4b | Weekday pattern | Text callout | — | — | See below |
| C5 | Category share of item occurrences | Horizontal bar | X: share of occurrences (%). Y: category | Share of occurrences, occurrences, catalog products | How often each category appears on receipts, not units sold or sales value; over the full period, categories with more products in the catalog appear more often (Query 12) |
| C6 | Occurrences per product, Jan – Sep 2025 | Dot plot, one dot per product, fixed vertical offset per product within its category | X: occurrences (axis starts at 0). Y: category | Product, category, occurrences | No clear product favorites emerge from transaction frequency; occurrences are not units sold, sales value, or profit; whole period, outlet filter only |
| C6b | Product table (expander under C6) | Sortable table | — | — | Rank, product, category, occurrences, share |
| C7 | Two-item share of paid transactions, by outlet | Bar, value labels | X: outlet. Y: two-item share (%) | Share, paid two-item transactions, paid transactions | Over the full period, no significant difference in basket size was detected between outlets, parts of the day, or weekdays and weekends; this does not prove that they are identical; no test for other selections |
| C8 | Top 10 category pairs on two-item receipts | Horizontal bar | X: share of two-item receipts (%). Y: category pair | Share, receipts | The most frequent pair reflects category activity and does not by itself establish a meaningful association or profitable bundle opportunity; whole period, all outlets, no filter |
| C9 | Payment labels, Jan – Sep 2025 | Horizontal bar and a compact table | X: share of transactions (%). Y: payment label | Share, transactions | The source does not document what the labels mean; GoFood is not a confirmed delivery channel, and its small count makes its AOV imprecise; whole period, outlet filter only |
| C10 | Category Occurrence vs Sales Value Share | Grouped horizontal bar, two series, value labels, legend "Occurrence share (all items)" / "Sales value share (paid items)" | X: share of total (%). Y: category (most occurrences first) | Occurrence share: share, occurrences, basis (all recorded occurrences). Sales value share: share, reconstructed value, difference in pp, basis (paid transactions, catalog prices incl. tax) | Menu Gedhe contributes more to sales value than its frequency suggests, Snacks and Add on less; the two shares have different denominators. A second caption says that sales value is reconstructed from catalog prices incl. tax, is not directly recorded item-level revenue, and is not profit; whole period, no filter |

**C4 day-part finding.** The caption on the dashboard reads:

> Evening activity is not consistently higher across all outlet-months; the full-period uplift is concentrated in three combinations: SHOP001 in June, and SHOP002 and SHOP003 in March. Without them, evenings are only 0.3% (SHOP001), 3.3% (SHOP002), and 0.5% (SHOP003) above midday. The cause is unknown, so this should not be read as a stable pattern.

- **Scope:** this is a full-period finding from `sql/17_day_part_by_outlet_month.sql`. The bars follow both filters, but the percentages in the caption do not.
- **Active trading hour:** an outlet-date-hour with at least one recorded transaction. C4 divides transactions by these hours (Query 09).
- **Calendar-day approach:** Notebook 03 divides by every calendar day for each hour slot, so hours without transactions count as zero. Its values are not directly comparable with C4, but both approaches lead to the same conclusion:

| Evening vs. midday, full period | SHOP001 | SHOP002 | SHOP003 |
|---|---:|---:|---:|
| Active trading hours (C4) | +24.4% | +14.9% | +13.9% |
| Active trading hours, without the three outlet-months | +0.3% | +3.3% | +0.5% |
| Calendar hour slots (Notebook 03) | +27.1% | +24.8% | +15.7% |
| Calendar hour slots, without the three outlet-months | +0.3% | +4.4% | +0.4% |

**C4b weekday callout (D12).** The callout has three parts:
- **Full period, all outlets:** "Over the full period, daily transaction volume is similar across weekdays and weekends, with only small differences: about 195–201 transactions per day for all outlets combined." The range is the lowest and highest weekday average (194.97–200.77).
- **Current selection:** the lowest and highest weekday average for the active filters, with the weekday names.
- **Small print:** the number of dates per weekday; a note that larger gaps can appear by chance with a short month range; and that daily volume was compared descriptively, without a statistical test.

"Similar" does not mean identical. Notebook 04 tested weekdays against weekends for basket size (two-item share), not for transaction volume.

**C6 product frequency.** The caption opens with "No clear product favorites emerge from transaction frequency."
- Across all outlets, each recorded product appears on 590–715 receipts. This range always covers all outlets, while the dots follow the outlet filter.
- A small difference in rank does not show a meaningful difference in popularity. The ranks in C6b only order the table.
- Occurrences are not units sold, sales value, or profit.

**C7 and the statistical tests.** Notebook 04 ran six pre-specified tests on the full period: five on basket size (between outlets, between parts of the day within each of the three outlets, and between weekdays and weekends) and one on the category-pair mix between outlets. None was significant after Holm correction. This means that no difference was detected, not that the groups are identical. The "About the data" panel states the tests and the correction.

**C8 category pairs.** The caption states that the most frequent pair (Coffee + Menu Gedhe) reflects how active the categories are:
- Large categories have more chances to appear together, and the analysis found no strong association.
- Pair frequency does not by itself establish a meaningful association or a profitable bundle opportunity.
- Cost and margin data are not available.

**C10 shares.** The caption explains both measures in plain language. Formulas and values are in Section 4.
- **Occurrence share (all items)** shows how often a category appears. Its denominator is all item occurrences.
- **Sales value share (paid items)** shows the contribution to sales value. It uses paid item occurrences only, and its denominator is total reconstructed sales value.
- Sales value is reconstructed from catalog prices, including tax. It is not directly recorded item-level revenue, and it is not profit.

**C9 table columns:** payment label, transactions, zero-value, paid, AOV (Paid). There is no two-item share by label (D10).

**Merged or removed:**
- The weekday chart is replaced by a text callout.
- There is no sales-by-product chart. Product sales value can be reconstructed from catalog prices (Notebook 03, Section 7.4), but the ranking mostly reflects price, its top order is not stable, and by outlet it could reveal small zero-value counts. C10 shows categories only.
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
| Second measure | Lighter slate `#8593A3` | Only for sales value share in C10; occurrence share keeps `#4A5A6A`, as in C5. Every bar has a value label, so the series do not rely on color alone |
| Outlets | SHOP001 `#257de0`, SHOP002 `#f47230`, SHOP003 `#00b894` | The first three slots of a categorical palette validated as colorblind-safe for all pairs |

- Outlet colors are used only in C2, C3 and C4, and stay the same when filters change.
- The orange and aqua steps have less than 3:1 contrast on white, so they are always paired with direct labels or tooltip values.
- Status colors (red / green) are not used: the dashboard is descriptive, not a "good / bad" judgment.

**Typography:** Streamlit's default font (Source Sans).
- Title 28 px; chart titles as Markdown level-5 headings.
- KPI value 28 px semibold; KPI label and sub-line 13 px; KPI explanation 12 px.
- Chart text 12 px; captions in Streamlit's caption style.

**KPI cards:** left-aligned label, large value, gray sub-line, and a short gray explanation, in a responsive grid (five per row on wide screens, two per row on phones). There are no delta arrows, because there is no fair comparison period.

**Charts:**
- Thin grid on the value axis only; no borders; bar axes start at zero.
- Axis ticks for rupiah use M and B (for example, Rp150M, Rp0.5B).
- Month axes show "Jan" … "Sep" with "2025" as the axis title; tooltips show the full month ("May 2025").
- The Plotly mode bar is hidden.

**Layout:** one scrolling page, in this order: header → filter row → KPI cards → [C1 | C2] → C3 → [C4 | C4b] → [C5 | C6] → C10 → [C7 | C8] → C9 (bar | table) → About the data → attribution line. Streamlit stacks paired columns into one column on narrow screens.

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
│ explanation  │ explanation  │ explanation  │ explanation  │ explanation  │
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
├──────────────────────────────────────┴───────────────────────────────────┤
│ C10 Category occurrence share vs. sales value share                      │
│    (whole period, all outlets; follows no filter)                        │
├──────────────────────────────────────┬───────────────────────────────────┤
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
| `requirements.txt` (root) | Analysis environment: notebooks 01–05, rebuilding the marts with `dashboard/build_data.py`, and running the dashboard locally | pandas, numpy, jupyter, ipykernel, matplotlib, seaborn, duckdb, streamlit, plotly |
| `dashboard/requirements.txt` | Dashboard runtime and deployment | `streamlit==1.69.0`, `plotly==7.3.0`, `pandas==3.1.2`, `numpy==2.6.0` |

- The dashboard pins are the versions the dashboard was validated with, and they match the root file.
- `dashboard/app.py` imports only Streamlit, Plotly, pandas, and `metrics.py`; `metrics.py` imports only pandas and NumPy (checked from the import statements). The dashboard runtime therefore does not need DuckDB, Jupyter, ipykernel, matplotlib, or seaborn. DuckDB is needed only to rebuild the marts.
- Streamlit Community Cloud looks for a dependency file in the entrypoint's directory before the repository root, so a deployment with the entrypoint `dashboard/app.py` uses `dashboard/requirements.txt`. The configuration file stays at the repository root (`.streamlit/config.toml`).

---

## 9. Data Architecture

### 9.1 Flow

```mermaid
flowchart LR
    R[data/raw/*.csv<br/>local, gitignored] --> N2[Notebook 02]
    N2 --> P[data/processed/*.csv<br/>local, gitignored]
    P --> B[dashboard/build_data.py<br/>DuckDB in-memory]
    S[dashboard/sql/01–08<br/>mart queries] --> B
    Q[sql/01, 04–16, 18–19<br/>Stage 5, unchanged] -->|reconciliation| B
    K[dashboard/metrics.py<br/>KPI formulas] --> B
    B -->|all checks pass| M[dashboard/data/*.csv<br/>8 aggregated marts]
    M --> A[dashboard/app.py<br/>Streamlit]
    K --> A
    A --> V[Plotly charts]
```

**Responsibilities:**
- `dashboard/sql/01–08`: one query per mart (the single source of truth for the marts).
- `dashboard/build_data.py`: builds, checks, and publishes the marts.
- `dashboard/metrics.py`: every KPI and chart metric (pandas only, no Streamlit).
- `dashboard/app.py`: UI, filters, layout, formatting, and charts. It contains no SQL and no metric formula; it reads the eight marts once per session (`st.cache_data`).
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
| `mart_category_sales_value` | category (whole period, all outlets) | 6 | 2,649 occurrences | C10 | None |

**Columns:**
- `mart_daily_sales`: `transaction_date`, `month`, `weekday_number`, `weekday`, `outlet`, `transactions`, `sales_incl_tax`
- `mart_monthly_kpis`: `month`, `outlet`, `days`, `transactions`, `paid_transactions`, `zero_value_transactions`, `two_item_transactions`, `paid_two_item_transactions`, `sales_incl_tax`, `net_sales_excl_tax`
- `mart_hourly_activity`: `month`, `outlet`, `hour_of_day`, `day_part`, `transactions`, `active_trading_hours`
- `mart_category_occurrence`: `month`, `outlet`, `category`, `category_catalog_products`, `occurrences`
- `mart_product_occurrence`: `outlet`, `product_id`, `item_label`, `category`, `occurrences`
- `mart_payment_labels`: `outlet`, `payment_label`, `transactions`, `paid_transactions`, `zero_value_transactions`, `sales_incl_tax`, `net_sales_excl_tax`
- `mart_category_pairs`: `category_a`, `category_b`, `category_pair`, `receipts`
- `mart_category_sales_value`: `category`, `occurrences` (all transactions), `sales_value_incl_tax` (catalog price × occurrences on paid transactions, in rupiah)

**Grain decisions:**

| Candidate grain | Problem | Chosen instead |
|---|---|---|
| date × outlet × payment label | 87 rows describe a single transaction (84 GoFood, 3 Cash) | outlet × payment label |
| month × outlet × payment label | 4 GoFood rows hold 1 transaction | outlet × payment label |
| date × outlet with zero-value, paid, and two-item counts | Daily zero-value counts are 1–4 in 643 rows, two-item counts in 113 rows; paid = transactions − zero-value would also reveal them | Daily mart keeps only transactions and sales; the counts move to `mart_monthly_kpis` (smallest 33) |
| month × outlet × product | 3 rows below 5 (SHOP002 Jan Soft Tea 4; SHOP002 Apr Extra Shot (Arabica) 3; SHOP003 Apr Espresso Arabica (Basic Espresso) 4). Deleting them would not protect them: monthly items (transactions + two-item transactions) minus the published products gives them back. | Category detail at month × outlet × category (smallest 26); product detail at outlet × product (smallest 107) |
| outlet × payment label with paid two-item count | GoFood at SHOP002 = 3; deleting only that value would not protect it (the outlet's two-item total in `mart_monthly_kpis` minus BCA and Cash gives it back), and a GoFood share built without it would be wrong | The two-item count is not published by payment label; C9 has no two-item share |
| month × outlet × category with sales value | The zero-value count could be worked out from the value and the public catalog prices; 40 of 162 cells would be 1–4 | Category, whole period (smallest non-zero count 60) |
| outlet × product with sales value | Same problem: 14 of 282 cells would be 1–4 | Not published |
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
  - pairs = all two-item transactions;
  - category sales value = categories (occurrences) and = monthly (total sales).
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
  - `category_pairs(pairs)` and `category_sales_value(category_sales)` have no filter parameters.
- **KPI cards, C2, C3, and C7** use `mart_monthly_kpis`.
- **C1** uses `mart_monthly_kpis` for sales and AOV, and `mart_daily_sales` for trading days. Month-over-month change is computed before the month filter, so the first selected month is still compared with the month before it (as in Query 05).
- **C2 shares** use all three outlets in the selected months as the denominator.
- **`category_occurrence`** still returns "products recorded" and "occurrences per product recorded", because `build_data.py` uses them to reconcile with Query 12. The dashboard does not display them (D13).

### 9.5 Build and validation (`dashboard/build_data.py`)

The build runs these steps:
1. Opens an in-memory DuckDB database (temp directory set to the system temp folder, `threads = 1`) with views over `data/processed/*.csv`, as in Notebook 05.
2. Runs `dashboard/sql/01–08`.
3. Writes the marts to a temporary folder and reads them back.
4. Runs all checks on the files that will be published. Full data is used only inside the script, for the internal and filter checks; it is never written to a published file.
5. Only if every check passes, copies the files to `dashboard/data/` and removes any other `mart_*.csv` there. Otherwise it writes nothing and exits with status 1.

**Checks (130):**

| Group | Checks | What they verify |
|---|---|---|
| Publication | 48 | Exact schema; no receipt-level columns; no receipt numbers in any value; no duplicate keys on the grain; complete grain (expected row count); no missing values |
| Disclosure | 18 | Every count is 0 or ≥ 5 (8 marts); every count derived within a row is 0 or ≥ 5; totals shared by two marts match exactly (9 checks) |
| Internal (full data) | 2 | Every recorded product appears in every month × outlet (94 × 27); zero-value items per category are 0 or ≥ 5 for the whole period |
| Stage 5 reconciliation | 17 | Q01, Q04–Q16, Q18, and Q19 reproduced from the published marts through `metrics.py`. Q14's two-item share is not compared because it is not published. Q02 and Q03 are source-quality checks with no mart equivalent. |
| Filter checks | 40 | For four filter scenarios (no filter; SHOP002; SHOP001 + SHOP003 Feb–Apr; SHOP003 Apr), the KPI cards, C1, C2, C3, C4, C4b, C5, C6, C7, and C9 are compared with direct SQL on the full processed data |
| Filter design | 5 | C3 has no outlet parameter; C6 and C9 have no month parameter; C8 and C10 have no filter parameters |

**Negative tests (run during Phase 2 with a script outside the repository):** 14 deliberate faults were each caught, and the build wrote nothing: a changed value; a duplicate key; a `receipt_number` column; a receipt number as a value; a published count of 3; a count of 2 derivable within a row; the GoFood paid two-item column re-added; cells deleted, leaving a remainder; a missing product row; a missing value; C3 following the outlet filter; AOV (Paid) with the wrong denominator; an average of monthly percentages; C2 shares of selected outlets only.

**Reproducibility:** consecutive builds produce byte-identical CSVs.

```bash
source .venv/bin/activate
python dashboard/build_data.py     # needs data/processed/*.csv (Notebook 02)
streamlit run dashboard/app.py     # needs only dashboard/data/*.csv
```

The build needs the analysis environment (root `requirements.txt`, which includes DuckDB). The dashboard also runs in a dashboard-only environment installed from `dashboard/requirements.txt` (Section 10.5).

### 9.6 Privacy decisions for the dashboard

- **What is published:** eight aggregated marts. There are no receipt numbers, timestamps, item lists, or transaction-level rows, in the marts or in the dashboard.
- **Minimum count:** the rule in Section 9.3 applies to published aggregate metrics.
- **C5 (D13):** the tooltip shows only share of occurrences, occurrences, and catalog products (Add on: 4.27%, 2,649, 6). "Products recorded" (4 for Add on) and "occurrences per product recorded" (from which 4 could be recovered) were removed from the tooltip and from the chart data sent to the browser.
- **C6 (D14):** C6 and its table show each recorded product as an individual catalog entity, with its whole-period occurrences (at least 107 per outlet). A reader can therefore count the four recorded Add on products in C6. This is an accepted exception: the minimum count applies to aggregate metrics about transactions, not to the number of catalog entities that are themselves the subject of the chart. The dashboard does not claim that no value of 1–4 can be learned from it.
- **C10 (D15):** category sales value is published only for the whole period and all outlets, without paid occurrences. Even if the catalog prices are used to work out zero-value counts per category, the smallest non-zero count is 60.
- **Receipt numbers in the notebooks:** Notebooks 01 and 02 show a few sample receipt numbers to document the column format and trace rows before and after cleaning. They are left unmasked because the same values are in the public, anonymized source dataset. They do not appear in the marts or the dashboard.
- **Residual risk:** the source dataset is described as anonymous, and the dashboard publishes only aggregates. This lowers, but does not remove, all privacy risk; the aggregates still describe a real business.

---

## 10. Implementation and QA Results (Phases 3–4, 6A, and 6B)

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

The dashboard was tested from a copy of the repository that simulates the state after the Stage 6 commit. This was a local test, run before the deployment (Section 10.6).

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

### 10.6 Post-deployment validation (Phase 6B)

The deployed app was tested on 2 January 2027 as an anonymous visitor: no login, no authorization header, and empty cookies and local storage.

| Setting | Value |
|---|---|
| URL | <https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/> |
| Environment | Streamlit Community Cloud, Python 3.12 |
| Repository and branch | `alethatanishaa/01-indonesian-fnb-analytics`, `main` |
| Entrypoint | `dashboard/app.py` |

| Test | Result |
|---|---|
| HTTP anonymous access | PASS |
| Fresh browser context #1 | PASS |
| Fresh browser context #2 | PASS |
| KPI rendering | 5/5 PASS |
| C1–C9 rendering | 9/9 PASS |
| Filter functionality (desktop) | PASS |
| C5 tooltip privacy | PASS |
| C6 product table | PASS |
| Mobile 390 px | PASS with cosmetic limitations |

- **Access:** the HTTP request ended with status 200 on the same URL, after automatic redirects through Streamlit's authentication route. No login or `not_found` page appeared.
- **KPI cards (default filters):** Rp1.32B, 53,820, Rp25,252, 15.65%, and 3.22%, as in Section 4.
- **Filters (desktop, 1440 px):** two selections were tested, and the five main KPI values matched the values computed from the marts with `metrics.py`.

| Selection | Sales | Transactions | AOV (Paid) | Two-item share | Zero-value share |
|---|---|---|---|---|---|
| SHOP002 deselected | Rp1.05B | 43,003 | Rp25,281 | 15.81% | 3.09% |
| February–September 2025 | Rp1.18B | 48,448 | Rp25,250 | 15.64% | 3.21% |

- **C5 tooltip:** all six categories showed only share of occurrences, occurrences, and catalog products, as decided in D13.
- **C6 product table:** 94 products, with the expected top three.
- **Mobile (390 px):** all KPI cards and charts rendered without horizontal page overflow. Two cosmetic limitations: C3's month labels are vertical, and the Streamlit badge covers part of the lower-right corner.
- **Not tested on the deployed app:** the filters and the product table on mobile, tooltips other than C5, and the Community Cloud logs. The full analytical QA (Section 10.2) was run before deployment and was not repeated on the live app.

### 10.7 Category sales value chart (Stage 7.2.1)

C10 and `mart_category_sales_value` were added on 2 January 2027, after the deployment checks above. Results in Sections 10.1–10.6 that mention seven marts, nine charts, or 117 checks describe the earlier version.

| Check (local) | Result |
|---|---|
| Mart build | 130 of 130 checks; the seven earlier marts are byte-identical; two builds give the same new mart |
| C1–C9, KPI cards, weekday callout, C6 and C9 tables, before vs. after | Identical in five filter selections (default; SHOP001 + SHOP003; SHOP003; April; SHOP001 February–June) |
| C10 with the same filters | Unchanged, as designed |
| App started from a copy without the `data/` folder | No errors; 10 charts |
| Browser at 1440, 760, and 390 px | 10 charts, no horizontal page overflow, C10 tooltips correct |
| Deployed app | Not tested at the time; deployed later with commit `6d86491` and verified (Section 10.9) |

### 10.8 Dashboard text revision (Stage 7.3.2)

The KPI explanations, captions, weekday callout, and "About the data" panel were rewritten for nontechnical readers on 2 January 2027. No metric, filter, mart, or chart data changed.

| Check (local) | Result |
|---|---|
| C1–C10 (data, labels, and tooltips), KPI values, weekday callout values, C6 and C9 tables, before vs. after | Identical in six filter selections (default; SHOP001 + SHOP003; SHOP003; April; June; SHOP001 February–June) |
| No outlet selected | Shows "Select at least one outlet.", as before |
| Browser at 1440, 760, and 390 px | 10 charts and 10 tooltips at each width; no horizontal page overflow, clipped text, or JavaScript errors |
| Deployed app | Not tested at the time; deployed later with commit `6d86491` and verified (Section 10.9) |

### 10.9 Public verification of commit `6d86491`

Commit `6d86491` was deployed on 2 January 2027. It added C10 and the revised text (Sections 10.7 and 10.8). The public app was then tested without signing in.

| Test on the public app | Result |
|---|---|
| Access and errors | HTTP 200; no application or JavaScript errors |
| KPI cards | Five cards with explanations; default values as in Section 4 |
| C1–C10 | All ten rendered; chart data and text identical to a local run of the same commit, with default filters, without SHOP002, and for February–September |
| C10 | Unchanged by both filters; tooltip values match `mart_category_sales_value` |
| Tooltips (1440 px) | 10 of 10 |
| Layout at 1440, 760, and 390 px | No horizontal overflow, overlapping components, or clipped text |
| Community Cloud logs | Not tested |

**Incident after the deployment.** At first, the page stopped at C10 with an `AttributeError`, although the deployed files were correct. The running process most likely still held the earlier `metrics.py` in memory; the same error was reproduced locally. Rebooting the app resolved it without a code change. The recovery step is in `docs/deployment_guide.md`, Section 6.

### 10.10 "About the data" additions (Stage 7.5)

Two limitations from the README were added to the "About the data" panel on 2 January 2027: the undocumented anonymization and preparation of the data, and the volume shifts at the start of several months. No metric, filter, mart, or chart changed. The change was tested locally; the deployed app was not tested at the time.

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
| 6B. Streamlit Community Cloud deployment | Live URL | [Public dashboard](https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/) deployed from GitHub; URL in the README; post-deployment validation (Section 10.6). README screenshots added from the public app. | Completed |
| 7. Final portfolio review | Portfolio-ready | Independent review of the deployed dashboard and repository; dashboard text revised in Stage 7.3.2 (Section 10.8) | In progress |

The dashboard is deployed at <https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/>.

---

## 12. Risks and Limitations

### Mandatory caveats (visible on the dashboard)
- Product occurrence is not units sold, and there is no quantity column and no recorded amount per item.
- Category sales value is reconstructed from catalog prices and paid occurrences. It is not directly recorded item-level revenue, and it is not profit.
- Category pairs are co-occurrence, not affinity or preference. Pair frequency does not establish a profitable bundle.
- There is no cost or margin data, so profit is unknown.
- Payment labels are undocumented; GoFood is a payment label, not a confirmed delivery channel (only 102 transactions).
- The cause of zero-value transactions is not confirmed. They are not confirmed redemptions.
- The evening uplift is concentrated in three outlet-months and is not a stable pattern; its cause is unknown.
- The cause of SHOP003's April drop (April sales 55.1% below its average for the other months) is unknown.
- The data covers three outlets, January–September 2025, only.

### Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Reconstructed sales value read as recorded revenue or profit | Overstated claim | Captions under C10 and "About the data" state that it relies on catalog prices, that no item-level revenue is recorded, and that it is not profit |
| Product ranks read as "best sellers", or occurrences read as units sold | False claim | Dot plot; the C6 caption opens with "No clear product favorites" and says that occurrences are not units sold, sales value, or profit |
| Category pairs read as affinity or as a bundle recommendation | False claim | The C8 caption says that frequency does not by itself establish a meaningful association or profitable bundle opportunity, and that cost and margin data are unavailable |
| Zero-value transactions read as loyalty redemptions or losses | Unsupported claim | KPI card: "The cause is not confirmed."; "About the data" says they are not confirmed redemptions |
| Evening uplift read as a stable pattern | Overstated claim | The C4 caption opens with the corrected finding and names the three outlet-months |
| Full-period C4 percentages read as results for the current selection | Wrong reading | The caption says "full-period uplift"; the percentages do not follow the filters (Section 5) |
| April drop read as a closure or operational issue | Causal claim | "Cause unknown" annotation and caption on C3 |
| GoFood read as a delivery channel | Unsupported claim | Called a "payment label"; transaction count shown |
| Full-period test results read as applying to any selection, or as proof that groups are identical | Overstated claim | The C7 caption covers both points; C4b says daily volume was compared without a statistical test |
| Filters produce wrong ratios | Wrong numbers | Ratios from sums; 40 build filter checks; 189 QA checks |
| C3, C6, C8, C9, C10 ignore some filters | User confusion | Grouped caption under the filters; scope in each chart caption; filter tables (Section 5) |
| Fixed text becomes outdated if the data changes | Wrong text next to correct charts | Fixed statements are listed in Section 5; review them after any data change |
| A small count is published or derivable | Disclosure | Minimum count on every mart count and derived count; matching totals across marts; C5 tooltip reduced (D13); C6 exception documented (D14) |
| Dashboard too complex | Not junior-appropriate | One page, two filters, ten charts, no extra toggles |

### Other limitations
- The tax rate, the payment labels, and the meaning of the loyalty flag are undocumented by the source.
- The source describes the dataset as real, anonymized transaction data, but does not fully explain the anonymization method or how the dataset was prepared. The README and the "About the data" panel state this.
- Daily volume shifts at the start of several months at more than one outlet, and the cause is unknown. The README and the "About the data" panel state this.
- The six Holm-family tests in Notebook 04 were all non-significant, so no segment difference is claimed. This does not prove that the segments are identical.

---

## 13. Acceptance Criteria

| # | Criterion | Status |
|---|---|---|
| 1 | With no filter, every KPI equals Query 04: 53,820 transactions; Rp1,315,276,000; AOV (Paid) Rp25,251.52; 3.22%; 15.65% | Met |
| 2 | Outlet, payment label, category, and pair values equal Queries 07, 14 (except the unpublished two-item share), 12, and 13; part-of-day values equal Query 09 | Met |
| 3 | Sales (Including Tax) and Net Sales (Excluding Tax) are never mixed; "Revenue" does not appear as a metric name | Met |
| 4 | The mandatory caveats, the minimum-count note, and the filter exceptions (C3, C6, C8, C9, C10) are visible on the dashboard | Met |
| 5 | The build and the app run without errors (the build needs the processed CSVs) | Met locally; the app also ran from a clean copy of the repository with only `dashboard/requirements.txt` (Section 10.5), and it runs on Streamlit Community Cloud (Section 10.6) |
| 6 | At the end of Stage 6, raw and processed CSVs, Notebooks 01–05, and `sql/01–16` were unchanged, verified by checksums | Met at the end of Stage 6. Notebooks 02–05 were revised later, during Stages 7.1 and 7.2 |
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
