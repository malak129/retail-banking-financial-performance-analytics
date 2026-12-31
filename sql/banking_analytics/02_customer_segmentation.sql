SET search_path = french_banking, public;

-- Customer grain: one row per customer. These are descriptive segments from
-- the generator, not profitability or credit decisions.
SELECT customer_segment, profile, COUNT(*) AS customers,
       AVG(age) AS average_age, AVG(monthly_income) AS average_monthly_income,
       AVG(financial_score) AS average_financial_score
FROM customers
GROUP BY customer_segment, profile
ORDER BY customers DESC;

SELECT country, city, COUNT(*) AS customers
FROM customers GROUP BY country, city ORDER BY customers DESC, city;
