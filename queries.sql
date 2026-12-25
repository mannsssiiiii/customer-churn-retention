-- name: Overall
SELECT COUNT(*) AS customers, ROUND(100.0*AVG(Churn='Yes'),1) AS churn_pct,
       ROUND(SUM(CASE WHEN Churn='Yes' THEN MonthlyCharges END)) AS monthly_revenue_lost,
       ROUND(100.0*SUM(CASE WHEN Churn='Yes' THEN MonthlyCharges ELSE 0 END)/SUM(MonthlyCharges),1) AS revenue_lost_pct
FROM customers;
-- name: By contract
SELECT Contract, COUNT(*) AS customers, ROUND(100.0*AVG(Churn='Yes'),1) AS churn_pct
FROM customers GROUP BY Contract ORDER BY churn_pct DESC;
-- name: By tenure
SELECT CASE WHEN tenure<=12 THEN '0-12 months' WHEN tenure<=24 THEN '13-24 months'
            WHEN tenure<=48 THEN '25-48 months' ELSE '49+ months' END AS tenure_group,
       COUNT(*) AS customers, ROUND(100.0*AVG(Churn='Yes'),1) AS churn_pct
FROM customers GROUP BY tenure_group ORDER BY MIN(tenure);
-- name: By internet service
SELECT InternetService, COUNT(*) AS customers, ROUND(100.0*AVG(Churn='Yes'),1) AS churn_pct,
       ROUND(AVG(MonthlyCharges),1) AS avg_monthly
FROM customers GROUP BY InternetService ORDER BY churn_pct DESC;
-- name: By payment method
SELECT PaymentMethod, COUNT(*) AS customers, ROUND(100.0*AVG(Churn='Yes'),1) AS churn_pct
FROM customers GROUP BY PaymentMethod ORDER BY churn_pct DESC;
-- name: High risk segment
SELECT COUNT(*) AS customers, ROUND(100.0*AVG(Churn='Yes'),1) AS churn_pct,
       ROUND(100.0*SUM(Churn='Yes')/(SELECT SUM(Churn='Yes') FROM customers),1) AS share_of_all_churn
FROM customers WHERE Contract='Month-to-month' AND tenure<=12;
