let
    Source = PostgreSQL.Database("127.0.0.1:5433", "financial_analytics", [CreateNavigationProperties=false]),
    Schema = Source{[Schema="french_banking"]}[Data],
    Customers = Schema{[Name="customers"]}[Data],
    Accounts = Schema{[Name="accounts"]}[Data],
    Transactions = Schema{[Name="transactions"]}[Data],
    Cards = Schema{[Name="cards"]}[Data],
    CustomerTypes = Table.TransformColumnTypes(Customers, {{"customer_id", type text}, {"customer_segment", type text}, {"profile", type text}}),
    AccountAgg = Table.Group(Accounts, {"customer_id"}, {{"Account count", each Table.RowCount(_), Int64.Type}, {"Balance snapshot", each List.Sum([current_balance]), type number}}),
    TransactionAgg = Table.Group(Transactions, {"customer_id"}, {{"Transaction count", each Table.RowCount(_), Int64.Type}, {"Signed flow", each List.Sum([amount]), type number}}),
    CardAgg = Table.Group(Cards, {"customer_id"}, {{"Card count", each Table.RowCount(_), Int64.Type}}),
    JoinAccounts = Table.NestedJoin(CustomerTypes, {"customer_id"}, AccountAgg, {"customer_id"}, "Accounts", JoinKind.LeftOuter),
    ExpandAccounts = Table.ExpandTableColumn(JoinAccounts, "Accounts", {"Account count", "Balance snapshot"}, {"Account count", "Balance snapshot"}),
    JoinTransactions = Table.NestedJoin(ExpandAccounts, {"customer_id"}, TransactionAgg, {"customer_id"}, "Transactions", JoinKind.LeftOuter),
    ExpandTransactions = Table.ExpandTableColumn(JoinTransactions, "Transactions", {"Transaction count", "Signed flow"}, {"Transaction count", "Signed flow"}),
    JoinCards = Table.NestedJoin(ExpandTransactions, {"customer_id"}, CardAgg, {"customer_id"}, "Cards", JoinKind.LeftOuter),
    ExpandCards = Table.ExpandTableColumn(JoinCards, "Cards", {"Card count"}, {"Card count"}),
    NullsToZero = Table.ReplaceValue(ExpandCards, null, 0, Replacer.ReplaceValue, {"Account count", "Balance snapshot", "Transaction count", "Signed flow", "Card count"})
in
    NullsToZero
