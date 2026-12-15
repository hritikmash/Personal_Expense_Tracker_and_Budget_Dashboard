-- Oracle 12c+. Run once, in order: 01, 02, 03, 04.
CREATE TABLE dim_category (
  category_id   NUMBER PRIMARY KEY,
  category_name VARCHAR2(40) NOT NULL UNIQUE
);
CREATE TABLE fact_expense (
  txn_id       VARCHAR2(10) PRIMARY KEY,
  txn_date     DATE NOT NULL,
  description  VARCHAR2(100),
  category_id  NUMBER NOT NULL REFERENCES dim_category,
  amount       NUMBER(12,2) NOT NULL,
  payment_mode VARCHAR2(20),
  txn_type     VARCHAR2(10) CHECK (txn_type IN ('Expense','Refund'))
);
CREATE TABLE budget (
  month_start   DATE,
  category_id   NUMBER REFERENCES dim_category,
  budget_amount NUMBER(12,2) NOT NULL CHECK (budget_amount >= 0),
  PRIMARY KEY (month_start, category_id)
);
CREATE TABLE budget_alert (
  month_start   DATE,
  category_id   NUMBER REFERENCES dim_category,
  budget_amount NUMBER(12,2),
  actual_amount NUMBER(12,2),
  over_by       NUMBER(12,2),
  flagged_on    DATE DEFAULT SYSDATE,
  PRIMARY KEY (month_start, category_id)
);
CREATE INDEX ix_expense_date ON fact_expense (txn_date);
