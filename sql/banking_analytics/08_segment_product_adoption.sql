-- Customer-segment product adoption scorecard
-- Grain: one row per customer in customer_base, then one row per segment.
-- Product ownership means at least one related record; it is not proof of usage.
-- Each fact table is aggregated independently before it is joined to customers.

SET search_path = french_banking, public;

WITH customer_base AS (
    SELECT customer_id, customer_segment
    FROM customers
),
account_by_customer AS (
    SELECT customer_id,
           COUNT(DISTINCT account_id) AS account_count,
           SUM(current_balance)::numeric AS balance_snapshot
    FROM accounts
    GROUP BY customer_id
),
card_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT card_id) AS card_count
    FROM cards
    GROUP BY customer_id
),
loan_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT loan_id) AS loan_count
    FROM loans
    GROUP BY customer_id
),
subscription_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT subscription_id) AS subscription_count
    FROM subscriptions
    GROUP BY customer_id
),
transaction_by_customer AS (
    SELECT customer_id,
           COUNT(DISTINCT transaction_id) AS transaction_count,
           COUNT(DISTINCT transaction_timestamp::date) AS active_days,
           SUM(ABS(amount))::numeric AS absolute_transaction_flow
    FROM transactions
    GROUP BY customer_id
),
customer_scorecard AS (
    SELECT c.customer_id,
           c.customer_segment,
           COALESCE(a.account_count, 0) AS account_count,
           COALESCE(a.balance_snapshot, 0)::numeric AS balance_snapshot,
           COALESCE(cd.card_count, 0) AS card_count,
           COALESCE(l.loan_count, 0) AS loan_count,
           COALESCE(s.subscription_count, 0) AS subscription_count,
           COALESCE(t.transaction_count, 0) AS transaction_count,
           COALESCE(t.active_days, 0) AS active_days,
           COALESCE(t.absolute_transaction_flow, 0)::numeric AS absolute_transaction_flow
    FROM customer_base c
    LEFT JOIN account_by_customer a USING (customer_id)
    LEFT JOIN card_by_customer cd USING (customer_id)
    LEFT JOIN loan_by_customer l USING (customer_id)
    LEFT JOIN subscription_by_customer s USING (customer_id)
    LEFT JOIN transaction_by_customer t USING (customer_id)
)
SELECT customer_segment,
       COUNT(*) AS customer_count,
       COUNT(*) FILTER (WHERE account_count > 0) AS account_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE account_count > 0) / NULLIF(COUNT(*), 0), 4) AS account_ownership_pct,
       COUNT(*) FILTER (WHERE card_count > 0) AS card_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE card_count > 0) / NULLIF(COUNT(*), 0), 4) AS card_ownership_pct,
       COUNT(*) FILTER (WHERE loan_count > 0) AS loan_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE loan_count > 0) / NULLIF(COUNT(*), 0), 4) AS loan_ownership_pct,
       COUNT(*) FILTER (WHERE subscription_count > 0) AS subscription_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE subscription_count > 0) / NULLIF(COUNT(*), 0), 4) AS subscription_ownership_pct,
       SUM(account_count) AS total_accounts,
       SUM(balance_snapshot)::numeric AS balance_snapshot,
       AVG(balance_snapshot)::numeric AS average_balance_per_customer,
       AVG(transaction_count)::numeric AS average_transactions_per_customer,
       AVG(active_days)::numeric AS average_active_days_per_customer,
       AVG(absolute_transaction_flow)::numeric AS average_absolute_transaction_flow_per_customer
FROM customer_scorecard
GROUP BY customer_segment
ORDER BY customer_segment;

-- Optional customer-grain output for detailed review without joining facts together.
WITH customer_base AS (
    SELECT customer_id, customer_segment FROM customers
), account_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT account_id) AS account_count, SUM(current_balance)::numeric AS balance_snapshot
    FROM accounts GROUP BY customer_id
), card_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT card_id) AS card_count FROM cards GROUP BY customer_id
), loan_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT loan_id) AS loan_count FROM loans GROUP BY customer_id
), subscription_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT subscription_id) AS subscription_count FROM subscriptions GROUP BY customer_id
), transaction_by_customer AS (
    SELECT customer_id, COUNT(DISTINCT transaction_id) AS transaction_count,
           COUNT(DISTINCT transaction_timestamp::date) AS active_days, SUM(ABS(amount))::numeric AS absolute_transaction_flow
    FROM transactions GROUP BY customer_id
)
SELECT c.customer_id, c.customer_segment,
       COALESCE(a.account_count, 0) AS account_count,
       COALESCE(a.balance_snapshot, 0)::numeric AS balance_snapshot,
       COALESCE(cd.card_count, 0) AS card_count,
       COALESCE(l.loan_count, 0) AS loan_count,
       COALESCE(s.subscription_count, 0) AS subscription_count,
       COALESCE(t.transaction_count, 0) AS transaction_count,
       COALESCE(t.active_days, 0) AS active_days,
       COALESCE(t.absolute_transaction_flow, 0)::numeric AS absolute_transaction_flow
FROM customer_base c
LEFT JOIN account_by_customer a USING (customer_id)
LEFT JOIN card_by_customer cd USING (customer_id)
LEFT JOIN loan_by_customer l USING (customer_id)
LEFT JOIN subscription_by_customer s USING (customer_id)
LEFT JOIN transaction_by_customer t USING (customer_id)
ORDER BY c.customer_segment, c.customer_id;
