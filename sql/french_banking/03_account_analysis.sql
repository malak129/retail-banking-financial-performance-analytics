SET search_path = french_banking, public;

-- Account grain: one row per account; current_balance is a snapshot.
SELECT account_type, role, status, COUNT(*) AS accounts,
       SUM(current_balance) AS current_balance_snapshot,
       AVG(current_balance) AS average_current_balance
FROM accounts GROUP BY account_type, role, status
ORDER BY current_balance_snapshot DESC;

SELECT c.customer_segment, COUNT(DISTINCT a.customer_id) AS customers,
       COUNT(a.account_id) AS accounts, SUM(a.current_balance) AS balance_snapshot
FROM customers c LEFT JOIN accounts a ON a.customer_id = c.customer_id
GROUP BY c.customer_segment ORDER BY balance_snapshot DESC;
