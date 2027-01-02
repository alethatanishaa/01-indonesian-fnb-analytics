"""KPI and chart metrics for the Stage 6 dashboard.

Every function reads the published marts (dashboard/data/*.csv) and returns a small
DataFrame or dict. The rules used throughout:

* Ratios are always recomputed from summed numerators and denominators after
  filtering. Stored ratios or percentages are never averaged.
* Each function accepts only the filters its chart follows. A filter that a chart
  must ignore is not a parameter, so it cannot be applied by mistake:
    - monthly_outlet_share (C3) always uses all three outlets.
    - product_occurrence (C6) and payment_profile (C9) follow the outlet filter only.
    - category_pairs (C8) and category_sales_value (C10) follow no filter.
* Filters are lists: months as "YYYY-MM" strings and outlets as outlet codes.
  None means "no filter". Filters select whole months, which is why the KPI
  counts can be published at month x outlet (mart_monthly_kpis).

Definitions match Notebooks 01-05 and sql/04_headline_kpis.sql.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

OUTLETS = ("SHOP001", "SHOP002", "SHOP003")


def apply_filters(frame: pd.DataFrame, months=None, outlets=None) -> pd.DataFrame:
    """Keep rows in the selected months and outlets. None means no filter."""
    mask = pd.Series(True, index=frame.index)
    if months is not None:
        mask &= frame["month"].isin(list(months))
    if outlets is not None:
        mask &= frame["outlet"].isin(list(outlets))
    return frame.loc[mask]


def ratio(numerator, denominator):
    """Safe division: NaN instead of an error when the denominator is zero."""
    numerator = np.asarray(numerator, dtype="float64")
    denominator = np.asarray(denominator, dtype="float64")
    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.where(denominator == 0, np.nan, numerator / denominator)
    return result.item() if result.ndim == 0 else result


# -----------------------------------------------------------------------------
# KPI cards (mart_monthly_kpis)
# -----------------------------------------------------------------------------
def kpis(monthly: pd.DataFrame, months=None, outlets=None) -> dict:
    """Headline KPIs for the selected months and outlets (definitions as in Query 04)."""
    m = apply_filters(monthly, months, outlets)
    sales = m["sales_incl_tax"].sum()
    transactions = m["transactions"].sum()
    paid = m["paid_transactions"].sum()
    zero_value = m["zero_value_transactions"].sum()
    paid_two_item = m["paid_two_item_transactions"].sum()
    return {
        "sales_incl_tax": int(sales),
        "net_sales_excl_tax": float(m["net_sales_excl_tax"].sum()),
        "transactions": int(transactions),
        "paid_transactions": int(paid),
        "zero_value_transactions": int(zero_value),
        "zero_value_share_pct": 100 * ratio(zero_value, transactions),
        "aov_all": ratio(sales, transactions),
        "aov_paid": ratio(sales, paid),
        "two_item_transactions": int(m["two_item_transactions"].sum()),
        "paid_two_item_share_pct": 100 * ratio(paid_two_item, paid),
    }


# -----------------------------------------------------------------------------
# C1 monthly trend, C2 outlet sales, C3 monthly outlet share (mart_monthly_kpis)
# -----------------------------------------------------------------------------
def monthly_trend(monthly: pd.DataFrame, daily: pd.DataFrame, months=None, outlets=None) -> pd.DataFrame:
    """C1: monthly sales with daily sales, AOV (Paid), and month-over-month change.

    Trading days are the distinct dates in mart_daily_sales for the selected
    outlets. The month-over-month change is computed on every month before the
    month filter is applied, so the first selected month is still compared with
    the calendar month before it (as in Query 05).
    """
    trend = (
        apply_filters(monthly, outlets=outlets)
        .groupby("month", as_index=False)[["sales_incl_tax", "transactions", "paid_transactions"]]
        .sum()
    )
    days = (
        apply_filters(daily, outlets=outlets)
        .groupby("month", as_index=False)
        .agg(days=("transaction_date", "nunique"))
    )
    trend = trend.merge(days, on="month", how="left").sort_values("month", ignore_index=True)
    trend["daily_sales_incl_tax"] = ratio(trend["sales_incl_tax"], trend["days"])
    trend["aov_paid"] = ratio(trend["sales_incl_tax"], trend["paid_transactions"])
    trend["sales_mom_pct"] = 100 * (trend["sales_incl_tax"] / trend["sales_incl_tax"].shift() - 1)
    trend["transactions_mom_pct"] = 100 * (trend["transactions"] / trend["transactions"].shift() - 1)
    if months is not None:
        trend = trend[trend["month"].isin(list(months))].reset_index(drop=True)
    return trend


def outlet_summary(monthly: pd.DataFrame, months=None, outlets=None) -> pd.DataFrame:
    """C2: sales, transactions, and AOV by outlet.

    Shares use all three outlets in the selected months as the denominator, so an
    outlet keeps its real share when the other outlets are filtered out.
    """
    summary = (
        apply_filters(monthly, months=months)
        .groupby("outlet", as_index=False)[
            ["sales_incl_tax", "net_sales_excl_tax", "transactions", "paid_transactions"]
        ]
        .sum()
        .sort_values("outlet", ignore_index=True)
    )
    summary["sales_share_pct"] = 100 * ratio(summary["sales_incl_tax"], summary["sales_incl_tax"].sum())
    summary["transaction_share_pct"] = 100 * ratio(summary["transactions"], summary["transactions"].sum())
    summary["aov_all"] = ratio(summary["sales_incl_tax"], summary["transactions"])
    summary["aov_paid"] = ratio(summary["sales_incl_tax"], summary["paid_transactions"])
    if outlets is not None:
        summary = summary[summary["outlet"].isin(list(outlets))].reset_index(drop=True)
    return summary


def monthly_outlet_share(monthly: pd.DataFrame, months=None) -> pd.DataFrame:
    """C3: each outlet's share of the month's sales.

    There is deliberately no outlet parameter: a share of the month needs all three
    outlets in the denominator, so this chart ignores the outlet filter.
    """
    shares = (
        apply_filters(monthly, months=months)[["month", "outlet", "sales_incl_tax", "transactions"]]
        .copy()
    )
    month_total = shares.groupby("month")["sales_incl_tax"].transform("sum")
    shares["share_of_month_sales_pct"] = 100 * ratio(shares["sales_incl_tax"], month_total)
    return shares.sort_values(["month", "outlet"], ignore_index=True)


def two_item_share_by_outlet(monthly: pd.DataFrame, months=None, outlets=None) -> pd.DataFrame:
    """C7: share of paid transactions that contain two items, by outlet."""
    shares = (
        apply_filters(monthly, months, outlets)
        .groupby("outlet", as_index=False)[["paid_transactions", "paid_two_item_transactions"]]
        .sum()
        .sort_values("outlet", ignore_index=True)
    )
    shares["paid_two_item_share_pct"] = 100 * ratio(
        shares["paid_two_item_transactions"], shares["paid_transactions"]
    )
    return shares


# -----------------------------------------------------------------------------
# C4b weekday callout (mart_daily_sales)
# -----------------------------------------------------------------------------
def weekday_profile(daily: pd.DataFrame, months=None, outlets=None) -> pd.DataFrame:
    """C4b: average transactions and sales per date, by weekday (as in Query 08)."""
    profile = (
        apply_filters(daily, months, outlets)
        .groupby(["weekday_number", "weekday"], as_index=False)
        .agg(
            dates=("transaction_date", "nunique"),
            transactions=("transactions", "sum"),
            sales_incl_tax=("sales_incl_tax", "sum"),
        )
        .sort_values("weekday_number", ignore_index=True)
    )
    profile["avg_transactions_per_day"] = ratio(profile["transactions"], profile["dates"])
    profile["avg_sales_incl_tax_per_day"] = ratio(profile["sales_incl_tax"], profile["dates"])
    return profile


# -----------------------------------------------------------------------------
# C4 day parts (mart_hourly_activity)
# -----------------------------------------------------------------------------
def day_part_activity(hourly: pd.DataFrame, months=None, outlets=None) -> pd.DataFrame:
    """C4: average transactions per active trading hour, by outlet and day part (Query 09)."""
    activity = (
        apply_filters(hourly, months, outlets)
        .groupby(["outlet", "day_part"], as_index=False)[["transactions", "active_trading_hours"]]
        .sum()
        .sort_values(["outlet", "day_part"], ignore_index=True)
    )
    activity["avg_transactions_per_active_trading_hour"] = ratio(
        activity["transactions"], activity["active_trading_hours"]
    )
    return activity


# -----------------------------------------------------------------------------
# C5 categories (mart_category_occurrence) and C6 products (mart_product_occurrence)
# -----------------------------------------------------------------------------
def category_occurrence(categories: pd.DataFrame, products: pd.DataFrame,
                        months=None, outlets=None) -> pd.DataFrame:
    """C5: occurrence share by category, with catalog size and occurrences per product.

    Occurrences are not units sold. Products recorded per category come from
    mart_product_occurrence; every recorded product appears in every month and
    outlet (checked in build_data.py), so the count holds for any month filter.
    """
    summary = (
        apply_filters(categories, months, outlets)
        .groupby("category", as_index=False)
        .agg(occurrences=("occurrences", "sum"), catalog_products=("category_catalog_products", "first"))
    )
    recorded = (
        apply_filters(products, outlets=outlets)
        .groupby("category", as_index=False)
        .agg(products_recorded=("product_id", "nunique"))
    )
    summary = summary.merge(recorded, on="category", how="left")
    summary["occurrence_share_pct"] = 100 * ratio(summary["occurrences"], summary["occurrences"].sum())
    summary["avg_occurrences_per_product_recorded"] = ratio(
        summary["occurrences"], summary["products_recorded"]
    )
    return summary.sort_values(["occurrences", "category"], ascending=[False, True], ignore_index=True)


def product_occurrence(products: pd.DataFrame, outlets=None) -> pd.DataFrame:
    """C6 and C6b: whole-period occurrences per product, with share and rank.

    Follows the outlet filter only: the mart has no month column (see Mart 05).
    Ties share a rank.
    """
    ranking = (
        apply_filters(products, outlets=outlets)
        .groupby(["product_id", "item_label", "category"], as_index=False)[["occurrences"]]
        .sum()
    )
    ranking["occurrence_share_pct"] = 100 * ratio(ranking["occurrences"], ranking["occurrences"].sum())
    ranking["rank"] = ranking["occurrences"].rank(method="min", ascending=False).astype(int)
    return ranking.sort_values(["rank", "item_label"], ignore_index=True)


# -----------------------------------------------------------------------------
# C10 category occurrence vs. sales value (mart_category_sales_value)
# -----------------------------------------------------------------------------
def category_sales_value(category_sales: pd.DataFrame) -> pd.DataFrame:
    """C10: occurrence share and reconstructed sales value share by category (Query 19).

    Follows no filter: the mart covers the whole period and all outlets (see Mart 08).
    Occurrences use all transactions; sales value uses paid transactions only. The
    value is reconstructed from catalog prices (incl. tax), not recorded per item.
    """
    summary = category_sales[["category", "occurrences", "sales_value_incl_tax"]].copy()
    summary["occurrence_share_pct"] = 100 * ratio(summary["occurrences"], summary["occurrences"].sum())
    summary["sales_value_share_pct"] = 100 * ratio(
        summary["sales_value_incl_tax"], summary["sales_value_incl_tax"].sum()
    )
    summary["share_difference_pp"] = summary["sales_value_share_pct"] - summary["occurrence_share_pct"]
    return summary.sort_values(["occurrences", "category"], ascending=[False, True], ignore_index=True)


# -----------------------------------------------------------------------------
# C9 payment labels (mart_payment_labels) and C8 category pairs (mart_category_pairs)
# -----------------------------------------------------------------------------
def payment_profile(payment: pd.DataFrame, outlets=None) -> pd.DataFrame:
    """C9: transactions and AOV (Paid) by payment label.

    Follows the outlet filter only: the mart has no month column. The two-item
    share by payment label is not published (see Mart 06).
    """
    profile = (
        apply_filters(payment, outlets=outlets)
        .groupby("payment_label", as_index=False)[
            ["transactions", "zero_value_transactions", "paid_transactions", "sales_incl_tax"]
        ]
        .sum()
    )
    profile["transaction_share_pct"] = 100 * ratio(profile["transactions"], profile["transactions"].sum())
    profile["aov_paid"] = ratio(profile["sales_incl_tax"], profile["paid_transactions"])
    return profile.sort_values(["transactions", "payment_label"], ascending=[False, True], ignore_index=True)


def category_pairs(pairs: pd.DataFrame, top_n=None) -> pd.DataFrame:
    """C8: category pairs on two-item receipts. Follows no filter (see Mart 07).

    The share denominator is the published receipts, which equal all two-item
    receipts (checked in build_data.py).
    """
    ranked = pairs[["category_pair", "receipts"]].copy()
    ranked["pair_share_pct"] = 100 * ratio(ranked["receipts"], ranked["receipts"].sum())
    ranked = ranked.sort_values(["receipts", "category_pair"], ascending=[False, True], ignore_index=True)
    return ranked if top_n is None else ranked.head(top_n)
