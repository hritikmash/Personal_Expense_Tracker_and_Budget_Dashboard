import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from clean_expenses import clean

def run(*rows):
    cols = ["txn_id","txn_date","description","category","amount","payment_mode"]
    return clean(pd.DataFrame([list(r) for r in rows], columns=cols))

def test_uncategorised():
    good, _ = run(("T1","2025-01-05","Unknown shop","","10","UPI"))
    assert good.category.iloc[0] == "Uncategorised"

def test_refund_reduces_total():
    good, _ = run(("T1","2025-01-05","Amazon","","500","UPI"), ("T2","2025-01-06","Amazon refund","","-200","UPI"))
    assert good.amount.sum() == 300 and good.txn_type.tolist() == ["Expense","Refund"]

def test_month_end_boundary():
    good, _ = run(("T1","31/01/2025","Uber","","10","UPI"), ("T2","01-Feb-2025","Uber","","10","UPI"))
    assert good.txn_date.dt.month.tolist() == [1, 2]

def test_bad_and_duplicate_rows_rejected():
    r = ("T1","2025-02-30","Uber","","10","UPI")
    good, rejected = run(r, r)
    assert len(good) == 0 and sorted(rejected.reason) == ["duplicate row","invalid date"]
