"""Cleans and categorises the raw expenses, reconciles totals and writes the reports and Oracle load script."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
RULES = {"Rent":["rent"], "Groceries":["bigbasket","dmart"], "Food & Dining":["swiggy","zomato"],
 "Transport":["uber","metro"], "Utilities":["electricity","jio"], "Shopping":["amazon","myntra"],
 "Entertainment":["bookmyshow","netflix"], "Health":["pharmacy"], "Education":["udemy","course"]}

def categorise(text):
    words = str(text).lower()
    for category, keys in RULES.items():
        if any(k in words for k in keys):
            return category
    return "Uncategorised"

def parse_date(s):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        d = pd.to_datetime(s, format=fmt, errors="coerce")
        if pd.notna(d):
            return d
    return pd.NaT

def clean(raw):
    dup = raw.duplicated()
    df = raw[~dup].copy()
    df["date"] = df["txn_date"].map(parse_date)
    df["amt"] = pd.to_numeric(df["amount"], errors="coerce")
    bad = df["date"].isna() | df["amt"].isna()
    rejected = pd.concat([raw[dup].assign(reason="duplicate row"),
        df[bad].assign(reason=df[bad]["date"].isna().map({True:"invalid date", False:"invalid amount"}))[list(raw.columns)+["reason"]]])
    good = df[~bad].copy()
    good["txn_date"], good["amount"] = good["date"], good["amt"]
    good["category"] = good["description"].map(categorise)
    good["txn_type"] = good["amount"].map(lambda a: "Refund" if a < 0 else "Expense")
    return good.drop(columns=["date","amt"]), rejected

def q(s):
    return "'" + str(s).replace("'", "''") + "'"

def write_load_sql(df, budgets):
    lines = ["SET DEFINE OFF;", "DELETE FROM budget_alert;", "DELETE FROM fact_expense;", "DELETE FROM budget;",
             "DELETE FROM dim_category;"]
    cats = sorted(budgets["category"].unique())
    ids = {c: i for i, c in enumerate(cats, 1)}
    lines += [f"INSERT INTO dim_category VALUES ({i}, {q(c)});" for c, i in ids.items()]
    lines += [f"INSERT INTO fact_expense VALUES ({q(r.txn_id)}, DATE '{r.txn_date:%Y-%m-%d}', {q(r.description)}, "
              f"{ids[r.category]}, {r.amount:.2f}, {q(r.payment_mode)}, {q(r.txn_type)});" for r in df.itertuples()]
    lines += [f"INSERT INTO budget VALUES (DATE '{r.month_start}', {ids[r.category]}, {r.budget_amount});"
              for r in budgets.itertuples()]
    (ROOT / "sql" / "02_load.sql").write_text("\n".join(lines + ["COMMIT;", ""]), encoding="utf-8")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(RAW / "expenses_raw.csv", dtype=str, keep_default_na=False)
    budgets = pd.read_csv(RAW / "budgets.csv")
    df, rejected = clean(raw)
    df.to_csv(OUT / "clean_expenses.csv", index=False, date_format="%Y-%m-%d")
    rejected.to_csv(OUT / "rejected_rows.csv", index=False)

    month = df["txn_date"].dt.strftime("%Y-%m")
    rec = df.groupby(month)["amount"].sum().rename_axis("month").reset_index(name="clean_total")
    rec = pd.read_csv(RAW / "control_totals.csv").merge(rec, on="month", how="outer")
    rec["difference"] = (rec["clean_total"] - rec["source_net_total"]).round(2)
    rec.to_csv(OUT / "reconciliation.csv", index=False)

    act = df.assign(month_start=month + "-01").groupby(["month_start","category"])["amount"].sum().reset_index(name="actual")
    bva = budgets.merge(act, on=["month_start","category"], how="left").fillna({"actual":0})
    bva["variance"] = bva["budget_amount"] - bva["actual"]
    bva["status"] = bva["variance"].map(lambda v: "BREACH" if v < 0 else "OK")
    bva.to_csv(OUT / "budget_vs_actual.csv", index=False)
    write_load_sql(df, budgets)

    uncat = (df.category == "Uncategorised").sum()
    refunds = (df.txn_type == "Refund").sum()
    edges = (df.txn_date.dt.is_month_start | df.txn_date.dt.is_month_end).sum()
    matched = (rec.difference.abs() < 0.01).sum()
    (ROOT / "docs" / "data_quality_report.md").write_text(f"""# Data quality report

| Check | Result |
|---|---|
| Raw rows | {len(raw)} |
| Clean rows | {len(df)} |
| Duplicate rows removed | {(rejected.reason=='duplicate row').sum()} |
| Invalid date rows rejected | {(rejected.reason=='invalid date').sum()} |
| Invalid amount rows rejected | {(rejected.reason=='invalid amount').sum()} |
| Uncategorised (kept and labelled) | {uncat} |
| Refunds (kept as negative amounts) | {refunds} |
| Month-start / month-end rows | {edges} |
| Months reconciled with control totals | {matched} of {len(rec)} |

Rejected rows are listed in `data/processed/rejected_rows.csv`.
""", encoding="utf-8")

    total = df.amount.sum()
    cat = df.groupby("category").amount.sum().sort_values(ascending=False)
    m = df.groupby(month).amount.sum()
    breaches = bva[bva.status == "BREACH"]
    top = "\n".join(f"- {c}: INR {v:,.0f} ({v/total:.1%})" for c, v in cat.head(5).items())
    br = "\n".join(f"- {c}: {n} month(s)" for c, n in breaches.category.value_counts().items())
    (ROOT / "docs" / "insights_summary.md").write_text(f"""# Insights summary (sample data, 2025)

- Net spend for the year: INR {total:,.0f}; monthly average INR {m.mean():,.0f}.
- Highest month: {m.idxmax()} (INR {m.max():,.0f}). Lowest month: {m.idxmin()} (INR {m.min():,.0f}).
- Budget breaches: {len(breaches)} category-months.

## Top categories
{top}

## Breaches by category
{br}

The data is self-generated, so these figures show that the pipeline works. They are not real spending behaviour.
""", encoding="utf-8")

    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 5.5))
    a.pie(cat, labels=cat.index, autopct="%1.0f%%", textprops={"fontsize":8}); a.set_title("Net spend by category")
    b.plot(m.index.str[5:], m.values, marker="o", label="Actual")
    b.plot(m.index.str[5:], budgets.groupby("month_start").budget_amount.sum().values, "--", label="Budget")
    b.set_title("Monthly spend vs budget, 2025 (INR)"); b.legend()
    fig.tight_layout(); fig.savefig(ROOT / "docs" / "dashboard_preview.png", dpi=130)
    print(rec.to_string(index=False)); print("breaches:", len(breaches))

if __name__ == "__main__":
    main()
