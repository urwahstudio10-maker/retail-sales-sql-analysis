# Power BI Dashboard: Retail Sales Performance

![Retail sales dashboard](retail_dashboard.png)

**File:** `retail_sales_dashboard.pbix` (open in Power BI Desktop)
**Data source:** `retail_sales_pbi.csv`, loaded straight from this repo's raw GitHub URL. It's the output of the `v_sales` SQL view: one row per order line, 36,227 rows.

## What's on the page

| Visual | Purpose |
|---|---|
| KPI cards | Total revenue, total profit, profit margin, orders, average order value |
| Monthly revenue trend | 24-month line chart showing the Eid (Mar) and 11.11/year-end spikes |
| Revenue by store | Store league table. The online store is #1. |
| Revenue by category | Category mix (donut) |
| Slicer: city | Filters every visual by city |

## DAX

```DAX
Total Revenue   = SUM(retail_sales_pbi[revenue])
Total Profit    = SUM(retail_sales_pbi[profit])
Profit Margin   = DIVIDE([Total Profit], [Total Revenue])
Orders          = DISTINCTCOUNT(retail_sales_pbi[order_id])
Avg Order Value = DIVIDE([Total Revenue], [Orders])

-- Calculated column for a clean monthly axis
Month = FORMAT(retail_sales_pbi[order_date], "YYYY-MM")
```

## How it connects to the SQL work

The SQL in `../sql/` builds the star schema and the `v_sales` fact view. This dashboard is the self-serve layer on top of it: the same numbers as the SQL results (PKR 365.9M revenue, 35.3% margin, 18,000 orders), but explorable by city.
