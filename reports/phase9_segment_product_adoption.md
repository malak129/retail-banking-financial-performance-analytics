# Customer-Segment Product Adoption Scorecard

## Business objective

This analysis helps a French retail bank understand how product ownership and observed activity differ across its customer segments. It focuses on one practical question: which segments have broad product coverage, and where does product adoption remain more limited?

## Questions investigated

- How many customers are in each segment?
- What share of each segment has at least one account, card, loan, or subscription?
- How do account balance snapshots differ by segment?
- How does observed transaction activity differ by segment?

## Method and KPI definitions

The customer table is the base population: one row per customer. Accounts, cards, loans, subscriptions, and transactions are each aggregated independently by `customer_id` before being joined to that base. This prevents a customer with several products and many transactions from multiplying the other product counts.

| KPI | Definition | Interpretation |
|---|---|---|
| Customer count | Distinct customers in the segment | Segment population |
| Product ownership % | Customers with at least one record in the product table / customers in segment | Product coverage, not usage or engagement |
| Balance snapshot | Sum of `accounts.current_balance` for the segment | Current account-balance snapshot in EUR; not revenue or profit |
| Average balance per customer | Segment balance snapshot / segment customers | Average snapshot balance among all customers in the segment |
| Average transactions per customer | Distinct transactions / segment customers | Observed transaction volume; not income |
| Average active days per customer | Distinct transaction dates / segment customers | Breadth of observed activity dates in the available period |
| Average absolute transaction flow | Sum of absolute transaction amounts / segment customers | Transaction movement scale; it omits direction and is not revenue |

Ownership is deliberately separated from usage. A card or subscription record indicates a related product record; transaction activity is measured separately.

## Scorecard

Amounts are EUR. Percentages are percentages of customers in the same segment.

| Segment | Customers | Account ownership | Card ownership | Loan ownership | Subscription ownership | Balance snapshot | Avg balance / customer | Avg transactions / customer | Avg active days / customer | Avg absolute flow / customer |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FRAGILE | 111 | 100.00% | 100.00% | 18.02% | 97.30% | €341,691.81 | €3,078.30 | 1,321.85 | 513.68 | €122,889.21 |
| JEUNE | 229 | 100.00% | 100.00% | 10.92% | 98.69% | €680,550.91 | €2,971.84 | 813.49 | 363.38 | €61,318.13 |
| PREMIUM | 232 | 100.00% | 100.00% | 51.72% | 100.00% | €41,881,113.48 | €180,522.04 | 2,963.02 | 814.88 | €423,953.47 |
| PRIVATE | 295 | 100.00% | 100.00% | 37.29% | 100.00% | €137,135,928.51 | €464,867.55 | 3,540.01 | 904.69 | €638,659.53 |
| PRO | 131 | 100.00% | 100.00% | 31.30% | 100.00% | €13,326,852.92 | €101,731.70 | 4,035.01 | 932.85 | €464,337.27 |
| PRO_PREMIUM | 66 | 100.00% | 100.00% | 46.97% | 100.00% | €17,949,963.82 | €271,969.15 | 5,420.11 | 1,032.56 | €681,784.72 |
| SENIOR | 218 | 100.00% | 100.00% | 3.21% | 99.54% | €13,647,820.74 | €62,604.68 | 1,322.57 | 600.59 | €136,791.89 |
| STANDARD | 718 | 100.00% | 100.00% | 44.01% | 100.00% | €51,671,044.84 | €71,965.24 | 2,055.30 | 628.47 | €247,334.94 |

The machine-readable scorecard is [french_segment_product_adoption.csv](french_segment_product_adoption.csv).

## Key findings

### 1. Account and card coverage is uniform in this dataset

Every segment has 100% account ownership and 100% card ownership. This means those two products do not distinguish segments in the generated population. They can still be analysed for balances, transaction activity, and product counts, but not for ownership-gap targeting.

### 2. Loan adoption is the clearest product-coverage difference

Loan ownership ranges from 3.21% for SENIOR customers and 10.92% for JEUNE customers to 51.72% for PREMIUM customers. STANDARD is 44.01%, while PRO_PREMIUM is 46.97%.

This suggests that loan-related product positioning or portfolio composition differs substantially by segment. A reasonable business implication is to review whether lending propositions, eligibility rules, or customer needs differ across segments. The scorecard alone cannot explain why; it does not establish causality, approval rates, or unmet demand.

### 3. Subscription coverage is broad across segments

Subscription ownership is 100% in PREMIUM, PRIVATE, PRO, PRO_PREMIUM, and STANDARD. It is also high in JEUNE (98.69%), SENIOR (99.54%), and FRAGILE (97.30%). The small gaps should be treated as targeted coverage opportunities, not evidence of dissatisfaction or churn.

### 4. Private and premium segments hold most of the balance snapshot

PRIVATE has the largest segment balance snapshot at €137.14m and an average of €464,867.55 per customer. PREMIUM follows at €41.88m and €180,522.04 per customer. Together, these two segments account for approximately 64.68% of the total account-balance snapshot. This is a concentration of balances in the observed snapshot, not a measure of profitability or customer value.

### 5. PRO_PREMIUM and PRO show the highest observed activity intensity

PRO_PREMIUM averages 5,420.11 transactions and 1,032.59 active transaction dates per customer. PRO averages 4,035.01 transactions and 932.87 active dates. Their average absolute transaction flows are also high, at €681,784.72 and €464,337.27 respectively. PRIVATE has a higher average absolute flow than PRO (€638,659.53 versus €464,337.27) but slightly fewer transactions per customer.

These patterns support differentiated service and cash-management conversations for business-oriented segments. They do not prove profitability, revenue generation, or a particular customer need.

### 6. JEUNE and FRAGILE have lower average balances and activity than the higher-value segments

JEUNE has the lowest average balance per customer (€2,971.84) and the lowest average absolute flow (€61,318.13). FRAGILE has a similar average balance (€3,078.30) but higher average absolute flow (€122,889.21). Both segments have fewer average transactions than PRO, PRO_PREMIUM, PRIVATE, and PREMIUM.

This supports a measured opportunity to assess entry-level saving, payment, or financial education propositions. The dataset does not show whether lower balances are appropriate for customer circumstances or whether customers want additional products.

## Practical recommendations

1. **Use segment-specific lending reviews.** Compare loan product mix, principal, and outstanding balances for segments with high and low loan ownership. Treat this as a portfolio and coverage review, not as evidence of credit demand or default risk.

2. **Prioritise cash-management and service design for PRO and PRO_PREMIUM.** Their observed transaction frequency and flow are highest. Review transaction channels, merchant categories, and account types to identify operational needs before proposing changes.

3. **Protect and monitor balance concentration in PRIVATE and PREMIUM.** These segments hold the largest balance snapshot. A follow-up should examine account types and balance distribution within each segment rather than relying only on averages.

4. **Treat JEUNE and FRAGILE as distinct low-balance segments.** Their transaction intensity is not identical, so a single “young or financially constrained” proposition would not be justified by this scorecard. Investigate transaction categories and account characteristics separately.

5. **Do not target account or card ownership gaps using this dataset.** Ownership is universal by segment. Further work should focus on usage, limits, transaction channels, and product mix instead.

## Validation

The scorecard was independently calculated by `scripts/validate_segment_product_adoption.py` from the six relevant French source tables used by this scorecard. The script processes transactions in 250,000-row chunks and aggregates product tables independently at customer grain.

Verified source row counts:

- customers: 2,000
- accounts: 6,023
- cards: 3,590
- loans: 814
- subscriptions: 13,661
- transactions: 4,715,077

The script verified that the eight segment customer counts sum to 2,000 and that each product-owner count is no greater than the segment customer count. The SQL implementation is in [08_customer_segment_product_adoption.sql](../sql/french_banking/08_customer_segment_product_adoption.sql) and uses the same independent fact aggregation pattern.

The initial live execution identified and corrected one SQL portability issue: the PostgreSQL table uses `transaction_timestamp` (the CSV source field is `timestamp`), so both SQL references were changed to the actual database column. The database was not modified. The independent Python validator also corrected its chunked active-day aggregation so dates shared across chunks are deduplicated globally. The corrected SQL was then rerun against the live French schema and reconciled with the regenerated CSV output; the result is recorded below.

Live validation results:

- PostgreSQL connected successfully to `financial_analytics` as the configured application role on `127.0.0.1:5433`.
- The seven French tables were present: `customers` (2,000), `accounts` (6,023), `cards` (3,590), `loans` (814), `subscriptions` (13,661), `merchants` (148), and `transactions` (4,715,077).
- All segment counts, ownership counts, total accounts, balance snapshots, averages, and ownership percentages reconciled with the Python CSV.
- The largest absolute numeric difference was below `0.0000005`, caused by CSV output precision and SQL numeric representation.
- SQL ownership percentages are rounded to four decimal places; the observed maximum difference from the six-decimal CSV output was below `0.00005` percentage points.
- Final result: **PASS — SQL and Python reconcile end to end.**

## Limitations and unsupported questions

- The data is synthetic and should not be presented as evidence about the French banking market.
- Product ownership does not prove active use, satisfaction, suitability, or demand.
- Account balances are snapshots, not revenue, profit, or customer lifetime value.
- Transaction flow is not bank revenue or income, and absolute flow removes direction.
- The scorecard does not measure profitability, fees earned, fraud, defaults, churn, retention, causality, or campaign response.
- No branch, employee, support-ticket, or separate loan-payment analysis is included because those entities are not part of this dataset.
- The segment labels and their business meanings come from the dataset; the scorecard does not independently validate the segmentation methodology.
