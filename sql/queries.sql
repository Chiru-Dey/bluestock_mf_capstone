-- Q1: Top 5 funds by AUM (latest quarter)
SELECT fund_house, aum_crore, num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC
LIMIT 5;

-- Q2: Average NAV per scheme per month
SELECT f.scheme_name, d.year, d.month, ROUND(AVG(n.nav), 2) AS avg_nav
FROM fact_nav n
JOIN dim_fund f ON f.amfi_code = n.amfi_code
JOIN dim_date d ON d.date = n.nav_date
GROUP BY n.amfi_code, d.year, d.month
ORDER BY n.amfi_code, d.year, d.month;

-- Q3: SIP inflow YoY growth
WITH yearly AS (
    SELECT strftime('%Y', month || '-01') AS year,
           ROUND(SUM(sip_inflow_crore), 2) AS total_inflow_crore
    FROM fact_sip_industry
    GROUP BY 1
)
SELECT year, total_inflow_crore,
       ROUND((total_inflow_crore - LAG(total_inflow_crore) OVER (ORDER BY year)) * 100.0
             / LAG(total_inflow_crore) OVER (ORDER BY year), 2) AS yoy_growth_pct
FROM yearly;

-- Q4: Transactions by state
SELECT state,
       COUNT(*)            AS tx_count,
       SUM(amount_inr)     AS total_inr,
       ROUND(AVG(amount_inr), 0) AS avg_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_inr DESC;

-- Q5: Funds with expense_ratio < 1%
SELECT fund_house, scheme_name, category, sub_category, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct;

-- Q6: Category net inflows FY 2024-25
SELECT category, ROUND(SUM(net_inflow_crore), 2) AS net_inflow_crore_fy25
FROM fact_category_inflows
WHERE month BETWEEN '2024-04' AND '2025-03'
GROUP BY category
ORDER BY net_inflow_crore_fy25 DESC;

-- Q7: Transaction type split
SELECT transaction_type,
       COUNT(*)        AS tx_count,
       SUM(amount_inr) AS total_inr,
       ROUND(AVG(amount_inr), 0) AS avg_inr
FROM fact_transactions
GROUP BY transaction_type;

-- Q8: Top 5 schemes by Sharpe ratio
SELECT f.fund_house, f.scheme_name, p.sharpe_ratio, p.return_3yr_pct, p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

-- Q9: Sector allocation across equity portfolios
SELECT sector,
       COUNT(*) AS holdings,
       ROUND(SUM(weight_pct), 2) AS total_weight_pct
FROM fact_portfolio
GROUP BY sector
ORDER BY total_weight_pct DESC;

-- Q10: T30 vs B30 contribution
SELECT city_tier,
       COUNT(DISTINCT investor_id) AS investors,
       SUM(amount_inr) AS total_inr,
       ROUND(SUM(amount_inr) * 100.0 / (SELECT SUM(amount_inr) FROM fact_transactions), 2) AS share_pct
FROM fact_transactions
GROUP BY city_tier;