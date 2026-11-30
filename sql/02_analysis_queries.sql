-- Business questions answered with SQL (CTEs + window functions)
-- Each query is separated by a "-- name:" header so src/run_analysis.py can run them one by one.

-- name: kpi_summary
-- Q1. Headline KPIs: revenue, profit, margin, orders, average order value
SELECT
    ROUND(SUM(revenue))                           AS total_revenue,
    ROUND(SUM(profit))                            AS total_profit,
    ROUND(100.0 * SUM(profit) / SUM(revenue), 1)  AS margin_pct,
    COUNT(DISTINCT order_id)                      AS orders,
    ROUND(SUM(revenue) / COUNT(DISTINCT order_id)) AS avg_order_value
FROM v_sales;

-- name: monthly_trend
-- Q2. Monthly revenue with month-over-month growth and 3-month moving average
WITH monthly AS (
    SELECT year_month, SUM(revenue) AS revenue
    FROM v_sales
    GROUP BY year_month
)
SELECT
    year_month,
    ROUND(revenue)                                                     AS revenue,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
          / LAG(revenue) OVER (ORDER BY year_month), 1)                AS mom_growth_pct,
    ROUND(AVG(revenue) OVER (ORDER BY year_month
                             ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS moving_avg_3m
FROM monthly
ORDER BY year_month;

-- name: yoy_by_category
-- Q3. Year-over-year growth by category (2025 vs 2024)
WITH yearly AS (
    SELECT category,
           SUM(CASE WHEN substr(order_date, 1, 4) = '2024' THEN revenue END) AS rev_2024,
           SUM(CASE WHEN substr(order_date, 1, 4) = '2025' THEN revenue END) AS rev_2025
    FROM v_sales
    GROUP BY category
)
SELECT category,
       ROUND(rev_2024) AS rev_2024,
       ROUND(rev_2025) AS rev_2025,
       ROUND(100.0 * (rev_2025 - rev_2024) / rev_2024, 1) AS yoy_growth_pct
FROM yearly
ORDER BY yoy_growth_pct DESC;

-- name: store_ranking
-- Q4. Store league table with revenue rank and share of total
SELECT
    store_name,
    city,
    ROUND(SUM(revenue))                                              AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)       AS share_pct,
    ROUND(100.0 * SUM(profit) / SUM(revenue), 1)                     AS margin_pct,
    RANK() OVER (ORDER BY SUM(revenue) DESC)                         AS revenue_rank
FROM v_sales
GROUP BY store_name, city
ORDER BY revenue_rank;

-- name: top_products_per_category
-- Q5. Top 2 products in each category by revenue
WITH product_rev AS (
    SELECT category, product_name, SUM(revenue) AS revenue, SUM(quantity) AS units
    FROM v_sales
    GROUP BY category, product_name
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM product_rev
)
SELECT category, product_name, ROUND(revenue) AS revenue, units
FROM ranked
WHERE rn <= 2
ORDER BY category, rn;

-- name: pareto_customers
-- Q6. Pareto check: what share of revenue comes from the top 20% of customers?
WITH cust AS (
    SELECT customer_id, SUM(revenue) AS revenue
    FROM v_sales
    GROUP BY customer_id
),
tiers AS (
    SELECT revenue, NTILE(5) OVER (ORDER BY revenue DESC) AS quintile
    FROM cust
)
SELECT
    'Q' || quintile                                                   AS customer_quintile,
    COUNT(*)                                                          AS customers,
    ROUND(SUM(revenue))                                               AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)        AS revenue_share_pct
FROM tiers
GROUP BY quintile
ORDER BY quintile;

-- name: rfm_segments
-- Q7. RFM customer segmentation
WITH base AS (
    SELECT customer_id,
           julianday('2026-01-01') - julianday(MAX(order_date)) AS recency_days,
           COUNT(DISTINCT order_id)                              AS frequency,
           SUM(revenue)                                          AS monetary
    FROM v_sales
    GROUP BY customer_id
),
scored AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY recency_days DESC) AS r,
           NTILE(4) OVER (ORDER BY frequency)         AS f,
           NTILE(4) OVER (ORDER BY monetary)          AS m
    FROM base
)
SELECT
    CASE
        WHEN r >= 3 AND f >= 3 AND m >= 3 THEN '1. Champions'
        WHEN r >= 3 AND f >= 2             THEN '2. Loyal'
        WHEN r >= 3                        THEN '3. Recent / Promising'
        WHEN r = 2                         THEN '4. Needs attention'
        ELSE                                    '5. At risk / Lost'
    END                              AS segment,
    COUNT(*)                         AS customers,
    ROUND(AVG(recency_days))         AS avg_recency_days,
    ROUND(AVG(frequency), 1)         AS avg_orders,
    ROUND(AVG(monetary))             AS avg_revenue
FROM scored
GROUP BY segment
ORDER BY segment;

-- name: payment_mix
-- Q8. Payment method mix by city
SELECT s.city,
       ROUND(100.0 * SUM(o.payment_method = 'Card')   / COUNT(*), 1) AS card_pct,
       ROUND(100.0 * SUM(o.payment_method = 'Cash')   / COUNT(*), 1) AS cash_pct,
       ROUND(100.0 * SUM(o.payment_method = 'Wallet') / COUNT(*), 1) AS wallet_pct
FROM orders o
JOIN stores s ON s.store_id = o.store_id
GROUP BY s.city
ORDER BY card_pct DESC;
