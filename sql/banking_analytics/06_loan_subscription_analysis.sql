SET search_path = french_banking, public;

-- Loan principal and outstanding balance are portfolio snapshots, not income.
SELECT loan_type, status, COUNT(*) AS loans, SUM(principal) AS principal,
       SUM(outstanding_balance) AS outstanding_balance_snapshot,
       AVG(annual_rate) AS average_annual_rate,
       AVG(monthly_payment) AS average_monthly_payment
FROM loans GROUP BY loan_type, status ORDER BY principal DESC;

SELECT date_trunc('month', start_date)::date AS start_month,
       COUNT(*) AS loans, SUM(principal) AS principal
FROM loans GROUP BY 1 ORDER BY 1;

SELECT category, subcategory, status, COUNT(*) AS subscriptions,
       SUM(amount) AS recurring_amount, AVG(amount) AS average_amount
FROM subscriptions GROUP BY category, subcategory, status
ORDER BY recurring_amount DESC;
