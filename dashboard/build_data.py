"""Build and validate the published dashboard marts (Stage 6, Phase 2).

Run from the project root, after Notebook 02 has written data/processed/*.csv:

    .venv/bin/python dashboard/build_data.py

Steps:
1. Open an in-memory DuckDB database with views over data/processed/*.csv
   (the same setup as Notebook 05). No database file is created.
2. Run the eight mart queries in dashboard/sql/.
3. Write the marts to a temporary folder and read them back, so every check
   below runs on the exact files that will be published.
4. Publication checks: schema, grain, duplicate keys, missing values, and no
   receipt-level information.
5. Disclosure checks (minimum cell threshold): every published count, and every
   count that can be derived by subtracting published counts in the same row, is
   0 or at least MIN_CELL_SIZE. Totals shared by two marts must match exactly, so
   that nothing hidden can be recovered by subtraction across marts.
   Small counts are avoided by the choice of grain and columns, never by deleting
   cells: a deleted cell could be recovered from a published total and would make
   filtered KPIs wrong. If a check fails, the build stops.
6. Reconciliation with the Stage 5 queries in sql/ (read, never changed).
7. Filter checks: dashboard metrics for several outlet and month filters are
   compared with direct queries on the full processed data. Full data is used
   only inside this script and is never written to a published file.
8. Only if every check passes are the files copied to dashboard/data/ (and any
   other mart_*.csv there is removed). Otherwise nothing is written and the script
   exits with status 1.
"""

from __future__ import annotations

import inspect
import shutil
import sys
import tempfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

DASHBOARD_DIR = Path(__file__).resolve().parent
ROOT = DASHBOARD_DIR.parent
PROCESSED_DIR = ROOT / "data" / "processed"
STAGE5_SQL_DIR = ROOT / "sql"
MART_SQL_DIR = DASHBOARD_DIR / "sql"
OUTPUT_DIR = DASHBOARD_DIR / "data"

sys.path.insert(0, str(DASHBOARD_DIR))
import metrics  # noqa: E402  (dashboard/metrics.py, imported after the path is set)

MIN_CELL_SIZE = 5  # every published count must be 0 or at least 5

VIEWS = {
    "transactions": "transactions_cleaned.csv",
    "transaction_items": "transaction_items.csv",
    "products": "products_cleaned.csv",
}

# Each mart: query file, grain (key columns), expected row count, the exact
# published schema, its count columns, and the counts that can be derived from
# them within a row (all must be 0 or >= MIN_CELL_SIZE).
MARTS = {
    "mart_daily_sales": {
        "sql": "01_mart_daily_sales.sql",
        "keys": ["transaction_date", "outlet"],
        "rows": 272 * 3,
        "columns": ["transaction_date", "month", "weekday_number", "weekday", "outlet",
                    "transactions", "sales_incl_tax"],
        "counts": ["transactions"],
        "derived": {},
    },
    "mart_monthly_kpis": {
        "sql": "02_mart_monthly_kpis.sql",
        "keys": ["month", "outlet"],
        "rows": 9 * 3,
        "columns": ["month", "outlet", "days", "transactions", "paid_transactions",
                    "zero_value_transactions", "two_item_transactions", "paid_two_item_transactions",
                    "sales_incl_tax", "net_sales_excl_tax"],
        "counts": ["days", "transactions", "paid_transactions", "zero_value_transactions",
                   "two_item_transactions", "paid_two_item_transactions"],
        "derived": {
            "one_item_transactions": lambda f: f["transactions"] - f["two_item_transactions"],
            "paid_one_item_transactions": lambda f: f["paid_transactions"] - f["paid_two_item_transactions"],
            "zero_value_two_item_transactions": lambda f: f["two_item_transactions"] - f["paid_two_item_transactions"],
            "zero_value_one_item_transactions": lambda f: (
                f["zero_value_transactions"] - (f["two_item_transactions"] - f["paid_two_item_transactions"])),
        },
    },
    "mart_hourly_activity": {
        "sql": "03_mart_hourly_activity.sql",
        "keys": ["month", "outlet", "hour_of_day"],
        "rows": 414,
        "columns": ["month", "outlet", "hour_of_day", "day_part", "transactions", "active_trading_hours"],
        "counts": ["transactions", "active_trading_hours"],
        "derived": {},
    },
    "mart_category_occurrence": {
        "sql": "04_mart_category_occurrence.sql",
        "keys": ["month", "outlet", "category"],
        "rows": 9 * 3 * 6,
        "columns": ["month", "outlet", "category", "category_catalog_products", "occurrences"],
        "counts": ["category_catalog_products", "occurrences"],
        "derived": {},
    },
    "mart_product_occurrence": {
        "sql": "05_mart_product_occurrence.sql",
        "keys": ["outlet", "product_id"],
        "rows": 3 * 94,
        "columns": ["outlet", "product_id", "item_label", "category", "occurrences"],
        "counts": ["occurrences"],
        "derived": {},
    },
    "mart_payment_labels": {
        "sql": "06_mart_payment_labels.sql",
        "keys": ["outlet", "payment_label"],
        "rows": 3 * 3,
        "columns": ["outlet", "payment_label", "transactions", "paid_transactions",
                    "zero_value_transactions", "sales_incl_tax", "net_sales_excl_tax"],
        "counts": ["transactions", "paid_transactions", "zero_value_transactions"],
        "derived": {},
    },
    "mart_category_pairs": {
        "sql": "07_mart_category_pairs.sql",
        "keys": ["category_a", "category_b"],
        "rows": 21,
        "columns": ["category_a", "category_b", "category_pair", "receipts"],
        "counts": ["receipts"],
        "derived": {},
    },
    "mart_category_sales_value": {
        "sql": "08_mart_category_sales_value.sql",
        "keys": ["category"],
        "rows": 6,
        "columns": ["category", "occurrences", "sales_value_incl_tax"],
        "counts": ["occurrences"],
        "derived": {},
    },
}

# Columns that would carry receipt-level information. None may be published.
FORBIDDEN_COLUMNS = {
    "receipt_number", "transaction_datetime", "items", "item_position",
    "total_amount", "net_sales", "tax", "total_items", "payment_method",
    "use_loyalty_card", "is_zero_value",
}
RECEIPT_NUMBER_PATTERN = r"SHOP\d{3}[A-Z]{3}\d{2}\d+"  # e.g. SHOP001JAN2500001

READ_DTYPES = {"transaction_date": "str", "month": "str"}

# Filter scenarios for the filter checks: (name, months, outlets). None = no filter.
SCENARIOS = [
    ("All outlets, all months", None, None),
    ("SHOP002, all months", None, ["SHOP002"]),
    ("SHOP001 + SHOP003, Feb-Apr 2025", ["2025-02", "2025-03", "2025-04"], ["SHOP001", "SHOP003"]),
    ("SHOP003, Apr 2025", ["2025-04"], ["SHOP003"]),
]

checks: list[dict] = []


def record(group: str, name: str, passed: bool, detail: str = "") -> None:
    checks.append({"group": group, "check": name, "passed": bool(passed), "detail": detail})


def tol(decimals: int) -> float:
    """Tolerance for comparing an unrounded value with a value rounded to `decimals`."""
    return 0.5 * 10 ** -decimals + 1e-9


def compare(group: str, name: str, expected: pd.DataFrame, actual: pd.DataFrame,
            keys: list[str], tolerances: dict[str, float]) -> None:
    """Compare two tables on their keys. Tolerance 0 means an exact match."""
    columns = keys + list(tolerances)
    exp = expected[columns].sort_values(keys, ignore_index=True)
    act = actual[columns].sort_values(keys, ignore_index=True)
    if len(exp) != len(act) or not exp[keys].astype(str).equals(act[keys].astype(str)):
        record(group, name, False, f"rows or keys differ: expected {len(exp)}, got {len(act)}")
        return
    worst, mismatches = 0.0, 0
    for column, tolerance in tolerances.items():
        e, a = exp[column], act[column]
        if tolerance == 0 and not pd.api.types.is_float_dtype(e):
            mismatches += int((e.astype(str) != a.astype(str)).sum())
            continue
        e, a = e.astype("float64").to_numpy(), a.astype("float64").to_numpy()
        both_missing = np.isnan(e) & np.isnan(a)
        diff = np.where(both_missing, 0.0, np.abs(e - a))
        diff = np.where(np.isnan(diff), np.inf, diff)  # one side missing = mismatch
        mismatches += int((diff > tolerance).sum())
        worst = max(worst, float(diff.max()) if len(diff) else 0.0)
    record(group, name, mismatches == 0, f"{len(exp)} rows, mismatches {mismatches}, max diff {worst:.4g}")


def small(values: pd.Series) -> int:
    """Number of values between 1 and MIN_CELL_SIZE - 1 (0 is allowed: it reveals no transaction)."""
    return int(((values > 0) & (values < MIN_CELL_SIZE)).sum())


# -----------------------------------------------------------------------------
# 1. In-memory database
# -----------------------------------------------------------------------------
def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()  # in-memory
    con.execute(f"SET temp_directory = '{Path(tempfile.gettempdir()).as_posix()}'")
    con.execute("SET threads = 1")
    for view, file_name in VIEWS.items():
        path = PROCESSED_DIR / file_name
        if not path.exists():
            sys.exit(f"Missing {path}. Run notebooks/02_data_cleaning.ipynb first.")
        con.execute(f"CREATE VIEW {view} AS SELECT * FROM read_csv('{path.as_posix()}')")
    rows = {view: con.execute(f"SELECT COUNT(*) FROM {view}").fetchall()[0][0] for view in VIEWS}
    assert rows == {"transactions": 53_820, "transaction_items": 61_973, "products": 96}, rows
    return con


def stage5(con: duckdb.DuckDBPyConnection, number: str) -> pd.DataFrame:
    """Run one Stage 5 query (sql/NN_*.sql) exactly as stored."""
    (path,) = STAGE5_SQL_DIR.glob(f"{number}_*.sql")
    return con.sql(path.read_text(encoding="utf-8")).df()


# -----------------------------------------------------------------------------
# 2-3. Build, write to a temporary folder, read back
# -----------------------------------------------------------------------------
def build_marts(con, staging_dir: Path) -> dict[str, pd.DataFrame]:
    published = {}
    for name, spec in MARTS.items():
        frame = con.sql((MART_SQL_DIR / spec["sql"]).read_text(encoding="utf-8")).df()
        frame.to_csv(staging_dir / f"{name}.csv", index=False, lineterminator="\n")
        published[name] = pd.read_csv(staging_dir / f"{name}.csv", dtype=READ_DTYPES)
    return published


# -----------------------------------------------------------------------------
# 4. Publication checks
# -----------------------------------------------------------------------------
def publication_checks(published) -> None:
    group = "Publication"
    for name, spec in MARTS.items():
        frame = published[name]
        record(group, f"{name}: schema is exactly the documented columns",
               list(frame.columns) == spec["columns"], ", ".join(frame.columns))
        record(group, f"{name}: no receipt-level columns", not (set(frame.columns) & FORBIDDEN_COLUMNS))
        text_columns = frame.select_dtypes(include=["str", "object"]).columns
        receipt_like = sum(int(frame[c].astype(str).str.contains(RECEIPT_NUMBER_PATTERN).sum())
                           for c in text_columns)
        record(group, f"{name}: no receipt numbers in any value", receipt_like == 0, f"{receipt_like} found")
        duplicates = int(frame.duplicated(subset=spec["keys"]).sum())
        record(group, f"{name}: grain {' x '.join(spec['keys'])} has no duplicate keys",
               duplicates == 0, f"{duplicates} duplicates")
        record(group, f"{name}: complete grain ({spec['rows']} rows)", len(frame) == spec["rows"],
               f"{len(frame)} rows")
        missing = int(frame.isna().sum().sum())
        record(group, f"{name}: no missing values", missing == 0, f"{missing} missing")


# -----------------------------------------------------------------------------
# 5. Disclosure checks (minimum cell threshold)
# -----------------------------------------------------------------------------
def disclosure_checks(con, published) -> None:
    group = "Disclosure"
    for name, spec in MARTS.items():
        frame = published[name]
        found = {column: small(frame[column]) for column in spec["counts"]}
        record(group, f"{name}: every count is 0 or >= {MIN_CELL_SIZE} ({', '.join(spec['counts'])})",
               sum(found.values()) == 0, f"values 1-{MIN_CELL_SIZE - 1}: {found}")
        if spec["derived"]:
            derived = {label: small(formula(frame)) for label, formula in spec["derived"].items()}
            record(group, f"{name}: every count derived within a row is 0 or >= {MIN_CELL_SIZE}",
                   sum(derived.values()) == 0, f"values 1-{MIN_CELL_SIZE - 1}: {derived}")

    # Totals shared by two marts must match exactly: a mismatch would be a hidden
    # remainder that subtraction could reveal (and would make dashboard totals disagree).
    daily, monthly = published["mart_daily_sales"], published["mart_monthly_kpis"]
    hourly, categories = published["mart_hourly_activity"], published["mart_category_occurrence"]
    products, payment = published["mart_product_occurrence"], published["mart_payment_labels"]
    pairs = published["mart_category_pairs"]
    monthly_items = monthly.assign(items=monthly["transactions"] + monthly["two_item_transactions"])

    def same(left: pd.DataFrame, right: pd.DataFrame, keys: list[str], columns: list[str]) -> bool:
        l = left.groupby(keys)[columns].sum().sort_index()
        r = right.groupby(keys)[columns].sum().sort_index()
        return l.index.equals(r.index) and bool((l.to_numpy() == r.to_numpy()).all())

    record(group, "Daily = monthly: transactions and sales per month x outlet",
           same(daily, monthly, ["month", "outlet"], ["transactions", "sales_incl_tax"]))
    record(group, "Daily = monthly: trading days per month x outlet",
           same(daily.assign(days=1), monthly, ["month", "outlet"], ["days"]))
    record(group, "Hourly = monthly: transactions per month x outlet",
           same(hourly, monthly, ["month", "outlet"], ["transactions"]))
    record(group, "Categories = monthly items (transactions + two-item) per month x outlet",
           same(categories.rename(columns={"occurrences": "items"}), monthly_items, ["month", "outlet"], ["items"]))
    record(group, "Products = categories per outlet x category",
           same(products, categories, ["outlet", "category"], ["occurrences"]))
    record(group, "Payment = monthly: transactions, paid, zero-value, sales per outlet",
           same(payment, monthly, ["outlet"],
                ["transactions", "paid_transactions", "zero_value_transactions", "sales_incl_tax"]))
    record(group, "Category pairs = all two-item transactions",
           pairs["receipts"].sum() == monthly["two_item_transactions"].sum(),
           f"{pairs['receipts'].sum()} vs {monthly['two_item_transactions'].sum()}")
    category_sales = published["mart_category_sales_value"]
    record(group, "Category sales value = categories: occurrences per category",
           same(category_sales, categories, ["category"], ["occurrences"]))
    record(group, "Category sales value = monthly: total sales (including tax)",
           category_sales["sales_value_incl_tax"].sum() == monthly["sales_incl_tax"].sum(),
           f"{category_sales['sales_value_incl_tax'].sum()} vs {monthly['sales_incl_tax'].sum()}")

    # Internal check on full data (never published): C5 divides by the products
    # recorded in mart_product_occurrence, which is valid for any month filter only
    # if every recorded product appears in every month x outlet.
    full_cells = con.execute("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT STRFTIME(t.transaction_date, '%Y-%m'), t.outlet, i.product_id
            FROM transaction_items AS i JOIN transactions AS t ON t.receipt_number = i.receipt_number)
    """).fetchall()[0][0]
    record("Internal (full data)", "Every recorded product appears in every month x outlet (94 x 27)",
           full_cells == 94 * 27, f"{full_cells} cells")

    # Internal check on full data (never published): with the public catalog prices, a
    # category's sales value could reveal how many of its items were zero-value.
    # Those counts must also be 0 or at least MIN_CELL_SIZE.
    zero_items = con.execute("""
        SELECT p.category, SUM(CASE WHEN t.is_zero_value THEN 1 ELSE 0 END) AS zero_value_items
        FROM transaction_items AS i
        JOIN transactions AS t ON t.receipt_number = i.receipt_number
        JOIN products AS p ON p.product_id = i.product_id
        GROUP BY p.category
    """).df()["zero_value_items"]
    record("Internal (full data)", f"Zero-value items per category are 0 or >= {MIN_CELL_SIZE} (whole period)",
           small(zero_items) == 0, f"smallest non-zero {int(zero_items[zero_items > 0].min())}")


# -----------------------------------------------------------------------------
# 6. Reconciliation with Stage 5 (unfiltered)
# -----------------------------------------------------------------------------
def reconcile_stage5(con, published) -> None:
    group = "Stage 5"
    daily, monthly = published["mart_daily_sales"], published["mart_monthly_kpis"]
    hourly, categories = published["mart_hourly_activity"], published["mart_category_occurrence"]
    products, payment = published["mart_product_occurrence"], published["mart_payment_labels"]
    pairs = published["mart_category_pairs"]

    q01 = stage5(con, "01").set_index("check_id")["value"]
    record(group, "Q01 transaction rows", monthly["transactions"].sum() == q01[1],
           f"{monthly['transactions'].sum()} vs {q01[1]}")
    record(group, "Q01 transaction_items rows", categories["occurrences"].sum() == q01[6],
           f"{categories['occurrences'].sum()} vs {q01[6]}")

    k = metrics.kpis(monthly)
    mine = pd.DataFrame([{**k, "two_item_receipts": k["two_item_transactions"],
                          "days_observed": daily["transaction_date"].nunique(), "row": 0}])
    compare(group, "Q04 headline KPIs", stage5(con, "04").assign(row=0), mine, ["row"], {
        "sales_incl_tax": 0, "net_sales_excl_tax": tol(2), "transactions": 0, "paid_transactions": 0,
        "zero_value_transactions": 0, "zero_value_share_pct": tol(2), "aov_all": tol(2), "aov_paid": tol(2),
        "two_item_receipts": 0, "paid_two_item_share_pct": tol(2), "days_observed": 0})

    trend = metrics.monthly_trend(monthly, daily)
    trend["sales_rank"] = trend["sales_incl_tax"].rank(method="min", ascending=False).astype(int)
    compare(group, "Q05 monthly trend (C1)", stage5(con, "05"), trend, ["month"], {
        "sales_incl_tax": 0, "transactions": 0, "days": 0, "daily_sales_incl_tax": tol(0),
        "aov_paid": tol(2), "sales_mom_pct": tol(1), "transactions_mom_pct": tol(1), "sales_rank": 0})

    compare(group, "Q06 monthly outlet share (C3)", stage5(con, "06"), metrics.monthly_outlet_share(monthly),
            ["month", "outlet"], {"sales_incl_tax": 0, "transactions": 0, "share_of_month_sales_pct": tol(2)})

    compare(group, "Q07 outlet summary (C2)", stage5(con, "07"), metrics.outlet_summary(monthly), ["outlet"], {
        "sales_incl_tax": 0, "net_sales_excl_tax": tol(2), "sales_share_pct": tol(2), "transactions": 0,
        "transaction_share_pct": tol(2), "aov_all": tol(2), "aov_paid": tol(2)})

    compare(group, "Q08 weekday activity (C4b)", stage5(con, "08"), metrics.weekday_profile(daily),
            ["weekday_number", "weekday"],
            {"dates": 0, "avg_transactions_per_day": tol(2), "avg_sales_incl_tax_per_day": tol(0)})

    parts = metrics.day_part_activity(hourly)
    hours = hourly.groupby(["outlet", "day_part"], as_index=False).agg(
        first_hour=("hour_of_day", "min"), last_hour=("hour_of_day", "max"))
    compare(group, "Q09 day part per active trading hour (C4)", stage5(con, "09"),
            parts.merge(hours, on=["outlet", "day_part"]), ["outlet", "day_part"], {
                "first_hour": 0, "last_hour": 0, "transactions": 0, "active_trading_hours": 0,
                "avg_transactions_per_active_trading_hour": tol(2)})

    q10 = stage5(con, "10")
    ranking = metrics.product_occurrence(products).rename(columns={"rank": "rank_most"})
    ranking["receipts_containing"] = ranking["occurrences"]
    compare(group, "Q10 product occurrence ranking (C6)", q10,
            ranking[ranking["item_label"].isin(q10["item_label"])], ["item_label"], {
                "rank_most": 0, "category": 0, "occurrences": 0, "receipts_containing": 0,
                "occurrence_share_pct": tol(3)})

    by_outlet = products[["outlet", "item_label", "occurrences"]].copy()
    by_outlet["outlet_rank"] = by_outlet.groupby("outlet")["occurrences"].rank(method="dense", ascending=False).astype(int)
    compare(group, "Q11 top occurrence levels per outlet (C6 with outlet filter)", stage5(con, "11"),
            by_outlet[by_outlet["outlet_rank"] <= 3], ["outlet", "item_label"], {"outlet_rank": 0, "occurrences": 0})

    compare(group, "Q12 category occurrence (C5)", stage5(con, "12"),
            metrics.category_occurrence(categories, products), ["category"], {
                "occurrences": 0, "occurrence_share_pct": tol(2), "catalog_products": 0,
                "products_recorded": 0, "avg_occurrences_per_product_recorded": tol(1)})

    compare(group, "Q13 category pairs (C8)", stage5(con, "13"), metrics.category_pairs(pairs),
            ["category_pair"], {"receipts": 0, "pair_share_pct": tol(2)})

    # paid_two_item_share_pct is in Q14 but deliberately not published (see Mart 06).
    compare(group, "Q14 payment labels (C9; two-item share not published)", stage5(con, "14"),
            metrics.payment_profile(payment), ["payment_label"], {
                "transactions": 0, "transaction_share_pct": tol(2), "zero_value_transactions": 0,
                "paid_transactions": 0, "aov_paid": tol(2)})

    zero = monthly[["month", "outlet", "transactions", "zero_value_transactions"]].copy()
    zero["zero_value_share_pct"] = 100 * zero["zero_value_transactions"] / zero["transactions"]
    compare(group, "Q15 zero-value profile (counts and share)", stage5(con, "15"), zero, ["month", "outlet"],
            {"transactions": 0, "zero_value_transactions": 0, "zero_value_share_pct": tol(2)})

    cumulative = monthly[["outlet", "month", "sales_incl_tax"]].sort_values(["outlet", "month"], ignore_index=True)
    cumulative["cumulative_sales_incl_tax"] = cumulative.groupby("outlet")["sales_incl_tax"].cumsum()
    cumulative["share_of_period_total_pct"] = (
        100 * cumulative["cumulative_sales_incl_tax"] / cumulative.groupby("outlet")["sales_incl_tax"].transform("sum"))
    compare(group, "Q16 cumulative outlet sales", stage5(con, "16"), cumulative, ["outlet", "month"], {
        "sales_incl_tax": 0, "cumulative_sales_incl_tax": 0, "share_of_period_total_pct": tol(2)})

    category_sales = published["mart_category_sales_value"]
    q18 = stage5(con, "18").set_index("transaction_group").loc["Paid"]
    record(group, "Q18 every paid receipt equals its catalog value; total = C10 sales value",
           q18["mismatches"] == 0 and q18["catalog_price_matches"] == k["paid_transactions"]
           and q18["catalog_value_incl_tax"] == category_sales["sales_value_incl_tax"].sum(),
           f"{q18['catalog_price_matches']} matches, {q18['mismatches']} mismatches")
    compare(group, "Q19 category sales value (C10)",
            stage5(con, "19").rename(columns={"reconstructed_sales_value_incl_tax": "sales_value_incl_tax"}),
            metrics.category_sales_value(category_sales), ["category"], {
                "occurrences": 0, "occurrence_share_pct": tol(2), "sales_value_incl_tax": 0,
                "sales_value_share_pct": tol(2), "share_difference_pp": tol(2)})


# -----------------------------------------------------------------------------
# 7. Filter checks: dashboard metrics vs direct queries on the full processed data
# -----------------------------------------------------------------------------
DIRECT_FILTER = """
    list_contains($outlets, outlet)
    AND list_contains($months, STRFTIME(transaction_date, '%Y-%m'))
"""

DIRECT_KPIS = f"""
SELECT
    SUM(total_amount)                                                        AS sales_incl_tax,
    SUM(net_sales)                                                           AS net_sales_excl_tax,
    COUNT(*)                                                                 AS transactions,
    SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END)                       AS paid_transactions,
    SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END)                           AS zero_value_transactions,
    100.0 * SUM(CASE WHEN is_zero_value THEN 1 ELSE 0 END) / COUNT(*)        AS zero_value_share_pct,
    1.0 * SUM(total_amount) / COUNT(*)                                       AS aov_all,
    1.0 * SUM(total_amount) / SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS aov_paid,
    SUM(CASE WHEN total_items = 2 THEN 1 ELSE 0 END)                         AS two_item_transactions,
    100.0 * SUM(CASE WHEN NOT is_zero_value AND total_items = 2 THEN 1 ELSE 0 END)
          / SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END)               AS paid_two_item_share_pct
FROM transactions
WHERE {DIRECT_FILTER}
"""

# Monthly trend: outlet filter first, month-over-month over all months, month filter last.
DIRECT_MONTHLY = """
WITH monthly AS (
    SELECT STRFTIME(transaction_date, '%Y-%m') AS month,
           SUM(total_amount) AS sales_incl_tax, COUNT(*) AS transactions,
           SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS paid_transactions,
           COUNT(DISTINCT transaction_date) AS days
    FROM transactions
    WHERE list_contains($outlets, outlet)
    GROUP BY 1
), with_change AS (
    SELECT *, 1.0 * sales_incl_tax / days AS daily_sales_incl_tax,
           1.0 * sales_incl_tax / paid_transactions AS aov_paid,
           100.0 * (sales_incl_tax / LAG(sales_incl_tax) OVER (ORDER BY month) - 1) AS sales_mom_pct
    FROM monthly
)
SELECT * FROM with_change WHERE list_contains($months, month) ORDER BY month
"""

# Outlet summary: shares over all outlets in the selected months, then the outlet filter.
DIRECT_OUTLETS = """
WITH o AS (
    SELECT outlet, SUM(total_amount) AS sales_incl_tax, COUNT(*) AS transactions,
           SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS paid_transactions
    FROM transactions
    WHERE list_contains($months, STRFTIME(transaction_date, '%Y-%m'))
    GROUP BY outlet
)
SELECT outlet, sales_incl_tax, transactions,
       100.0 * sales_incl_tax / SUM(sales_incl_tax) OVER () AS sales_share_pct,
       1.0 * sales_incl_tax / paid_transactions AS aov_paid
FROM o QUALIFY list_contains($outlets, outlet)
"""

DIRECT_DAY_PARTS = f"""
WITH hourly AS (
    SELECT outlet, transaction_date, HOUR(transaction_datetime) AS hour_of_day, COUNT(*) AS transactions
    FROM transactions WHERE {DIRECT_FILTER}
    GROUP BY ALL
)
SELECT outlet,
       CASE WHEN hour_of_day BETWEEN 7 AND 9 THEN '1. 07:00–09:59'
            WHEN hour_of_day BETWEEN 10 AND 16 THEN '2. 10:00–16:59'
            ELSE '3. 17:00–22:59' END AS day_part,
       SUM(transactions) AS transactions, COUNT(*) AS active_trading_hours,
       1.0 * SUM(transactions) / COUNT(*) AS avg_transactions_per_active_trading_hour
FROM hourly GROUP BY ALL
"""

DIRECT_WEEKDAYS = f"""
WITH daily AS (
    SELECT transaction_date, COUNT(*) AS transactions, SUM(total_amount) AS sales_incl_tax
    FROM transactions WHERE {DIRECT_FILTER}
    GROUP BY transaction_date
)
SELECT ISODOW(transaction_date) AS weekday_number, COUNT(*) AS dates,
       AVG(transactions) AS avg_transactions_per_day, AVG(sales_incl_tax) AS avg_sales_incl_tax_per_day
FROM daily GROUP BY 1
"""

DIRECT_TWO_ITEM = f"""
SELECT outlet,
       SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS paid_transactions,
       100.0 * SUM(CASE WHEN NOT is_zero_value AND total_items = 2 THEN 1 ELSE 0 END)
             / SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS paid_two_item_share_pct
FROM transactions WHERE {DIRECT_FILTER}
GROUP BY outlet
"""

DIRECT_CATEGORIES = """
SELECT p.category, COUNT(*) AS occurrences,
       100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS occurrence_share_pct,
       COUNT(DISTINCT p.product_id) AS products_recorded
FROM transaction_items AS i
JOIN transactions AS t ON t.receipt_number = i.receipt_number
JOIN products AS p ON p.product_id = i.product_id
WHERE list_contains($outlets, t.outlet)
  AND list_contains($months, STRFTIME(t.transaction_date, '%Y-%m'))
GROUP BY p.category
"""

DIRECT_PRODUCTS = """
SELECT i.product_id, COUNT(*) AS occurrences,
       100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS occurrence_share_pct,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS rank
FROM transaction_items AS i
JOIN transactions AS t ON t.receipt_number = i.receipt_number
WHERE list_contains($outlets, t.outlet)
GROUP BY i.product_id
"""

DIRECT_PAYMENT = """
SELECT payment_method AS payment_label, COUNT(*) AS transactions,
       100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS transaction_share_pct,
       1.0 * SUM(total_amount) / SUM(CASE WHEN NOT is_zero_value THEN 1 ELSE 0 END) AS aov_paid
FROM transactions WHERE list_contains($outlets, outlet)
GROUP BY payment_method
"""


def filter_checks(con, published) -> None:
    daily, monthly = published["mart_daily_sales"], published["mart_monthly_kpis"]
    hourly, categories = published["mart_hourly_activity"], published["mart_category_occurrence"]
    products, payment = published["mart_product_occurrence"], published["mart_payment_labels"]
    all_months = sorted(monthly["month"].unique())
    q06 = stage5(con, "06")

    for label, months, outlets in SCENARIOS:
        group = f"Filter: {label}"
        params = {"months": months or all_months, "outlets": outlets or list(metrics.OUTLETS)}
        outlet_only = {"outlets": params["outlets"]}

        direct = con.execute(DIRECT_KPIS, params).df().assign(row=0)
        mine = pd.DataFrame([{**metrics.kpis(monthly, months, outlets), "row": 0}])
        compare(group, "KPI cards (numerators and denominators after filter)", direct, mine, ["row"], {
            "sales_incl_tax": 0, "net_sales_excl_tax": 0.005, "transactions": 0, "paid_transactions": 0,
            "zero_value_transactions": 0, "zero_value_share_pct": 1e-9, "aov_all": 1e-6, "aov_paid": 1e-6,
            "two_item_transactions": 0, "paid_two_item_share_pct": 1e-9})

        compare(group, "C1 monthly trend", con.execute(DIRECT_MONTHLY, params).df(),
                metrics.monthly_trend(monthly, daily, months, outlets), ["month"], {
                    "sales_incl_tax": 0, "transactions": 0, "days": 0, "daily_sales_incl_tax": 1e-6,
                    "aov_paid": 1e-6, "sales_mom_pct": 1e-9})

        compare(group, "C2 outlet summary (share of all outlets)", con.execute(DIRECT_OUTLETS, params).df(),
                metrics.outlet_summary(monthly, months, outlets), ["outlet"], {
                    "sales_incl_tax": 0, "transactions": 0, "sales_share_pct": 1e-9, "aov_paid": 1e-6})

        compare(group, "C3 monthly outlet share uses all outlets (vs Q06)",
                q06[q06["month"].isin(params["months"])], metrics.monthly_outlet_share(monthly, months),
                ["month", "outlet"], {"sales_incl_tax": 0, "share_of_month_sales_pct": tol(2)})

        compare(group, "C4 day part per active trading hour", con.execute(DIRECT_DAY_PARTS, params).df(),
                metrics.day_part_activity(hourly, months, outlets), ["outlet", "day_part"], {
                    "transactions": 0, "active_trading_hours": 0,
                    "avg_transactions_per_active_trading_hour": 1e-9})

        compare(group, "C4b weekday averages", con.execute(DIRECT_WEEKDAYS, params).df(),
                metrics.weekday_profile(daily, months, outlets), ["weekday_number"], {
                    "dates": 0, "avg_transactions_per_day": 1e-9, "avg_sales_incl_tax_per_day": 1e-6})

        compare(group, "C5 category occurrence", con.execute(DIRECT_CATEGORIES, params).df(),
                metrics.category_occurrence(categories, products, months, outlets), ["category"], {
                    "occurrences": 0, "occurrence_share_pct": 1e-9, "products_recorded": 0})

        compare(group, "C6 product occurrence (outlet filter only)", con.execute(DIRECT_PRODUCTS, outlet_only).df(),
                metrics.product_occurrence(products, outlets), ["product_id"], {
                    "occurrences": 0, "occurrence_share_pct": 1e-9, "rank": 0})

        compare(group, "C7 two-item share by outlet", con.execute(DIRECT_TWO_ITEM, params).df(),
                metrics.two_item_share_by_outlet(monthly, months, outlets), ["outlet"], {
                    "paid_transactions": 0, "paid_two_item_share_pct": 1e-9})

        compare(group, "C9 payment labels (outlet filter only)", con.execute(DIRECT_PAYMENT, outlet_only).df(),
                metrics.payment_profile(payment, outlets), ["payment_label"], {
                    "transactions": 0, "transaction_share_pct": 1e-9, "aov_paid": 1e-6})

    def params_of(function) -> set[str]:
        return set(inspect.signature(function).parameters)

    record("Filter design", "C3 function has no outlet parameter", "outlets" not in params_of(metrics.monthly_outlet_share))
    record("Filter design", "C6 function has no month parameter", "months" not in params_of(metrics.product_occurrence))
    record("Filter design", "C9 function has no month parameter", "months" not in params_of(metrics.payment_profile))
    record("Filter design", "C8 function has no filter parameters",
           not {"months", "outlets"} & params_of(metrics.category_pairs))
    record("Filter design", "C10 function has no filter parameters",
           not {"months", "outlets"} & params_of(metrics.category_sales_value))


def main() -> int:
    con = connect()
    with tempfile.TemporaryDirectory() as staging:
        staging_dir = Path(staging)
        published = build_marts(con, staging_dir)
        publication_checks(published)
        disclosure_checks(con, published)
        reconcile_stage5(con, published)
        filter_checks(con, published)

        results = pd.DataFrame(checks)
        pd.set_option("display.width", 200)
        pd.set_option("display.max_colwidth", 120)
        summary = results.groupby("group", sort=False)["passed"].agg(passed="sum", total="count")
        print("Checks by group:\n" + summary.to_string())

        failed = results[~results["passed"]]
        if len(failed):
            print(f"\nFAILED {len(failed)} of {len(results)} checks; nothing was written:\n"
                  + failed[["group", "check", "detail"]].to_string(index=False))
            return 1

        OUTPUT_DIR.mkdir(exist_ok=True)
        for stale in OUTPUT_DIR.glob("mart_*.csv"):
            if stale.stem not in MARTS:
                stale.unlink()
                print(f"Removed stale {stale.relative_to(ROOT)}")
        print(f"\nAll {len(results)} checks passed. Published marts (minimum count {MIN_CELL_SIZE}, zeros allowed):")
        for name, spec in MARTS.items():
            target = OUTPUT_DIR / f"{name}.csv"
            shutil.copyfile(staging_dir / f"{name}.csv", target)
            frame = published[name]
            smallest = {c: int(frame.loc[frame[c] > 0, c].min()) for c in spec["counts"]}
            zeros = int(sum((frame[c] == 0).sum() for c in spec["counts"]))
            print(f"  {target.relative_to(ROOT)}: {len(frame)} rows, grain {' x '.join(spec['keys'])}, "
                  f"{target.stat().st_size:,} bytes, smallest non-zero {smallest}, zero counts {zeros}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
