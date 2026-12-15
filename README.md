# Personal Expense Tracker and Budget Dashboard
Project 9, Banking and finance. Python, Oracle SQL / PL/SQL, Power BI.

## Run
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/clean_expenses.py
pytest -q
```
Then in Oracle SQL Developer run `sql/01_ddl.sql` to `sql/04_views_queries.sql` in order (F5), and follow `powerbi/BUILD_GUIDE.md`.

## Layout
- `data/` raw and processed CSVs
- `src/`, `notebooks/`, `tests/` Python
- `sql/` DDL, load, PL/SQL, views and queries
- `powerbi/` DAX and build steps
- `docs/` problem statement, schema, data quality, insights, demo script

## Limitations
Data is self-generated for one user and one year. Categorisation is keyword based.

## Publish to GitHub
Create an empty repository, then:
```bash
git init && git add . && git commit -m "Expense tracker"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```
