# French Power BI Guide

## Project

The French PBIP project is `powerbi/FrenchFinancialAnalytics/FrenchFinancialAnalytics.pbip`. It is the retained Power BI project. The model uses Import partitions with PostgreSQL M expressions against `127.0.0.1:5433`, database `financial_analytics`, schema `french_banking`.

## Model design

The model contains `DimCustomers`, `DimAccounts`, `DimCards`, `DimLoans`, `DimSubscriptions`, `DimMerchants`, `FactTransactions`, `DimDate`, and `_Measures`. Relationships follow the validated hierarchy: accounts to customers, cards/loans/subscriptions to accounts, transactions to accounts, and transactions to dates. This avoids direct multi-fact joins that could multiply additive amounts.

## Measures

Measures are stored in `_Measures.tmdl`. They cover customer and account counts, account-balance snapshots, transaction volume and signed flow, incoming/outgoing flows, card-payment activity, loan principal and outstanding snapshots, subscription counts and amounts, fee events, and basic month time comparisons.

All monetary measures use EUR formatting. Balance snapshots and loan principal/outstanding values are not revenue or profit. Signed transaction flow is not bank income. Card payments are spending activity, not confirmed fraud.

Fee handling uses two definitions: `Fee Events` counts all `fee`/`rejection_fee` event rows (251,105 in the current data; the current output has 251,105 `fee` and zero `rejection_fee` rows). The separate 144,303 count is the number of fee rows with unchanged balance snapshots in source emission order and is documented as rejected/unchanged posting behavior, not a second event total.

## Report pages

The project definition contains seven pages: Executive Overview, Customer Analytics, Account Analytics, Transaction Analytics, Card Analytics, Loan Analytics, and Subscription Analytics. Each page has French-specific card and chart visual definitions using the measures and fields in the French model.

## Validation status

All project JSON files parse successfully and the model/report files use the supported French table fields and EUR formatting. PostgreSQL KPI reconciliation was performed independently. The TMDL model was also opened and refreshed in Power BI Desktop after quoting `Month Number` correctly and fixing the DimDate M string escaping. The refresh loaded 2,000 customers, 6,023 accounts, 3,590 cards, 814 loans, 13,661 subscriptions, 148 merchants, 1,096 dates, and 4,715,077 transactions. Both incomplete-data and relationship-refresh warnings disappeared. The report rendered populated KPI cards and titled visuals. The Executive Overview date slicer was tested by changing and restoring its start date; customer-segment filtering, exhaustive cross-highlighting, tooltip behavior and performance under every filter remain outside the recorded validation scope.
