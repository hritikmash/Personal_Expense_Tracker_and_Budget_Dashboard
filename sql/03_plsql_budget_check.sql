SET SERVEROUTPUT ON;
CREATE OR REPLACE PROCEDURE check_budget (p_month IN DATE) AS
  v_month DATE := TRUNC(p_month, 'MM');
  v_count PLS_INTEGER := 0;
BEGIN
  DELETE FROM budget_alert WHERE month_start = v_month;   -- safe to re-run

  FOR r IN (
    SELECT b.category_id, c.category_name, b.budget_amount, NVL(SUM(f.amount), 0) AS actual
    FROM budget b
    JOIN dim_category c ON c.category_id = b.category_id
    LEFT JOIN fact_expense f
      ON f.category_id = b.category_id
     AND f.txn_date >= v_month
     AND f.txn_date <  ADD_MONTHS(v_month, 1)             -- includes the whole last day
    WHERE b.month_start = v_month
    GROUP BY b.category_id, c.category_name, b.budget_amount
    HAVING NVL(SUM(f.amount), 0) > b.budget_amount
  ) LOOP
    INSERT INTO budget_alert (month_start, category_id, budget_amount, actual_amount, over_by)
    VALUES (v_month, r.category_id, r.budget_amount, r.actual, r.actual - r.budget_amount);
    v_count := v_count + 1;
    DBMS_OUTPUT.PUT_LINE(TO_CHAR(v_month, 'YYYY-MM') || ' BREACH ' || r.category_name ||
                         ' over by ' || (r.actual - r.budget_amount));
  END LOOP;

  DBMS_OUTPUT.PUT_LINE(v_count || ' breach(es) in ' || TO_CHAR(v_month, 'YYYY-MM'));
  COMMIT;
END check_budget;
/
BEGIN
  FOR m IN (SELECT DISTINCT month_start FROM budget ORDER BY month_start) LOOP
    check_budget(m.month_start);
  END LOOP;
END;
/
