# Build ExpenseDashboard.pbix (Power BI Desktop)

1. **Get data > Text/CSV**: load `data/processed/clean_expenses.csv` and `data/raw/budgets.csv`. In Transform data, set `txn_date` and `month_start` to Date and the amounts to Decimal.
2. **Modeling > New table / New measure**: add everything in `measures.dax`. Mark DimDate as the date table and sort `Month` by `MonthNo`.
3. **Model view**, one-to-many, single direction:
   - DimDate[Date] -> clean_expenses[txn_date]
   - DimDate[Date] -> budgets[month_start]
   - DimCategory[category] -> clean_expenses[category]
   - DimCategory[category] -> budgets[category]
4. **Page 1, Overview**:
   - Cards: Net Spend, Total Budget, Variance, Budget Used %, Breach Count
   - Pie chart: DimCategory[category], Net Spend
   - Line chart: DimDate[Month] on the axis, Net Spend and Total Budget
   - Slicers: Month, category, payment_mode
5. **Page 2, Detail**:
   - Matrix: category by Month with Variance; conditional formatting, red below 0
   - Column chart with hierarchy Year > Month > Date for drill-down
   - Table of transactions; set it as a drill-through page on category
6. Check that the Net Spend for each month equals `data/raw/control_totals.csv`, then save as `powerbi/ExpenseDashboard.pbix`.

Payment mode filters spend but not budgets, so ignore budget figures when that slicer is used.
