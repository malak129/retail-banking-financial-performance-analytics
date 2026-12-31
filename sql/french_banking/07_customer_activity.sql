SET search_path = french_banking, public;

-- Aggregate each fact independently before combining customer scorecard
-- measures; this prevents account/transaction/card fan-out.
WITH tx AS (
    SELECT customer_id, COUNT(*) AS transaction_count,
           COUNT(DISTINCT transaction_timestamp::date) AS active_days,
           SUM(ABS(amount)) AS absolute_transaction_flow
    FROM transactions GROUP BY customer_id
), acct AS (
    SELECT customer_id, COUNT(*) AS account_count, SUM(current_balance) AS balance_snapshot
    FROM accounts GROUP BY customer_id
), card AS (
    SELECT customer_id, COUNT(*) AS card_count FROM cards GROUP BY customer_id
)
SELECT c.customer_id, c.customer_segment, c.profile,
       COALESCE(acct.account_count, 0) AS account_count,
       COALESCE(acct.balance_snapshot, 0) AS balance_snapshot,
       COALESCE(tx.transaction_count, 0) AS transaction_count,
       COALESCE(tx.active_days, 0) AS active_days,
       COALESCE(tx.absolute_transaction_flow, 0) AS absolute_transaction_flow,
       COALESCE(card.card_count, 0) AS card_count
FROM customers c
LEFT JOIN acct ON acct.customer_id = c.customer_id
LEFT JOIN tx ON tx.customer_id = c.customer_id
LEFT JOIN card ON card.customer_id = c.customer_id;

SELECT CASE WHEN transaction_count = 0 THEN 'inactive' ELSE 'active' END AS activity_status,
       COUNT(*) AS customers
FROM (
    SELECT c.customer_id, COUNT(t.transaction_id) AS transaction_count
    FROM customers c LEFT JOIN transactions t ON t.customer_id = c.customer_id
    GROUP BY c.customer_id
) x GROUP BY 1 ORDER BY 1;
