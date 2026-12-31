# French Retail Banking Analytics

An end-to-end analytics case study for a synthetic French retail-banking dataset. The project examines how customer segments differ in product ownership, account balances and observed transaction activity, with validated SQL, Python, Excel and Power BI deliverables.

## Business context

A retail bank wants a clearer view of customer behaviour and product adoption across its customer segments. The analysis focuses on descriptive questions that can be supported by the available data: where product coverage is broad or limited, how balances are distributed, and which segments show higher observed transaction intensity.

The project does not attempt to estimate bank profitability, detect confirmed fraud, predict defaults or infer causal drivers of customer behaviour.

## Business questions

- How large is each customer segment?
- What proportion of customers have accounts, cards, loans and subscriptions?
- How do account-balance snapshots differ across segments?
- How do transaction volume, active days and signed transaction flows vary over time and by segment?
- Which account, card, loan, merchant and subscription patterns are visible in the data?
- Which findings are suitable for management follow-up, and which require additional data?

## Dashboard previews

### Power BI

The Power BI project contains seven report pages: Executive Overview, Customer Analytics, Account Analytics, Transaction Analytics, Card Analytics, Loan Analytics and Subscription Analytics. The project file is available at [powerbi/FrenchFinancialAnalytics/FrenchFinancialAnalytics.pbip](powerbi/FrenchFinancialAnalytics/FrenchFinancialAnalytics.pbip).

The PBIP report requires a local PostgreSQL connection for refresh. The public package should include sanitized screenshots captured from Power BI Desktop before publication.

### Excel

The Excel workbook provides a compact management-oriented view of the same validated analysis. These preview images are generated from the workbook's existing dashboard renders.

![Excel Executive Dashboard](assets/screenshots/excel-executive-dashboard.png)

*Executive Dashboard — headline balances, loan principal and transaction activity.*

![Excel Customer Analysis](assets/screenshots/excel-customer-analysis.png)

*Customer Analysis — segment populations, product adoption and activity comparisons.*

![Excel Transaction Analysis](assets/screenshots/excel-transaction-analysis.png)

*Transaction Analysis — transaction volume, signed flow and transaction-type patterns.*

The workbook is available at [excel/french_financial_analytics_dashboard.xlsx](excel/french_financial_analytics_dashboard.xlsx).

## Dataset and scope

The source is a synthetic French-locale banking data generator: [mbazouz/synthetic-bank-dataset](https://github.com/mbazouz/synthetic-bank-dataset). It is not production data and does not represent actual customers or the French banking market.

The validated project scope is:

| Entity | Rows |
|---|---:|
| Customers | 2,000 |
| Accounts | 6,023 |
| Cards | 3,590 |
| Loans | 814 |
| Subscriptions | 13,661 |
| Merchants | 148 |
| Transactions | 4,715,077 |

The transaction period is 28 December 2023 to 27 December 2026. Monetary values are reported in EUR. The generated records are synthetic, including realistic-looking identifiers and labels; no production customer information is used.

## Validated findings

- The account-balance snapshot is **€276.63 million** and total loan principal is **€116.71 million**. These are portfolio snapshots, not revenue or profit.
- The dataset contains **4.715 million transactions** and a signed transaction flow of **€27.06 million**. Outgoing flows are represented as negative values; transaction flow is not bank revenue.
- Card-payment transactions represent **82.9%** of card transactions in the validated KPI definition. A flagged transaction is not treated as confirmed fraud.
- Account and card ownership is 100% in every segment, so ownership gaps do not distinguish segments in this generated population.
- Loan ownership ranges from **3.21%** in SENIOR to **51.72%** in PREMIUM.
- PRIVATE and PREMIUM together account for approximately **64.68%** of the account-balance snapshot.
- PRO_PREMIUM and PRO show the highest observed transaction intensity in the segment scorecard. These are descriptive patterns, not evidence of profitability or causation.

The focused scorecard and its SQL/Python reconciliation are documented in [reports/phase9_segment_product_adoption.md](reports/phase9_segment_product_adoption.md).

## Business implications

The results support a small number of practical follow-ups:

1. Review lending coverage and loan composition by segment, especially where loan ownership differs substantially.
2. Examine transaction channels, merchant categories and account types for PRO and PRO_PREMIUM, where observed activity is highest.
3. Monitor balance concentration in PRIVATE and PREMIUM and inspect the underlying account-level distribution rather than relying only on averages.
4. Focus account and card analysis on usage and product mix, because ownership is universal across segments in this dataset.

These are analytical priorities for further investigation, not causal conclusions about customer needs.

## Methodology and tools

- **PostgreSQL and SQL** — relational storage, independent table-level aggregations, time trends and KPI definitions.
- **Python, Pandas and NumPy** — chunked validation, profiling and independent SQL/Python reconciliation.
- **Matplotlib and Seaborn** — exploratory visual analysis in five executed Jupyter notebooks.
- **Excel** — management dashboard built from compact analytical extracts rather than the full transaction fact table.
- **Power BI** — semantic model, DAX measures and seven-page interactive report.

Product and transaction facts are aggregated independently at customer grain before they are combined. This prevents one-to-many joins from inflating ownership counts, balances or activity measures.

## Project structure

```text
├── database/                 PostgreSQL database and schema scripts
├── sql/french_banking/       French SQL analyses and KPI queries
├── scripts/                  Loading, validation and dashboard helpers
├── notebooks/                Executed Python EDA notebooks
├── excel/                    Excel dashboard and Power Query examples
├── powerbi/                  Power BI PBIP report and semantic model
├── docs/                     Data model, setup and user guides
├── reports/                  Validation, KPI and business-analysis reports
├── assets/screenshots/       Selected dashboard preview images
├── requirements.txt          Python dependencies
└── .env.example              Local connection template
```

Local PostgreSQL data files, generated raw data, credentials, application caches and virtual-environment files are intentionally excluded from the public package.

## Reproduction

The project is designed to be reproduced with a local PostgreSQL instance and the documented French source generator.

1. Create a Python virtual environment and install the dependencies from [`requirements.txt`](requirements.txt).
2. Copy [`.env.example`](.env.example) to `.env` and enter local PostgreSQL credentials. Do not commit `.env`.
3. Start or connect to the project-scoped PostgreSQL instance at `127.0.0.1:5433`, database `financial_analytics`, and load the `french_banking` schema using the database scripts and setup guide in [`docs/`](docs/).
4. Acquire or generate the French synthetic source data from the upstream repository, following its documentation and license. The validated configuration used 2,000 customers, seed 4242, the French locale and the default three-year window.
5. Run the French loading and validation scripts under [`scripts/`](scripts/), then execute the SQL analyses under [`sql/french_banking/`](sql/french_banking/).
6. Open the executed notebooks to review the independent Python checks.
7. Open the Excel workbook and the Power BI PBIP project. Refresh requires access to the local PostgreSQL database; credentials are not stored in the repository.

The detailed database, SQL/EDA, Excel and Power BI guides document the local setup assumptions and validation workflow. The full multi-million-row generated dataset and local PostgreSQL cluster are not committed because they are large, machine-specific runtime assets.

## Limitations

This is a synthetic, descriptive analysis. Product ownership does not prove active use, satisfaction or unmet demand. Account balances are snapshots, not revenue, profit or customer lifetime value. Transaction flows are not bank income. The available data does not support profitability, confirmed fraud, default-rate, churn, retention or causal analysis.

The dataset does not include branches, employees, support tickets or a separate loan-payment table. Fee and rejection-fee events are retained with their documented balance behaviour and should not automatically be interpreted as successfully posted account movements.

## Source, license and attribution

The dataset generator and its generated-data terms are provided by the upstream project: [synthetic-bank-dataset](https://github.com/mbazouz/synthetic-bank-dataset). The applicable upstream terms are retained in [`docs/dataset/LICENSE`](docs/dataset/LICENSE) and [`docs/dataset/NOTICE`](docs/dataset/NOTICE). The upstream project uses the PolyForm Noncommercial License 1.0.0; commercial use requires separate licensing review.

