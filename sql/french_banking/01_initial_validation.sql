-- French validation queries for the retained french_banking schema.
SET search_path = french_banking, public;

SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'accounts', COUNT(*) FROM accounts
UNION ALL SELECT 'cards', COUNT(*) FROM cards
UNION ALL SELECT 'subscriptions', COUNT(*) FROM subscriptions
UNION ALL SELECT 'loans', COUNT(*) FROM loans
UNION ALL SELECT 'merchants', COUNT(*) FROM merchants
UNION ALL SELECT 'transactions', COUNT(*) FROM transactions
ORDER BY table_name;

-- These are distinct concepts, not bank profit or revenue.
SELECT COUNT(*) AS customer_count FROM customers;
SELECT COUNT(*) AS account_count, SUM(current_balance) AS account_balance_snapshot_total FROM accounts;
SELECT COUNT(*) AS loan_count, SUM(principal) AS total_loan_principal, SUM(outstanding_balance) AS outstanding_balance_snapshot FROM loans;
SELECT COUNT(*) AS transaction_count, SUM(amount) AS signed_transaction_flow FROM transactions;
SELECT transaction_type, COUNT(*) AS transaction_count, SUM(amount) AS signed_amount
FROM transactions GROUP BY transaction_type ORDER BY transaction_count DESC;

-- Fee rows are reported separately because an emitted fee can have an
-- unchanged balance_after_transaction at the overdraft boundary.
SELECT COUNT(*) AS fee_rows FROM transactions WHERE transaction_type = 'fee';
