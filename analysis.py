from io import BytesIO
from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from typing import Optional, Dict, Any

DB_DEFAULT = Path("retail.db")


def get_conn(db_path: Path = DB_DEFAULT) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path), detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------------- Data queries ---------------------- #
def summary_stats(db_path: Path = DB_DEFAULT, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
    where = "WHERE status='completed'"
    params = {}
    if start_date:
        where += " AND order_date >= :start_date"
        params["start_date"] = start_date
    if end_date:
        where += " AND order_date <= :end_date"
        params["end_date"] = end_date

    sql = f"""
    SELECT
      COUNT(*) AS orders_count,
      COALESCE(SUM(total_amount), 0) AS total_revenue,
      COALESCE(AVG(total_amount), 0) AS avg_order_value
    FROM orders
    {where};
    """
    with get_conn(db_path) as conn:
        cur = conn.execute(sql, params)
        row = cur.fetchone()
    return {
        "orders_count": int(row["orders_count"]),
        "total_revenue": float(row["total_revenue"]),
        "avg_order_value": float(row["avg_order_value"]),
    }


def monthly_sales_df(db_path: Path = DB_DEFAULT, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
    where = "WHERE status='completed'"
    params = {}
    if start_date:
        where += " AND order_date >= :start_date"
        params["start_date"] = start_date
    if end_date:
        where += " AND order_date <= :end_date"
        params["end_date"] = end_date

    sql = f"""
    SELECT order_date, total_amount
    FROM orders
    {where}
    ORDER BY order_date;
    """
    with get_conn(db_path) as conn:
        df = pd.read_sql(sql, conn, params=params, parse_dates=["order_date"])
    if df.empty:
        return pd.DataFrame(columns=["month", "revenue", "orders"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby("month").agg(revenue=("total_amount", "sum"), orders=("total_amount", "count")).reset_index()
    return monthly


def top_products_df(db_path: Path = DB_DEFAULT, n: int = 10, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
    where = "WHERE o.status='completed'"
    params = {}
    if start_date:
        where += " AND o.order_date >= :start_date"
        params["start_date"] = start_date
    if end_date:
        where += " AND o.order_date <= :end_date"
        params["end_date"] = end_date

    sql = f"""
    SELECT
      p.id AS product_id,
      p.name AS name,
      COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS revenue,
      COALESCE(SUM(oi.quantity), 0) AS quantity_sold
    FROM order_items oi
    JOIN products p ON p.id = oi.product_id
    JOIN orders o ON o.id = oi.order_id
    {where}
    GROUP BY p.id, p.name
    ORDER BY revenue DESC
    LIMIT :n;
    """
    params["n"] = n
    with get_conn(db_path) as conn:
        df = pd.read_sql(sql, conn, params=params)
    return df


def sales_by_region_df(db_path: Path = DB_DEFAULT, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
    where = "WHERE o.status='completed'"
    params = {}
    if start_date:
        where += " AND o.order_date >= :start_date"
        params["start_date"] = start_date
    if end_date:
        where += " AND o.order_date <= :end_date"
        params["end_date"] = end_date

    sql = f"""
    SELECT s.region AS region, COALESCE(SUM(o.total_amount), 0) AS revenue
    FROM orders o
    JOIN stores s ON s.id = o.store_id
    {where}
    GROUP BY s.region
    ORDER BY revenue DESC;
    """
    with get_conn(db_path) as conn:
        df = pd.read_sql(sql, conn, params=params)
    return df


# ---------------------- Plot helpers ---------------------- #
def _bytes_from_fig(fig: plt.Figure) -> BytesIO:
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return buf


def plot_monthly_sales(db_path: Path = DB_DEFAULT, start_date: Optional[str] = None, end_date: Optional[str] = None) -> BytesIO:
    df = monthly_sales_df(db_path, start_date, end_date)
    fig, ax = plt.subplots(figsize=(10, 4))
    if df.empty:
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.set_axis_off()
        return _bytes_from_fig(fig)
    ax.plot(df["month"], df["revenue"], marker="o")
    ax.set_title("Monthly Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    fig.autofmt_xdate()
    return _bytes_from_fig(fig)


def plot_top_products(db_path: Path = DB_DEFAULT, n: int = 10, start_date: Optional[str] = None, end_date: Optional[str] = None) -> BytesIO:
    df = top_products_df(db_path, n, start_date, end_date)
    fig, ax = plt.subplots(figsize=(8, max(4, 0.5 * len(df))))
    if df.empty:
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.set_axis_off()
        return _bytes_from_fig(fig)
    ax.barh(df["name"][::-1], df["revenue"][::-1])
    ax.set_title(f"Top {n} Products by Revenue")
    ax.set_xlabel("Revenue")
    return _bytes_from_fig(fig)


def plot_sales_by_region(db_path: Path = DB_DEFAULT, start_date: Optional[str] = None, end_date: Optional[str] = None) -> BytesIO:
    df = sales_by_region_df(db_path, start_date, end_date)
    fig, ax = plt.subplots(figsize=(6, 6))
    if df.empty:
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.set_axis_off()
        return _bytes_from_fig(fig)
    ax.pie(df["revenue"], labels=df["region"], autopct="%1.1f%%", startangle=90)
    ax.set_title("Sales by Region")
    return _bytes_from_fig(fig)
