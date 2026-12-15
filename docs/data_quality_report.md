# Data quality report

| Check | Result |
|---|---|
| Raw rows | 443 |
| Clean rows | 432 |
| Duplicate rows removed | 8 |
| Invalid date rows rejected | 1 |
| Invalid amount rows rejected | 2 |
| Uncategorised (kept and labelled) | 12 |
| Refunds (kept as negative amounts) | 12 |
| Month-start / month-end rows | 56 |
| Months reconciled with control totals | 12 of 12 |

Rejected rows are listed in `data/processed/rejected_rows.csv`.
