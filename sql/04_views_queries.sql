CREATE OR REPLACE VIEW v_monthly_spend AS
SELECT TRUNC(txn_date, 'MM') AS month_start, SUM(amount) AS net_spend, COUNT(*) AS txn_count
FROM fact_expense GROUP BY TRUNC(txn_date, 'MM');

CREATE OR REPLACE VIEW v_budget_vs_actual AS
SELECT b.month_start, c.category_name, b.budget_amount, NVL(SUM(f.amount), 0) AS actual_amount,
       b.budget_amount - NVL(SUM(f.amount), 0) AS variance
FROM budget b
JOIN dim_category c ON c.category_id = b.category_id
LEFT JOIN fact_expense f ON f.category_id = b.category_id AND TRUNC(f.txn_date, 'MM') = b.month_start
GROUP BY b.month_start, c.category_name, b.budget_amount;

-- 1. Monthly totals (compare with data/raw/control_totals.csv)
SELECT TO_CHAR(month_start, 'YYYY-MM') AS month, net_spend FROM v_monthly_spend ORDER BY month_start;

-- 2. Month-on-month change and running total
SELECT month_start, net_spend,
       net_spend - LAG(net_spend) OVER (ORDER BY month_start) AS mom_change,
       SUM(net_spend) OVER (ORDER BY month_start) AS running_total
FROM v_monthly_spend ORDER BY month_start;

-- 3. Category share
SELECT c.category_name, SUM(f.amount) AS net_spend,
       ROUND(100 * RATIO_TO_REPORT(SUM(f.amount)) OVER (), 1) AS pct
FROM fact_expense f JOIN dim_category c USING (category_id)
GROUP BY c.category_name ORDER BY net_spend DESC;

-- 4. Test cases: uncategorised, refunds, month-end rows
SELECT f.* FROM fact_expense f JOIN dim_category c ON c.category_id = f.category_id WHERE c.category_name = 'Uncategorised';
SELECT * FROM fact_expense WHERE txn_type = 'Refund' ORDER BY txn_date;
SELECT * FROM fact_expense WHERE TRUNC(txn_date) = LAST_DAY(TRUNC(txn_date)) ORDER BY txn_date;

-- 5. Flagged breaches
SELECT * FROM budget_alert ORDER BY month_start, over_by DESC;
