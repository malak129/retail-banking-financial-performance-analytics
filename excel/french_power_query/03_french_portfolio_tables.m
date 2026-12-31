let
    Source = PostgreSQL.Database("127.0.0.1:5433", "financial_analytics", [CreateNavigationProperties=false]),
    Schema = Source{[Schema="french_banking"]}[Data],
    Loans = Schema{[Name="loans"]}[Data],
    Subscriptions = Schema{[Name="subscriptions"]}[Data],
    LoanTypes = Table.TransformColumnTypes(Loans, {{"principal", type number}, {"outstanding_balance", type number}, {"annual_rate", type number}, {"status", type text}}),
    LoanPortfolio = Table.Group(LoanTypes, {"loan_type", "status"}, {{"Loans", each Table.RowCount(_), Int64.Type}, {"Principal", each List.Sum([principal]), type number}, {"Outstanding balance snapshot", each List.Sum([outstanding_balance]), type number}}),
    SubscriptionTypes = Table.TransformColumnTypes(Subscriptions, {{"amount", type number}, {"category", type text}, {"status", type text}}),
    SubscriptionPortfolio = Table.Group(SubscriptionTypes, {"category", "status"}, {{"Subscriptions", each Table.RowCount(_), Int64.Type}, {"Recurring amount", each List.Sum([amount]), type number}})
in
    [LoanPortfolio=LoanPortfolio, SubscriptionPortfolio=SubscriptionPortfolio]
