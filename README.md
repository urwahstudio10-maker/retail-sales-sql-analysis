# 🛒 Retail Sales Analysis with SQL

**A multi-store retail chain in Pakistan wants to know: where does the revenue come from, what's growing, and which customers matter most?**

I modelled 2 years of sales (18,000 orders, 36,000+ order lines, 8 stores) as a **star schema in SQLite**. I then answered 8 business questions with SQL using **CTEs, window functions (`LAG`, `RANK`, `ROW_NUMBER`, `NTILE`, moving averages) and RFM segmentation**.

> The data is **synthetic** and includes realistic seasonality (Ramadan/Eid, 11.11 and year-end sales). See `src/generate_data.py`.

## Headline KPIs (Jan 2024 – Dec 2025)

| Revenue | Profit | Margin | Orders | Avg order value |
|---|---|---|---|---|
| PKR 365.9M | PKR 129.2M | 35.3% | 18,000 | PKR 20,328 |

## 📊 Power BI dashboard

![Power BI dashboard](powerbi/retail_dashboard.png)

A self-serve Power BI report built on the SQL `v_sales` fact view. It has KPI cards, a 24-month revenue trend, revenue by store and by category, and a city slicer. The `.pbix` file, DAX measures and notes are in [`powerbi/`](powerbi/).

## Business questions and findings

| # | Question | SQL techniques | Finding |
|---|---|---|---|
| 1 | Headline KPIs | Aggregates | 35.3% margin, AOV about PKR 20k |
| 2 | Monthly trend | CTE, `LAG`, 3-month moving average | Eid month (Mar 2025) was the peak at **PKR 25.1M, +84.6% MoM**. The 11.11 and December sales are the next-biggest spikes. |
| 3 | YoY growth by category | Conditional aggregation | Every category grew. **Home +22.9%** grew fastest and Electronics +16.6% slowest. |
| 4 | Store league table | `RANK()`, `SUM() OVER ()` share | **Online Store is #1 at 17.8%** of revenue, ahead of every mall. |
| 5 | Top products per category | `ROW_NUMBER() OVER (PARTITION BY …)` | Smart Watch (PKR 39.9M) and Ceramic Dinner Set (PKR 36.5M) lead. |
| 6 | Pareto check | `NTILE(5)` | The top 20% of customers drive **34.8%** of revenue. |
| 7 | RFM segmentation | `NTILE(4)` × 3 + `CASE` | 816 Champions. **749 "At risk" customers** averaged PKR 96k each and haven't bought in about 258 days. |
| 8 | Payment mix by city | Conditional `SUM` | Card leads everywhere (about 45%). Wallet adoption is highest in Karachi (20.5%). |

![Monthly revenue](images/monthly_revenue.png)
![Store ranking](images/store_ranking.png)
![Pareto](images/pareto_customers.png)

## Recommendations

1. **Win back the 749 at-risk customers.** They were high-value (about PKR 96k each), so a targeted win-back campaign is worth about **PKR 72M** in historical spend.
2. **Plan inventory and staffing around Eid and 11.11.** Eid alone can almost double monthly revenue.
3. **Invest in the online channel.** It already outsells every physical store.
4. **Rawalpindi (Safa Gold Mall) is the smallest store.** Review its footfall and local marketing.

## Sample query: month-over-month growth with a moving average

```sql
WITH monthly AS (
    SELECT year_month, SUM(revenue) AS revenue
    FROM v_sales
    GROUP BY year_month
)
SELECT year_month,
       ROUND(revenue) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
             / LAG(revenue) OVER (ORDER BY year_month), 1) AS mom_growth_pct,
       ROUND(AVG(revenue) OVER (ORDER BY year_month
                                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS moving_avg_3m
FROM monthly;
```

## Project structure

```
├── data/          # stores, products, customers, orders, order_items (CSV)
├── sql/
│   ├── 01_schema.sql            # tables, indexes, v_sales fact view
│   └── 02_analysis_queries.sql  # 8 business questions
├── results/       # query outputs (CSV)
├── images/        # charts
├── powerbi/       # Power BI dashboard (.pbix), dataset, DAX, screenshot
└── src/
    ├── generate_data.py   # builds the dataset
    └── run_analysis.py    # loads SQLite, runs queries, draws charts
```

## How to run

```bash
pip install pandas numpy matplotlib
python src/generate_data.py
python src/run_analysis.py
```

The queries are standard SQL, so they port to PostgreSQL or SQL Server with only minor date-function changes.

## Tools

SQL (SQLite) · Python · pandas · Matplotlib · Power BI (DAX)

---
👤 **Urwah Altaf**, Data Analyst · [LinkedIn](https://www.linkedin.com/in/urwah-altaf)
