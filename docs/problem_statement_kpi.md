# Problem statement

People record payments across UPI, cards and cash but rarely see where the money goes or notice a budget overrun until the month ends. This project cleans and categorises expense records, stores them in Oracle, flags budget breaches with PL/SQL and shows monthly spend in Power BI.

## KPI definitions

| KPI | Definition |
|---|---|
| Net spend | Sum of expenses minus refunds |
| Total budget | Sum of category budgets for the selected months |
| Variance | Total budget minus net spend (negative = overspent) |
| Budget used % | Net spend / total budget |
| Breach count | Category-months where net spend exceeds budget |
| Uncategorised spend | Net spend that matched no category rule |
| MoM change % | (This month - last month) / last month |

## Acceptance criteria
- Monthly totals match the source control totals
- Budget breaches are flagged by PL/SQL
- The dashboard has a category pie chart and a trend line
