# French Power BI validation

## Project structure

Created: `powerbi/FrenchFinancialAnalytics/FrenchFinancialAnalytics.pbip`.

The project contains a PBIP manifest, report definition, seven page definitions, twenty-one visual definitions, a French semantic-model definition, nine TMDL tables, six relationships, and embedded PostgreSQL Power Query expressions.

## Static validation

| Check | Result |
|---|---|
| PBIP/report/model JSON parsing | PASS: all JSON project files parse |
| French schema references | PASS: all partitions reference `french_banking` |
| French model binding scan | PASS: all bindings use French tables and supported fields |
| Pages | PASS: 7 definitions present |
| Visual definitions | PASS: 21 card/chart/slicer definitions present; all 21 have explicit titles |
| Slicer definitions | PASS: 3 slicers bound to the French date and customer-segment fields |

## PostgreSQL reconciliation

The model definitions use the validated French aggregates and table grains: 2,000 customers, 6,023 accounts, 814 loans, €116,705,305.54 loan principal, €276,634,967.03 account-balance snapshot, 4,715,077 transactions, €27,064,953.02 signed transaction flow, and 3,907,528 card-payment transactions. The fee event count is 251,105; 144,303 is separately documented as unchanged-posting fee rows.

## TMDL and Power BI Desktop validation

The original open failure was:

`TMDL Format Error: Parsing error type - Indentation ... Document './tables/DimDate', line 15, '    column Month Number'`.

Root cause: `Month Number` is a multiword TMDL identifier and was not quoted. The correction in `definition/tables/DimDate.tmdl` is:

```tmdl
column 'Month Number'
```

All other French TMDL files were inspected, including tables, columns, measures, partitions, relationships, and annotations. No further unquoted multiword identifiers or indentation defects were found. The semantic-model/report references were also checked and remained consistent.

After that correction, Desktop exposed a second error: `M Engine error: 'Microsoft.Data.Mashup.Preview; Token ',' expected.'` The embedded DimDate M expression contained backslash-escaped SQL quote characters (`\"`). Power Query M requires doubled quotes inside a string, so those were corrected to `\"\"` in the same TMDL file. No other French TMDL M expressions contained backslash-escaped quotes.

Live Power BI Desktop verification then passed:

| Check | Result |
|---|---|
| French PBIP opened | PASS: window title `FrenchFinancialAnalytics` |
| Report pages visible | PASS: 7 pages — Executive Overview, Customer Analytics, Account Analytics, Transaction Analytics, Card Analytics, Loan Analytics, Subscription Analytics |
| PostgreSQL source | PASS: `127.0.0.1:5433`, database `financial_analytics` |
| Import refresh | PASS: completed after approving the native-query prompts |
| Incomplete-data warning | PASS: disappeared after refresh |
| Relationship-refresh warning | PASS: disappeared after refresh |
| Loaded customers | PASS: 2,000 rows |
| Loaded accounts | PASS: 6,023 rows |
| Loaded cards | PASS: 3,590 rows |
| Loaded loans | PASS: 814 rows |
| Loaded subscriptions | PASS: 13,661 rows |
| Loaded merchants | PASS: 148 rows |
| Loaded dates | PASS: 1,096 rows |
| Loaded transactions | PASS: 4,715,077 rows |
| Populated report cards | PASS: visible values including 2K customers, €276.63M account-balance snapshot, €116.71M loan principal, 5M transaction volume, and 251K fee events |
| Executive date slicer | PASS: changing the start date changed transaction volume, fee events, chart period and first visible data point; restoring the date restored the original values |

The live refresh and report rendering have been observed in Desktop. The Executive Overview date slicer was exercised end to end. The customer-segment slicer, cross-highlighting from every categorical visual, tooltip rendering, performance under all filters, and every visual on every page were not exhaustively exercised.

## Monthly transaction-flow presentation correction

The Executive Overview and Transaction Analytics signed-flow visuals were reviewed in Desktop because their initial daily grouping produced a repetitive high-frequency appearance. The semantic model now exposes `DimDate[Year Month]`, derived from the transaction date as `YYYY-MM`, and both visuals bind their category axis to that month field. This changes presentation grain only; it does not change source rows, measures, relationships, or KPI definitions. The PBIP source files were updated on disk, but the already-open Desktop session retained an external-change prompt, so the new monthly binding was not confirmed live in the canvas during this session. A full Import refresh after this final presentation-only field addition was not repeated; the previously recorded full refresh remains valid for the unchanged source tables and measures. The remaining manual check is to apply the external changes in Desktop and confirm that the two flow visuals display monthly categories.
