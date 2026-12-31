# Power BI data model

The Power BI model is specified in `powerbi/model/data_model.md` and `powerbi/model/relationships.csv`. It uses a star schema with three fact tables and five dimensions plus a shared date table. All relationships are one-to-many and single-direction.

The model deliberately avoids direct fact-to-fact joins and avoids relating cards to accounts because that would create an alternate filter path through customers. Branch scorecards must aggregate each fact table independently before combining results.
