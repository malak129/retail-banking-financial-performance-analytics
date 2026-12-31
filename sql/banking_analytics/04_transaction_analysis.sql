SET search_path = french_banking, public;

-- Transaction grain: one row per generated account transaction. Signed amount
-- is a transaction flow, not bank revenue.
SELECT date_trunc('month', transaction_timestamp)::date AS month,
       transaction_type, payment_channel, COUNT(*) AS transactions,
       SUM(amount) AS signed_amount, AVG(amount) AS average_signed_amount
FROM transactions
GROUP BY 1, 2, 3 ORDER BY 1, 2, 3;

SELECT CASE WHEN amount > 0 THEN 'incoming' WHEN amount < 0 THEN 'outgoing' ELSE 'zero' END AS flow_direction,
       COUNT(*) AS transactions, SUM(amount) AS signed_amount,
       SUM(ABS(amount)) AS absolute_flow_amount
FROM transactions GROUP BY 1 ORDER BY 1;

SELECT payment_channel, transaction_type, COUNT(*) AS transactions, SUM(amount) AS signed_amount
FROM transactions GROUP BY payment_channel, transaction_type ORDER BY transactions DESC;
