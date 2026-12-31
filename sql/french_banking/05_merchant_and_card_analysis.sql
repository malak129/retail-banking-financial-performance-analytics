SET search_path = french_banking, public;

-- Merchant analysis uses the transaction fact at its native grain. The
-- catalogue is not joined because transactions have no merchant_id FK and
-- label noise/ATM events are part of the source behavior.
SELECT merchant_name, merchant_category, merchant_mcc,
       COUNT(*) AS transactions, SUM(ABS(amount)) AS absolute_spend,
       AVG(ABS(amount)) AS average_absolute_amount
FROM transactions
WHERE transaction_type LIKE 'card_payment%'
GROUP BY merchant_name, merchant_category, merchant_mcc
ORDER BY absolute_spend DESC LIMIT 50;

SELECT transaction_type, payment_channel, COUNT(*) AS card_transactions,
       SUM(ABS(amount)) AS absolute_spend
FROM transactions
WHERE transaction_type LIKE 'card_payment%'
GROUP BY transaction_type, payment_channel ORDER BY absolute_spend DESC;

SELECT COUNT(*) AS cards, COUNT(DISTINCT customer_id) AS card_customers,
       COUNT(DISTINCT account_id) AS card_accounts
FROM cards;
