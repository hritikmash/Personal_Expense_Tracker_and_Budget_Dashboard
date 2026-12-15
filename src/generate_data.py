"""Creates the self-generated raw expense CSV, budgets and independent control totals."""
import csv, random, calendar
from collections import defaultdict
from datetime import date
from pathlib import Path
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
random.seed(9)
# merchant, category, low, high, payments per month
ITEMS = [("House Rent","Rent",12000,12000,1),("BigBasket","Groceries",500,1800,4),("DMart","Groceries",600,2000,2),
 ("Swiggy","Food & Dining",150,650,5),("Zomato","Food & Dining",180,700,4),("Uber","Transport",90,450,5),
 ("Delhi Metro Recharge","Transport",200,500,2),("Electricity Bill","Utilities",900,2600,1),("Jio Recharge","Utilities",299,799,1),
 ("Amazon","Shopping",300,3500,2),("Myntra","Shopping",500,2500,1),("BookMyShow","Entertainment",250,900,1),
 ("Netflix","Entertainment",199,649,1),("Apollo Pharmacy","Health",150,1200,1),("Udemy Course","Education",399,1500,1),
 ("UPI transfer to Ravi","Uncategorised",100,1500,1)]
BUDGET = {"Rent":12000,"Groceries":7500,"Food & Dining":4000,"Transport":2500,"Utilities":3000,"Shopping":5000,
 "Entertainment":1500,"Health":1500,"Education":1200,"Uncategorised":1000}

def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rows, control, n = [], defaultdict(float), 0
    for m in range(1, 13):
        last = calendar.monthrange(2025, m)[1]
        month = []
        for merchant, cat, lo, hi, times in ITEMS:
            for _ in range(times):
                month.append([date(2025, m, random.randint(1, last)), merchant, cat, float(random.randint(lo, hi))])
        # boundary dates and one refund per month
        month.append([date(2025, m, 1), "Uber", "Transport", 120.0])
        month.append([date(2025, m, last), "Swiggy", "Food & Dining", 340.0])
        month.append([date(2025, m, random.randint(2, last)), "Amazon refund", "Shopping", -float(random.randint(200, 900))])
        for d, merchant, cat, amt in sorted(month):
            n += 1
            control[d.strftime("%Y-%m")] += amt
            fmt = random.choices(["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"], [8, 1, 1])[0]
            # category is left blank on purpose so that Python has to assign it
            rows.append([f"T{n:05d}", d.strftime(fmt), merchant, "", f"{amt:.2f}", random.choice(["UPI","Card","Cash","NetBanking"])])
    rows += [list(r) for r in random.sample(rows, 8)]                       # exact duplicates
    rows += [["T90001","2025-02-30","Swiggy","","250.00","UPI"],             # impossible date
             ["T90002","2025-03-10","DMart","","","Card"],                   # missing amount
             ["T90003","2025-07-05","Zomato","","abc","UPI"]]                # non-numeric amount
    def write(name, header, data):
        with open(RAW / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(header); w.writerows(data)
    write("expenses_raw.csv", ["txn_id","txn_date","description","category","amount","payment_mode"], rows)
    write("budgets.csv", ["month_start","category","budget_amount"],
          [[f"2025-{m:02d}-01", c, a] for m in range(1, 13) for c, a in BUDGET.items()])
    write("control_totals.csv", ["month","source_net_total"], [[k, f"{v:.2f}"] for k, v in sorted(control.items())])

if __name__ == "__main__":
    main()
