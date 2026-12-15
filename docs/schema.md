# Star schema

```mermaid
erDiagram
    DIM_CATEGORY ||--o{ FACT_EXPENSE : classifies
    DIM_CATEGORY ||--o{ BUDGET : has
    DIM_CATEGORY ||--o{ BUDGET_ALERT : raises
    DIM_CATEGORY { number category_id PK
        string category_name }
    FACT_EXPENSE { string txn_id PK
        date txn_date
        string description
        number category_id FK
        number amount
        string payment_mode
        string txn_type }
    BUDGET { date month_start PK
        number category_id PK
        number budget_amount }
    BUDGET_ALERT { date month_start PK
        number category_id PK
        number budget_amount
        number actual_amount
        number over_by
        date flagged_on }
```

In Power BI, DimDate is added as a second dimension.
