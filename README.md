# Retail Banking & Financial Performance Analytics

An end-to-end Data Analyst portfolio project exploring customer behaviour, product adoption, account-balance concentration and observed transaction activity in a synthetic retail-banking dataset. PostgreSQL, Python, Excel and Power BI are used to turn validated data into practical management reporting.

## Dashboard previews

### Excel dashboard

![Executive Dashboard](assets/screenshots/excel-executive-dashboard.png)

*Executive Dashboard — portfolio balances, loan principal and transaction activity.*

![Customer Analysis](assets/screenshots/excel-customer-analysis.png)

*Customer Analysis — segment populations, product ownership and observed activity.*

![Transaction Analysis](assets/screenshots/excel-transaction-analysis.png)

*Transaction Analysis — transaction volume, signed flows and transaction-type patterns.*

### Power BI report

The interactive Power BI project contains seven pages: [Executive Overview, Customer Analytics, Account Analytics, Transaction Analytics, Card Analytics, Loan Analytics and Subscription Analytics](powerbi/RetailBankingAnalytics/RetailBankingAnalytics.pbip). It requires a local PostgreSQL connection for refresh.

## Business analysis and key findings

The business objective is to help a retail bank understand how customer segments differ in product ownership, account-balance snapshots, loan coverage and observed transaction activity. The analysis asks:

- How large are the customer segments and how broadly are accounts, cards, loans and subscriptions owned?
- Where do product ownership, balance snapshots and observed activity differ meaningfully between segments?
- How do transaction volume, signed flows and activity patterns vary across the available period?

- The project covers 2,000 customers, 6,023 accounts, 3,590 cards, 814 loans, 13,661 subscriptions, 148 merchants and 4.715 million transactions.
- The account-balance snapshot is **€276.63 million**, total loan principal is **€116.71 million**, and signed transaction flow is **€27.06 million**. These are portfolio and transaction measures, not revenue or profit.
- Outgoing transaction flows are represented as negative values. Transaction volume and signed flow describe account activity; they are not bank revenue or income.
- Card-payment transactions represent **82.9%** of card transactions in the validated KPI definition. A flagged transaction is not treated as confirmed fraud.
- Account and card ownership is **100% in every segment**, so ownership gaps do not distinguish segments in this generated population.
- PRIVATE and PREMIUM together represent approximately **64.68%** of the account-balance snapshot, indicating concentration in the observed balances.
- Loan ownership ranges from **3.21%** in SENIOR to **51.72%** in PREMIUM, making lending coverage the clearest segment-level product difference.
- PRO_PREMIUM and PRO show the highest observed transaction intensity in the segment scorecard; transaction flows are movements, not bank income.

These observations support three practical follow-ups: review lending coverage and loan composition by segment; examine transaction channels, merchant categories and account types for PRO and PRO_PREMIUM; and monitor PRIVATE and PREMIUM balance concentration at account level rather than relying only on averages. These are analytical priorities, not causal conclusions about customer needs.

## Tools and skills demonstrated

- **PostgreSQL and SQL:** relational modelling, KPI queries, independent fact-table aggregation and time analysis.
- **Python and Pandas:** profiling, chunked validation and independent KPI reconciliation.
- **NumPy, Matplotlib and Seaborn:** numerical checks and exploratory visual analysis in five executed Jupyter notebooks.
- **Excel:** management dashboard design using compact analytical extracts.
- **Power BI:** semantic model, DAX measures, relationships, filters and interactive reporting.
- **Analysis:** metric definitions, validation controls and business interpretation with explicit limitations.

Product and transaction facts are aggregated independently at customer grain before they are combined. This prevents one-to-many joins from inflating ownership counts, balances or activity measures.

## Dataset

The project uses the [synthetic-bank-dataset](https://github.com/mbazouz/synthetic-bank-dataset) generator with a French locale, EUR monetary values and a three-year period from 28 December 2023 to 27 December 2026. It is synthetic data and does not represent actual customers or the French banking market.

| Entity | Rows |
|---|---:|
| Customers | 2,000 |
| Accounts | 6,023 |
| Cards | 3,590 |
| Loans | 814 |
| Subscriptions | 13,661 |
| Merchants | 148 |
| Transactions | 4,715,077 |

The generated records contain realistic-looking but synthetic identifiers and labels; no production customer information is used.

The upstream attribution and applicable terms are retained in [docs/dataset/LICENSE](docs/dataset/LICENSE) and [docs/dataset/NOTICE](docs/dataset/NOTICE). The upstream project uses the PolyForm Noncommercial License 1.0.0; commercial use requires separate licensing review.

Important limitations: product ownership does not prove active use, customer satisfaction, suitability or unmet demand. Account balances are snapshots, transaction flows are not revenue or income, and the data does not support profitability, customer lifetime value, confirmed-fraud, default-rate, churn, retention or causal analysis. Fee and rejection-fee events are retained, but unchanged fee snapshots may represent rejected or unposted balance movements; they should not be treated as confirmed cash movements or bank revenue. Branches, employees, support tickets and a separate loan-payment table are not available.

## Project structure

```text
database/                PostgreSQL schema and database scripts
sql/banking_analytics/   SQL analyses and KPI queries
scripts/                 Loading, validation and dashboard helpers
notebooks/               Executed Python EDA notebooks
excel/                   Excel dashboard and Power Query examples
powerbi/                 Power BI PBIP report and semantic model
docs/                    Setup, data model and usage guides
reports/                 Validation and business-analysis reports
assets/screenshots/      Dashboard preview images
requirements.txt         Python dependencies
.env.example             Local connection template
```

Local PostgreSQL data files, generated raw data, credentials, application caches and virtual-environment files are intentionally excluded from the public package.

## How to explore the project

- Read the [customer-segment product adoption scorecard](reports/segment_product_adoption.md) for the focused business analysis and SQL/Python reconciliation.
- Review the [Excel dashboard](excel/retail_banking_dashboard.xlsx) for a compact management view.
- Open the [Power BI project](powerbi/RetailBankingAnalytics/RetailBankingAnalytics.pbip) in Power BI Desktop for interactive exploration.
- Follow the [SQL and EDA guide](docs/sql_eda_guide.md), [Excel dashboard guide](docs/excel_dashboard_guide.md) and [Power BI guide](docs/powerbi_guide.md) for local reproduction details. The validated source configuration used 2,000 customers, seed `4242`, the French locale and the default three-year window.
- Install the documented Python dependencies from [requirements.txt](requirements.txt) and use [.env.example](.env.example) as the local connection template; credentials are not stored in the repository.
