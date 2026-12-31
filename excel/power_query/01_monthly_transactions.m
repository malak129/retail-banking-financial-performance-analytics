let
    Source = PostgreSQL.Database("127.0.0.1:5433", "financial_analytics", [CreateNavigationProperties=false]),
    SourceSchema = Source{[Schema="french_banking"]}[Data],
    Transactions = SourceSchema{[Name="transactions"]}[Data],
    Typed = Table.TransformColumnTypes(Transactions, {{"transaction_timestamp", type datetime}, {"amount", type number}, {"currency", type text}, {"transaction_type", type text}}),
    Month = Table.AddColumn(Typed, "Month", each Date.StartOfMonth(DateTime.Date([transaction_timestamp])), type date),
    Monthly = Table.Group(Month, {"Month"}, {{"Transaction count", each Table.RowCount(_), Int64.Type}, {"Signed flow", each List.Sum([amount]), type number}, {"Average amount", each List.Average([amount]), type number}})
in
    Monthly
