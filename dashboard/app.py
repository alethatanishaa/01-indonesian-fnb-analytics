"""Indonesian F&B Sales & Basket Dashboard (Stage 6).

Run from the project root:

    .venv/bin/python dashboard/build_data.py   # once, to build dashboard/data/*.csv
    .venv/bin/streamlit run dashboard/app.py

This file only handles the UI: filters, layout, formatting, and charts. Every
number comes from a function in dashboard/metrics.py, which reads the published
marts in dashboard/data/. See docs/dashboard_spec.md for the design.
"""

from __future__ import annotations

import math
import sys
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parent
DATA_DIR = DASHBOARD_DIR / "data"
sys.path.insert(0, str(DASHBOARD_DIR))
import metrics  # noqa: E402  (dashboard/metrics.py, imported after the path is set)

# -----------------------------------------------------------------------------
# Design tokens (docs/dashboard_spec.md, Section 7)
# -----------------------------------------------------------------------------
TEXT = "#191919"
TEXT_SECONDARY = "#666666"
BORDER = "#E4E7EC"
CARD = "#F7F8FA"
GRID = "#EEF0F3"
SINGLE_SERIES = "#4A5A6A"
SECOND_SERIES = "#8593A3"  # lighter slate, only for the second measure in C10
OUTLET_COLORS = {"SHOP001": "#257de0", "SHOP002": "#f47230", "SHOP003": "#00b894"}
FONT = '"Source Sans Pro", "Source Sans 3", sans-serif'
CHART_CONFIG = {"displayModeBar": False}

REPO_URL = "https://github.com/alethatanishaa/01-indonesian-fnb-analytics"
DATASET_URL = "https://doi.org/10.17632/kcgf45y24m.2"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
NOTEBOOKS = {
    "01 Data understanding": "notebooks/01_data_understanding.ipynb",
    "02 Data cleaning": "notebooks/02_data_cleaning.ipynb",
    "03 Exploratory data analysis": "notebooks/03_exploratory_data_analysis.ipynb",
    "04 Segmented basket analysis": "notebooks/04_segmented_basket_analysis.ipynb",
    "05 SQL analysis": "notebooks/05_sql_analysis.ipynb",
}

MARTS = [
    "mart_daily_sales", "mart_monthly_kpis", "mart_hourly_activity", "mart_category_occurrence",
    "mart_product_occurrence", "mart_payment_labels", "mart_category_pairs", "mart_category_sales_value",
]

CSS = f"""
<style>
.block-container {{ padding-top: 3.5rem; max-width: 1400px; }}
.dash-title {{ font-size: 28px; font-weight: 700; color: {TEXT}; margin: 0; line-height: 1.2; }}
.dash-subtitle {{ font-size: 15px; color: {TEXT_SECONDARY}; margin: 4px 0 0 0; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; }}
.kpi {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 14px 18px; }}
.kpi-label {{ font-size: 13px; color: {TEXT_SECONDARY}; margin: 0; }}
.kpi-value {{ font-size: 28px; font-weight: 600; color: {TEXT}; margin: 2px 0; line-height: 1.2; }}
.kpi-sub {{ font-size: 13px; color: {TEXT_SECONDARY}; margin: 0; }}
.kpi-note {{ font-size: 12px; color: {TEXT_SECONDARY}; margin: 6px 0 0 0; line-height: 1.35; }}
.callout {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 16px 18px;
            color: {TEXT}; font-size: 15px; line-height: 1.5; }}
.callout p {{ margin: 0 0 8px 0; }}
.callout .muted {{ color: {TEXT_SECONDARY}; font-size: 13px; margin: 0; }}
.compact-table {{ width: 100%; border-collapse: collapse; font-size: 13px; color: {TEXT}; }}
.compact-table th {{ color: {TEXT_SECONDARY}; font-weight: 400; text-align: right; padding: 6px 6px;
                     border-bottom: 1px solid {BORDER}; vertical-align: bottom; }}
.compact-table td {{ text-align: right; padding: 6px 6px; border-bottom: 1px solid {BORDER}; white-space: nowrap; }}
.compact-table th:first-child, .compact-table td:first-child {{ text-align: left; }}
</style>
"""


# -----------------------------------------------------------------------------
# Data
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_marts() -> dict[str, pd.DataFrame]:
    """Read the eight published marts once per session (cached)."""
    return {
        name: pd.read_csv(DATA_DIR / f"{name}.csv", dtype={"month": "str", "transaction_date": "str"})
        for name in MARTS
    }


# -----------------------------------------------------------------------------
# Formatting (display only; no metric is computed here)
# -----------------------------------------------------------------------------
def is_missing(value) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def rupiah_compact(value) -> str:
    if is_missing(value):
        return "n/a"
    for size, suffix, decimals in ((1e9, "B", 2), (1e6, "M", 1), (1e3, "K", 1)):
        if abs(value) >= size:
            return f"Rp{value / size:,.{decimals}f}{suffix}"
    return f"Rp{value:,.0f}"


def rupiah(value) -> str:
    return "n/a" if is_missing(value) else f"Rp{value:,.0f}"


def percent(value, decimals: int = 2) -> str:
    return "n/a" if is_missing(value) else f"{value:.{decimals}f}%"


def signed_percent(value, decimals: int = 1) -> str:
    return "n/a (no earlier month)" if is_missing(value) else f"{value:+.{decimals}f}%"


def month_label(month: str) -> str:
    return pd.Timestamp(f"{month}-01").strftime("%b %Y")


def short_month_axis(fig: go.Figure, month_names: list[str]) -> None:
    """Show "Jan" ... "Sep" on the axis (the year is in the axis title); tooltips keep "Jan 2025"."""
    years = sorted({name.split()[-1] for name in month_names})
    fig.update_xaxes(tickmode="array", tickvals=month_names, ticktext=[name.split()[0] for name in month_names],
                     title_text=" / ".join(years))


def day_part_label(day_part: str) -> str:
    return day_part.split(". ", 1)[-1]  # "1. 07:00–09:59" -> "07:00–09:59"


# -----------------------------------------------------------------------------
# Chart helpers
# -----------------------------------------------------------------------------
def style(fig: go.Figure, height: int = 330, value_axis: str = "y") -> go.Figure:
    """Shared chart style: white surface, thin grid on the value axis only."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=8, r=24, t=12, b=8),
        font=dict(family=FONT, size=12, color=TEXT),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=BORDER, font=dict(family=FONT, size=12, color=TEXT)),
        showlegend=False,
        barcornerradius=4,
    )
    category_axis = "x" if value_axis == "y" else "y"
    fig.update_layout({
        f"{value_axis}axis": dict(showgrid=True, gridcolor=GRID, gridwidth=1, zeroline=True,
                                  zerolinecolor="#C9CED6", tickfont=dict(color=TEXT_SECONDARY),
                                  title_font=dict(color=TEXT_SECONDARY, size=12)),
        f"{category_axis}axis": dict(showgrid=False, showline=False, ticks="",
                                     tickfont=dict(color=TEXT), title_font=dict(color=TEXT_SECONDARY, size=12)),
    })
    return fig


def show(fig: go.Figure, key: str) -> None:
    st.plotly_chart(fig, width="stretch", theme=None, config=CHART_CONFIG, key=key)


def chart_title(text: str) -> None:
    st.markdown(f"##### {text}")


def spread_labels(positions: list[float], min_gap: float) -> list[float]:
    """Nudge end-of-line label positions apart so that labels do not overlap."""
    order = sorted(range(len(positions)), key=lambda i: positions[i])
    placed = list(positions)
    for previous, current in zip(order, order[1:]):
        placed[current] = max(placed[current], placed[previous] + min_gap)
    return placed


# -----------------------------------------------------------------------------
# Page
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Indonesian F&B Sales & Basket Dashboard", layout="wide")
st.html(CSS)
st.html(
    '<p class="dash-title">Indonesian F&amp;B Sales &amp; Basket Dashboard</p>'
    '<p class="dash-subtitle">Three outlets · 2 Jan – 30 Sep 2025 · Sales include 11% tax · '
    f'Source: <a href="{DATASET_URL}" target="_blank">Mendeley Anonymous Transactional Dataset</a> '
    f'(<a href="{LICENSE_URL}" target="_blank">CC BY 4.0</a>)</p>'
)

missing = [name for name in MARTS if not (DATA_DIR / f"{name}.csv").exists()]
if missing:
    st.error(f"Missing data marts: {', '.join(missing)}. Run `python dashboard/build_data.py` first.")
    st.stop()

marts = load_marts()
daily = marts["mart_daily_sales"]
monthly = marts["mart_monthly_kpis"]
hourly = marts["mart_hourly_activity"]
categories = marts["mart_category_occurrence"]
products = marts["mart_product_occurrence"]
payment = marts["mart_payment_labels"]
pairs = marts["mart_category_pairs"]
category_sales = marts["mart_category_sales_value"]

# -----------------------------------------------------------------------------
# Global filters
# -----------------------------------------------------------------------------
all_months = sorted(monthly["month"].unique())
filter_months, filter_outlets = st.columns([3, 2], gap="large")
with filter_months:
    start, end = st.select_slider(
        "Month range", options=all_months, value=(all_months[0], all_months[-1]), format_func=month_label,
    )
with filter_outlets:
    outlets = st.pills("Outlet", options=list(metrics.OUTLETS), selection_mode="multi",
                       default=list(metrics.OUTLETS))

months = all_months[all_months.index(start): all_months.index(end) + 1]
period = month_label(start) if start == end else f"{month_label(start)} – {month_label(end)}"
st.caption(
    "The KPI cards and most charts follow both filters. **Month range only:** outlet share of monthly sales, "
    "because shares need all three outlets. **Outlet only:** products and payment labels. **No filter:** category "
    "occurrence vs sales value, and category pairs. These last four views show the whole period so that very "
    "small counts are not published."
)

if not outlets:
    st.warning("Select at least one outlet.")
    st.stop()

# -----------------------------------------------------------------------------
# KPI cards
# -----------------------------------------------------------------------------
kpi = metrics.kpis(monthly, months, outlets)
cards = [
    ("Sales (Including Tax)", rupiah_compact(kpi["sales_incl_tax"]),
     f"Net Sales {rupiah_compact(kpi['net_sales_excl_tax'])}",
     "Total of all receipts. Net sales exclude tax."),
    ("Transactions", f"{kpi['transactions']:,}", f"Paid {kpi['paid_transactions']:,}",
     "All receipts, including those with a total of zero."),
    ("AOV (Paid)", rupiah(kpi["aov_paid"]), f"All Transactions {rupiah(kpi['aov_all'])}",
     "Average transaction value for paid receipts. Zero-value transactions are excluded."),
    ("Two-Item Share", percent(kpi["paid_two_item_share_pct"]), "Of paid transactions",
     "Paid receipts that list two items. No receipt lists more."),
    ("Zero-Value Share", percent(kpi["zero_value_share_pct"]), f"{kpi['zero_value_transactions']:,} transactions",
     "Share of all transactions with a total of zero. The cause is not confirmed."),
]
st.html('<div class="kpi-grid">' + "".join(
    f'<div class="kpi"><p class="kpi-label">{escape(label)}</p>'
    f'<p class="kpi-value">{escape(value)}</p><p class="kpi-sub">{escape(sub)}</p>'
    f'<p class="kpi-note">{escape(note)}</p></div>'
    for label, value, sub, note in cards
) + "</div>")
st.caption(f"{period} · {', '.join(outlets)}")

# -----------------------------------------------------------------------------
# C1 monthly sales trend | C2 sales by outlet
# -----------------------------------------------------------------------------
left, right = st.columns(2, gap="large")

with left:
    chart_title("Monthly sales (including tax)")
    trend = metrics.monthly_trend(monthly, daily, months, outlets)
    trend["month_name"] = trend["month"].map(month_label)
    trend["mom"] = trend["sales_mom_pct"].map(signed_percent)
    fig = go.Figure(go.Bar(
        x=trend["month_name"], y=trend["sales_incl_tax"], marker_color=SINGLE_SERIES,
        customdata=trend[["transactions", "days", "daily_sales_incl_tax", "mom", "month_name"]],
        hovertemplate=(
            "<b>%{customdata[4]}</b><br>Sales (incl. tax): Rp%{y:,.0f}<br>Transactions: %{customdata[0]:,}"
            "<br>Trading days: %{customdata[1]}<br>Daily sales: Rp%{customdata[2]:,.0f}"
            "<br>Month over month: %{customdata[3]}<extra></extra>"
        ),
    ))
    style(fig)
    fig.update_yaxes(tickprefix="Rp", exponentformat="B", rangemode="tozero")
    short_month_axis(fig, list(trend["month_name"]))
    fig.update_layout(bargap=0.35)
    show(fig, "c1")
    st.caption("Months differ in length, and January starts on 2 January. Hover over a bar to compare daily sales "
               "and see the change from the month before.")

with right:
    chart_title("Sales by outlet (including tax)")
    outlet_table = metrics.outlet_summary(monthly, months, outlets).sort_values("sales_incl_tax")
    fig = go.Figure(go.Bar(
        x=outlet_table["sales_incl_tax"], y=outlet_table["outlet"], orientation="h",
        marker_color=[OUTLET_COLORS[o] for o in outlet_table["outlet"]],
        text=[f"{rupiah_compact(s)} · {percent(p, 1)}"
              for s, p in zip(outlet_table["sales_incl_tax"], outlet_table["sales_share_pct"])],
        textposition="outside", cliponaxis=False, textfont=dict(color=TEXT),
        customdata=outlet_table[["sales_share_pct", "transactions", "aov_paid"]],
        hovertemplate=(
            "<b>%{y}</b><br>Sales (incl. tax): Rp%{x:,.0f}<br>Share of all outlets: %{customdata[0]:.2f}%"
            "<br>Transactions: %{customdata[1]:,}<br>AOV (Paid): Rp%{customdata[2]:,.0f}<extra></extra>"
        ),
    ))
    style(fig, value_axis="x")
    fig.update_xaxes(tickprefix="Rp", exponentformat="B", range=[0, outlet_table["sales_incl_tax"].max() * 1.6])
    fig.update_layout(bargap=0.45)
    show(fig, "c2")
    st.caption("Each percentage is the outlet's share of sales from all three outlets in the selected months, even when "
               "an outlet is deselected.")

# -----------------------------------------------------------------------------
# C3 monthly outlet share (always all three outlets)
# -----------------------------------------------------------------------------
chart_title("Outlet share of monthly sales (%)")
share = metrics.monthly_outlet_share(monthly, months)
share["month_name"] = share["month"].map(month_label)
fig = go.Figure()
last = share[share["month"] == months[-1]].set_index("outlet")
label_y = dict(zip(last.index, spread_labels(list(last["share_of_month_sales_pct"]), min_gap=3.5)))
for outlet, rows in share.groupby("outlet"):
    fig.add_trace(go.Scatter(
        x=rows["month_name"], y=rows["share_of_month_sales_pct"], mode="lines+markers", name=outlet,
        line=dict(color=OUTLET_COLORS[outlet], width=2),
        marker=dict(size=8, color=OUTLET_COLORS[outlet], line=dict(color="#FFFFFF", width=2)),
        customdata=rows[["month_name"]],
        hovertemplate=f"<b>{outlet}</b><br>%{{customdata[0]}}: %{{y:.2f}}% of the month's sales<extra></extra>",
    ))
    fig.add_annotation(x=month_label(months[-1]), y=label_y[outlet], text=outlet, showarrow=False,
                       xanchor="left", xshift=10, font=dict(color=TEXT, size=12))
if "2025-04" in months:
    april = share[(share["month"] == "2025-04") & (share["outlet"] == "SHOP003")].iloc[0]
    fig.add_annotation(x=month_label("2025-04"), y=april["share_of_month_sales_pct"],
                       text="SHOP003 April: cause unknown", showarrow=True, arrowhead=0, arrowcolor=TEXT_SECONDARY,
                       ax=0, ay=45, font=dict(color=TEXT_SECONDARY, size=12))
style(fig, height=320)
short_month_axis(fig, [month_label(m) for m in months])
fig.update_yaxes(ticksuffix="%", rangemode="tozero")
fig.update_layout(margin=dict(l=8, r=80, t=12, b=8))
show(fig, "c3")
st.caption("**SHOP003's share dropped in April 2025; the cause is unknown.** This chart always shows all three outlets "
           "and follows the month range only.")

# -----------------------------------------------------------------------------
# C4 day parts | C4b weekday callout
# -----------------------------------------------------------------------------
left, right = st.columns([3, 2], gap="large")

with left:
    chart_title("Transactions per active trading hour, by part of day")
    parts = metrics.day_part_activity(hourly, months, outlets)
    fig = go.Figure()
    for outlet, rows in parts.groupby("outlet"):
        fig.add_trace(go.Bar(
            x=rows["day_part"].map(day_part_label), y=rows["avg_transactions_per_active_trading_hour"],
            name=outlet, marker_color=OUTLET_COLORS[outlet],
            text=rows["avg_transactions_per_active_trading_hour"].map(lambda v: f"{v:.2f}"),
            textposition="outside", cliponaxis=False, textfont=dict(color=TEXT, size=11),
            customdata=rows[["transactions", "active_trading_hours"]],
            hovertemplate=(f"<b>{outlet}</b> · %{{x}}<br>Average per active trading hour: %{{y:.2f}}"
                           "<br>Transactions: %{customdata[0]:,}<br>Active trading hours: %{customdata[1]:,}"
                           "<extra></extra>"),
        ))
    style(fig)
    fig.update_yaxes(rangemode="tozero", title_text="Transactions per active hour",
                     range=[0, parts["avg_transactions_per_active_trading_hour"].max() * 1.2])
    fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.08, showlegend=True,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""))
    show(fig, "c4")
    # The percentages below are full-period results from sql/17_day_part_by_outlet_month.sql; they do not follow the filters.
    st.caption("**Evening activity is not consistently higher across all outlet-months; the full-period uplift is "
               "concentrated in three combinations:** SHOP001 in June, and SHOP002 and SHOP003 in March. Without "
               "them, evenings are only 0.3% (SHOP001), 3.3% (SHOP002), and 0.5% (SHOP003) above midday. The cause "
               "is unknown, so this should not be read as a stable pattern.")
    st.caption("An active trading hour is an hour in which an outlet recorded at least one transaction. SHOP003 records "
               "none before 09:00, so its first bar covers 09:00–09:59 only.")

with right:
    chart_title("Weekday pattern")
    weekdays = metrics.weekday_profile(daily, months, outlets)
    reference = metrics.weekday_profile(daily)  # full period, all outlets (Notebook 03's view)
    lowest = weekdays.loc[weekdays["avg_transactions_per_day"].idxmin()]
    highest = weekdays.loc[weekdays["avg_transactions_per_day"].idxmax()]
    ref_low, ref_high = reference["avg_transactions_per_day"].min(), reference["avg_transactions_per_day"].max()
    fewest, most = weekdays["dates"].min(), weekdays["dates"].max()
    dates_text = f"{fewest}" if fewest == most else f"{fewest}–{most}"
    st.html(
        '<div class="callout">'
        "<p>Over the full period, daily transaction volume is similar across weekdays and weekends, with only small "
        f"differences: about <b>{ref_low:.0f}–{ref_high:.0f}</b> transactions per day for all outlets combined.</p>"
        f"<p>In your selection, the average ranges from <b>{lowest['avg_transactions_per_day']:.2f}</b> "
        f"({lowest['weekday']}) to <b>{highest['avg_transactions_per_day']:.2f}</b> ({highest['weekday']}) "
        "transactions per day.</p>"
        f"<p class='muted'>Based on {dates_text} dates per weekday. With a short month range, larger gaps can appear "
        "by chance. Daily volume was compared descriptively, without a statistical test.</p>"
        "</div>"
    )

# -----------------------------------------------------------------------------
# C5 category occurrence | C6 product occurrence (whole period, outlet filter only)
# -----------------------------------------------------------------------------
left, right = st.columns(2, gap="large")

with left:
    chart_title("Category share of item occurrences")
    category_table = metrics.category_occurrence(categories, products, months, outlets).sort_values("occurrences")
    fig = go.Figure(go.Bar(
        x=category_table["occurrence_share_pct"], y=category_table["category"], orientation="h",
        marker_color=SINGLE_SERIES, text=category_table["occurrence_share_pct"].map(lambda v: percent(v, 1)),
        textposition="outside", cliponaxis=False, textfont=dict(color=TEXT),
        # Only published counts: "products recorded" and "occurrences per product recorded" are left out
        # because Add on has 4 recorded products, below the minimum count of 5.
        customdata=category_table[["occurrences", "catalog_products"]],
        hovertemplate=(
            "<b>%{y}</b><br>Share of occurrences: %{x:.2f}%<br>Occurrences: %{customdata[0]:,}"
            "<br>Catalog products: %{customdata[1]}<extra></extra>"
        ),
    ))
    style(fig, value_axis="x")
    fig.update_xaxes(ticksuffix="%", range=[0, category_table["occurrence_share_pct"].max() * 1.2])
    fig.update_layout(bargap=0.35)
    show(fig, "c5")
    st.caption("Shows how often each category appears on receipts, not units sold or sales value. Over the full period, "
               "categories with more products in the catalog appear more often.")

with right:
    chart_title("Occurrences per product, Jan – Sep 2025")
    ranking = metrics.product_occurrence(products, outlets)
    order = category_table.sort_values("occurrences", ascending=False)["category"].tolist()
    ranking["row"] = ranking["category"].map({c: i for i, c in enumerate(order)})
    # Spread the dots of one category vertically with a fixed offset per product
    # (deterministic, and unrelated to the occurrence value so it suggests no trend).
    ranking["y"] = ranking["row"] + ((ranking["product_id"] * 0.618034) % 1 - 0.5) * 0.6
    fig = go.Figure(go.Scatter(
        x=ranking["occurrences"], y=ranking["y"], mode="markers",
        marker=dict(size=8, color=SINGLE_SERIES, opacity=0.8, line=dict(color="#FFFFFF", width=1)),
        customdata=ranking[["item_label", "category"]],
        hovertemplate=("<b>%{customdata[0]}</b><br>Category: %{customdata[1]}<br>Occurrences: %{x:,}"
                       "<extra></extra>"),
    ))
    style(fig, value_axis="x")
    fig.update_xaxes(range=[0, ranking["occurrences"].max() * 1.05], title_text="Occurrences (axis starts at 0)")
    fig.update_yaxes(tickmode="array", tickvals=list(range(len(order))), ticktext=order,
                     autorange="reversed", showgrid=False, zeroline=False)
    show(fig, "c6")
    all_products = metrics.product_occurrence(products)["occurrences"]  # full period, all outlets
    st.caption("**No clear product favorites emerge from transaction frequency.** Across all outlets, each recorded product "
               f"appears on {all_products.min():,}–{all_products.max():,} receipts, so a small difference in rank does "
               "not show a meaningful difference in popularity. Occurrences are not units sold, sales value, or "
               "profit. Whole period; follows the outlet filter only.")
    with st.expander("Product table"):
        st.dataframe(
            ranking[["rank", "item_label", "category", "occurrences", "occurrence_share_pct"]],
            hide_index=True, height=320,
            column_config={
                "rank": st.column_config.NumberColumn("Rank", format="%d"),
                "item_label": st.column_config.TextColumn("Product"),
                "category": st.column_config.TextColumn("Category"),
                "occurrences": st.column_config.NumberColumn("Occurrences", format="%d"),
                "occurrence_share_pct": st.column_config.NumberColumn("Share", format="%.2f%%"),
            },
        )

# -----------------------------------------------------------------------------
# C10 category occurrence vs. sales value share (whole period, no filter)
# -----------------------------------------------------------------------------
chart_title("Category Occurrence vs Sales Value Share")
value_table = metrics.category_sales_value(category_sales)
fig = go.Figure()
fig.add_trace(go.Bar(
    x=value_table["occurrence_share_pct"], y=value_table["category"], orientation="h",
    name="Occurrence share (all items)", marker_color=SINGLE_SERIES,
    text=value_table["occurrence_share_pct"].map(lambda v: percent(v, 1)),
    textposition="outside", cliponaxis=False, textfont=dict(color=TEXT),
    customdata=value_table[["occurrences"]],
    hovertemplate=("<b>%{y}</b><br>Occurrence share: %{x:.2f}%<br>Occurrences: %{customdata[0]:,}"
                   "<br>Basis: all recorded product occurrences<extra></extra>"),
))
fig.add_trace(go.Bar(
    x=value_table["sales_value_share_pct"], y=value_table["category"], orientation="h",
    name="Sales value share (paid items)", marker_color=SECOND_SERIES,
    text=value_table["sales_value_share_pct"].map(lambda v: percent(v, 1)),
    textposition="outside", cliponaxis=False, textfont=dict(color=TEXT),
    customdata=value_table[["sales_value_incl_tax", "share_difference_pp"]],
    hovertemplate=("<b>%{y}</b><br>Sales value share: %{x:.2f}%<br>Reconstructed value: Rp%{customdata[0]:,.0f}"
                   "<br>vs. occurrence share: %{customdata[1]:+.2f} pp"
                   "<br>Basis: paid transactions,<br>catalog prices incl. tax<extra></extra>"),
))
style(fig, height=420, value_axis="x")
fig.update_xaxes(ticksuffix="%", range=[
    0, value_table[["occurrence_share_pct", "sales_value_share_pct"]].max().max() * 1.2])
fig.update_yaxes(autorange="reversed")  # largest category first, occurrence share above sales value share
fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.08, showlegend=True,
                  legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""))
show(fig, "c10")
st.caption("**Menu Gedhe contributes more to sales value than its frequency suggests; Snacks and Add on contribute less.** "
           "Occurrence share shows how often a category appears, counting all items. Sales value share shows its "
           "contribution to sales value, counting paid items only, so the two shares have different denominators.")
st.caption("Sales value is reconstructed from catalog prices, including tax. It is not directly recorded item-level "
           "revenue, and it is not profit. Whole period, all outlets; no filter applies.")

# -----------------------------------------------------------------------------
# C7 two-item share by outlet | C8 category pairs (no filter)
# -----------------------------------------------------------------------------
left, right = st.columns(2, gap="large")

with left:
    chart_title("Two-item share of paid transactions, by outlet")
    basket = metrics.two_item_share_by_outlet(monthly, months, outlets)
    fig = go.Figure(go.Bar(
        x=basket["outlet"], y=basket["paid_two_item_share_pct"], marker_color=SINGLE_SERIES,
        text=basket["paid_two_item_share_pct"].map(lambda v: percent(v, 1)), textposition="outside",
        cliponaxis=False, textfont=dict(color=TEXT),
        customdata=basket[["paid_two_item_transactions", "paid_transactions"]],
        hovertemplate=("<b>%{x}</b><br>Two-item share: %{y:.2f}%<br>Paid two-item transactions: "
                       "%{customdata[0]:,}<br>Paid transactions: %{customdata[1]:,}<extra></extra>"),
    ))
    style(fig)
    fig.update_yaxes(ticksuffix="%", range=[0, basket["paid_two_item_share_pct"].max() * 1.25])
    fig.update_layout(bargap=0.55)
    show(fig, "c7")
    st.caption("**Over the full period, no significant difference in basket size was detected between outlets.** The same "
               "holds for parts of the day and for weekdays and weekends. This does not prove that they are "
               "identical, and no test was run for other selections.")

with right:
    chart_title("Top 10 category pairs on two-item receipts")
    top_pairs = metrics.category_pairs(pairs, top_n=10).sort_values("receipts")
    fig = go.Figure(go.Bar(
        x=top_pairs["pair_share_pct"], y=top_pairs["category_pair"], orientation="h", marker_color=SINGLE_SERIES,
        text=top_pairs["pair_share_pct"].map(lambda v: percent(v, 1)), textposition="outside",
        cliponaxis=False, textfont=dict(color=TEXT), customdata=top_pairs[["receipts"]],
        hovertemplate=("<b>%{y}</b><br>Share of two-item receipts: %{x:.2f}%<br>Receipts: %{customdata[0]:,}"
                       "<extra></extra>"),
    ))
    style(fig, value_axis="x")
    fig.update_xaxes(ticksuffix="%", range=[0, top_pairs["pair_share_pct"].max() * 1.2])
    fig.update_layout(bargap=0.3)
    show(fig, "c8")
    st.caption("**The most frequent pair reflects category activity and does not by itself establish a meaningful "
               "association or profitable bundle opportunity.** Large categories have more chances to appear together, "
               "and the analysis found no strong association. Cost and margin data are unavailable. Whole period, all "
               "outlets; no filter applies.")

# -----------------------------------------------------------------------------
# C9 payment profile (whole period, outlet filter only)
# -----------------------------------------------------------------------------
chart_title("Payment labels, Jan – Sep 2025")
profile = metrics.payment_profile(payment, outlets)
gofood_all = metrics.payment_profile(payment).set_index("payment_label").loc["GoFood", "transactions"]
gofood_selected = profile.set_index("payment_label").loc["GoFood", "transactions"]
left, right = st.columns(2, gap="large")
with left:
    bars = profile.sort_values("transactions")
    fig = go.Figure(go.Bar(
        x=bars["transaction_share_pct"], y=bars["payment_label"], orientation="h", marker_color=SINGLE_SERIES,
        text=bars["transaction_share_pct"].map(lambda v: percent(v, 1)), textposition="outside",
        cliponaxis=False, textfont=dict(color=TEXT), customdata=bars[["transactions"]],
        hovertemplate=("<b>%{y}</b><br>Share of transactions: %{x:.2f}%<br>Transactions: %{customdata[0]:,}"
                       "<extra></extra>"),
    ))
    style(fig, height=220, value_axis="x")
    fig.update_xaxes(ticksuffix="%", range=[0, 100])
    fig.update_layout(bargap=0.4)
    show(fig, "c9")
with right:
    rows_html = "".join(
        f"<tr><td>{escape(r.payment_label)}</td><td>{r.transactions:,}</td><td>{r.zero_value_transactions:,}</td>"
        f"<td>{r.paid_transactions:,}</td><td>{rupiah(r.aov_paid)}</td></tr>"
        for r in profile.itertuples()
    )
    st.html('<table class="compact-table"><thead><tr><th>Payment label</th><th>Transactions</th>'
            f'<th>Zero-value</th><th>Paid</th><th>AOV (Paid)</th></tr></thead><tbody>{rows_html}</tbody></table>')
st.caption(f"The source does not document what these labels mean, and GoFood is not a confirmed delivery channel. GoFood "
           f"has only {gofood_selected:,} transactions in this selection ({gofood_all:,} across all outlets), so its "
           "AOV is imprecise. Whole period; follows the outlet filter only.")

# -----------------------------------------------------------------------------
# About the data
# -----------------------------------------------------------------------------
notebook_links = " · ".join(f"[{name}]({REPO_URL}/blob/main/{path})" for name, path in NOTEBOOKS.items())
with st.expander("About the data"):
    st.markdown(f"""
- **Source:** Engel, M. M., Gaol, F. L., Kurniawan, A., & Budiharto, W. (2026). *Anonymous Transactional Dataset*
  (Version 2) [Data set]. Mendeley Data. [{DATASET_URL}]({DATASET_URL}). License: [CC BY 4.0]({LICENSE_URL}).
  This project is independent and is not endorsed by the dataset authors.
- **Scope:** three outlets (SHOP001, SHOP002, SHOP003), 2 January – 30 September 2025.
- **Anonymization and preparation:** the source describes the data as real, anonymized transactions, but does not fully
  document how it was anonymized or prepared.
- **Sales include tax.** Sales (Including Tax) is the receipt total; Net Sales (Excluding Tax) removes the 11% tax
  observed in the data (the rate is not documented by the source).
- **Occurrences are not units sold.** The data has no quantity column and no recorded amount per item.
- **Reconstructed product sales value (catalog-price-based, incl. tax)** is the catalog price times the occurrences
  on paid transactions. Catalog prices add up to the recorded total on every paid receipt, but the amount per item
  is not recorded directly. Zero-value transactions are excluded. There is no cost data, so profit is unknown.
- **Category pairs** count co-occurrence on two-item receipts; they do not establish affinity or preference.
- **Payment labels** (BCA, Cash, GoFood) are not documented by the source. GoFood is not a confirmed delivery channel.
- **Statistical tests (full period):** Notebook 04 tested basket size between outlets, between parts of the day within
  each outlet, and between weekdays and weekends, plus the category-pair mix between outlets. None of the six tests was
  significant after Holm correction. Daily transaction volume was not tested.
- **Zero-value transactions** (total 0, all labeled Cash, all with the loyalty flag) are not confirmed redemptions.
- **SHOP003's lower April sales:** the cause is unknown.
- **Changes around the start of a month:** daily transaction volume shifts at the start of several months at more than
  one outlet. The cause is unknown, so these shifts should not be read as changes in business activity or customer
  behavior without further evidence.
- **Active trading hour:** an outlet-date-hour with at least one recorded transaction (Query 09; Query 17 breaks it down
  by month). This denominator differs from
  Notebook 03's, so the values are not directly comparable.
- **Minimum cell threshold 5:** the dashboard reads aggregated data marts only. Every published count is 0 or at
  least 5; counts of 1–4 are not published, directly or by subtraction. Zeros are allowed because they reveal no
  transaction. This is why product detail and the payment profile cover the whole period, and category pairs and
  the category sales value comparison follow no filter.

**More:** [README]({REPO_URL}#readme) · {notebook_links} · [Dataset source]({DATASET_URL})
""")

st.caption(f"Data: Mendeley Anonymous Transactional Dataset, CC BY 4.0 ({DATASET_URL}). "
           "Dashboard data: aggregated marts built and validated by dashboard/build_data.py.")
