# French SQL KPI audit

SQL KPIs were compared with independent Pandas calculations from PostgreSQL. Transaction rows were read in 250,000-row chunks.

| Metric | SQL | Pandas | Difference | Result |
|---|---:|---:|---:|---|
| customer_count | 2000.0 | 2000.0 | 0.0 | PASS |
| account_count | 6023.0 | 6023.0 | 0.0 | PASS |
| account_balance_snapshot | 276634967.02511245 | 276634967.02511245 | 0.0 | PASS |
| loan_count | 814.0 | 814.0 | 0.0 | PASS |
| loan_principal | 116705305.54 | 116705305.54 | 0.0 | PASS |
| loan_outstanding_snapshot | 98800649.88 | 98800649.88 | 0.0 | PASS |
| subscription_count | 13661.0 | 13661.0 | 0.0 | PASS |
| subscription_amount | 485653.28 | 485653.28 | 0.0 | PASS |
| transaction_count | 4715077.0 | 4715077.0 | 0.0 | PASS |
| signed_transaction_flow | 27064953.02 | 27064953.020000003 | 3.725290298461914e-09 | PASS |
| card_payment_count | 3907528.0 | 3907528.0 | 0.0 | PASS |
| active_customer_count | 2000.0 | 2000.0 | 0.0 | PASS |

Definitions: account balance is a current-balance snapshot; loan principal and outstanding balance are portfolio measures; transaction amount is a signed flow; card-payment count is based on transaction types beginning `card_payment`; active customer means at least one transaction. None is bank revenue or profit.

All SQL/Pandas comparisons passed. Independent fact tables are aggregated before customer-level combinations in `07_customer_activity.sql` to prevent join fan-out.