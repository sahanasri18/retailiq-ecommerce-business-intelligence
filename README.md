# RetailIQ – E-Commerce Business Intelligence System

RetailIQ is an end-to-end e-commerce business intelligence project. It uses SQL and Python to validate transaction data, calculate business KPIs and present interactive dashboard insights.

## Business questions
- How does revenue change over time?
- Which products and categories contribute the most sales?
- What is the average order value?
- Which cities contribute the most revenue?
- How do cancellations affect order performance?
- How many units are sold across product categories?

## Technology
- Database: MySQL 8
- Analysis: Python 3.11, Pandas and NumPy
- Dashboard: Streamlit and Plotly
- Testing: pytest and Streamlit AppTest
- Automation: GitHub Actions

The project uses reproducible synthetic data. No paid APIs or private customer data are required.

## Project phases
| Phase | Scope | Status |
|---|---|---|
| 1 | Project foundation and synthetic data generator | Implemented and CI-verified |
| 2 | MySQL schema and SQL business analysis | Implemented and MySQL 8 integration-verified |
| 3 | Python validation, KPIs and analysis summaries | Implemented and CI-verified |
| 4 | Interactive BI dashboard | Implemented; automated startup smoke test passed |
| 5 | Final testing and portfolio review | In progress; visual screenshots and final review remain |

## Quick start

```bash
pip install -r requirements.txt
python src/generate_data.py
python src/analyze_data.py
streamlit run app.py
```

The dashboard runs locally in your browser. It is designed to use a small synthetic dataset and does not require a GPU.

To run automated tests:

```bash
python -m pytest -q
```

## Database integration validation

The GitHub Actions workflow starts a MySQL 8 service, creates the schema, loads all six generated CSV tables and executes all 11 SQL analytics queries:

```bash
python scripts/validate_sql.py
```

The script expects a reachable MySQL 8 database. Configure `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD` and `MYSQL_DATABASE` if your local settings differ. GitHub Actions supplies these automatically.

## Verified CI run
The latest MySQL-enabled GitHub Actions run completed successfully. It generated the sample data, loaded it into MySQL 8, executed all 11 SQL analytics queries, validated the data, generated analysis reports and passed the automated test suite.

[View the successful MySQL 8 and test run](https://github.com/sahanasri18/retailiq-ecommerce-business-intelligence/actions/runs/47859166907)

An earlier verified run passed **16 automated tests**, including the Streamlit startup smoke test. Browser-based visual review and screenshot capture remain pending.

## Dashboard filters and insights
- Filter by order date, order status, product category and customer state.
- Review revenue trends, category performance, top products and city revenue.
- Track completed revenue, completed orders, revenue per completed order, cancellation rate and units sold.
- Review KPI definitions and data limitations inside the dashboard.

## Repository structure
```
app.py                  Streamlit dashboard
data/                   Dataset instructions and generated CSV output
docs/                   Requirements, plan, data dictionary and dashboard guide
sql/                    MySQL schema and analysis queries
scripts/                MySQL integration validation
src/                    Data generation and analysis pipeline
tests/                  Automated tests
requirements.txt        Python dependencies
```

## Data and metric definitions
Only Delivered orders count toward completed sales. Dashboard category revenue is calculated from matching order-item lines; city revenue uses full order totals for delivered orders in the filtered selection. All records are synthetic, so results are for demonstration and must not be presented as actual company performance.

## Documentation
- [Business requirements](docs/BUSINESS_REQUIREMENTS.md)
- [Implementation plan](docs/PROJECT_PLAN.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [SQL guide](sql/README.md)
- [Dashboard guide](docs/DASHBOARD_GUIDE.md)
