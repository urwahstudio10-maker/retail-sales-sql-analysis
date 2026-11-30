"""Load CSVs into SQLite, run every query in sql/02_analysis_queries.sql,
save the results to results/ and draw the charts used in the README.

Run:  python src/generate_data.py && python src/run_analysis.py
"""
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "retail.db"
RESULTS = ROOT / "results"
IMG = ROOT / "images"
RESULTS.mkdir(exist_ok=True)
IMG.mkdir(exist_ok=True)
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
BLUE = "#2563eb"


def load(conn: sqlite3.Connection) -> None:
    conn.executescript((ROOT / "sql" / "01_schema.sql").read_text())
    for table in ["stores", "products", "customers", "orders", "order_items"]:
        pd.read_csv(ROOT / "data" / f"{table}.csv").to_sql(table, conn, if_exists="append", index=False)


def queries() -> dict[str, str]:
    text = (ROOT / "sql" / "02_analysis_queries.sql").read_text()
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main() -> None:
    DB.unlink(missing_ok=True)
    conn = sqlite3.connect(DB)
    load(conn)

    res = {}
    for name, sql in queries().items():
        df = pd.read_sql_query(sql, conn)
        df.to_csv(RESULTS / f"{name}.csv", index=False)
        res[name] = df
        print(f"\n=== {name} ===\n{df.to_string(index=False)}")

    # Chart 1: monthly revenue + moving average
    m = res["monthly_trend"]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(m["year_month"], m["revenue"] / 1e6, color="#bfdbfe", label="Monthly revenue")
    ax.plot(m["year_month"], m["moving_avg_3m"] / 1e6, color=BLUE, lw=2.5, label="3-month moving avg")
    ax.set_ylabel("Revenue (PKR millions)")
    ax.set_title("Monthly revenue, 2024–2025: Eid and 11.11 spikes, steady growth", loc="left", fontweight="bold")
    ax.tick_params(axis="x", rotation=90)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(IMG / "monthly_revenue.png")
    plt.close(fig)

    # Chart 2: store ranking
    s = res["store_ranking"].sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(s["store_name"], s["revenue"] / 1e6, color=BLUE)
    ax.bar_label(bars, labels=[f"{v}%" for v in s["share_pct"]], padding=3)
    ax.set_xlabel("Revenue (PKR millions)")
    ax.set_title("Revenue by store (label = share of total)", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(IMG / "store_ranking.png")
    plt.close(fig)

    # Chart 3: Pareto
    p = res["pareto_customers"]
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(p["customer_quintile"], p["revenue_share_pct"], color=BLUE)
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_ylabel("Share of revenue (%)")
    ax.set_xlabel("Customer quintile (Q1 = top 20%)")
    ax.set_title("Revenue share by customer quintile", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(IMG / "pareto_customers.png")
    plt.close(fig)

    conn.close()
    DB.unlink(missing_ok=True)  # keep the repo light; the DB is rebuilt on every run


if __name__ == "__main__":
    main()
