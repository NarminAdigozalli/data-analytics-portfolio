-- Customer churn analysis: every query is one business question.
-- Table: customers(customerID, gender, SeniorCitizen, Partner, Dependents, tenure, InternetService,
--                  Contract, PaymentMethod, MonthlyCharges, TotalCharges, Churn, ChurnFlag)
-- ChurnFlag is 1 for churned customers, 0 otherwise, so AVG(ChurnFlag) is the churn rate.
-- You can run these in DB Browser for SQLite after opening output/churn.db.
-- The line "-- name: xxx" tells analyze.py what to call each result file.

-- name: overall_churn
-- Q: What share of customers left? (the baseline everything else is compared with)
SELECT COUNT(*) AS customers,
       SUM(ChurnFlag) AS churned,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers;

-- name: churn_by_contract
-- Q: Does contract type change who leaves? (GROUP BY = split into groups, then count per group)
SELECT Contract,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- name: churn_by_tenure
-- Q: Are new customers more likely to leave? (CASE WHEN builds tenure bands)
SELECT CASE WHEN tenure < 6 THEN '0-5 months'
            WHEN tenure < 12 THEN '6-11 months'
            WHEN tenure < 24 THEN '12-23 months'
            WHEN tenure < 48 THEN '24-47 months'
            ELSE '48+ months' END AS tenure_band,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY tenure_band
ORDER BY MIN(tenure);

-- name: churn_by_internet
-- Q: Is a particular internet product losing customers?
SELECT InternetService,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct,
       ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charge
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;

-- name: churn_by_payment
-- Q: Does payment method matter?
SELECT PaymentMethod,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;

-- name: risky_segment
-- Q: Where is the worst combination? (two columns in GROUP BY, HAVING keeps groups with enough customers)
SELECT Contract, InternetService,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract, InternetService
HAVING COUNT(*) >= 100
ORDER BY churn_rate_pct DESC
LIMIT 5;

-- name: revenue_at_risk
-- Q: How much monthly revenue did churned customers represent? (JOIN adds the contract commitment length)
SELECT c.Contract,
       l.commitment_months,
       COUNT(*) AS churned_customers,
       ROUND(SUM(c.MonthlyCharges), 0) AS monthly_revenue_lost
FROM customers c
JOIN contract_lookup l ON l.Contract = c.Contract
WHERE c.ChurnFlag = 1
GROUP BY c.Contract, l.commitment_months
ORDER BY monthly_revenue_lost DESC;
