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
| 2 | MySQL schema and SQL business analysis | Files added; MySQL execution pending |
| 3 | Python validation, KPIs and analysis summaries | Implemented and CI-verified |
| 4 | Interactive BI dashboard | Implemented; automated startup smoke test passed |
| 5 | Final testing, screenshots and portfolio review | In progress |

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

## Verified CI run
GitHub Actions successfully generated the sample data, passed the data validation pipeline, created analysis reports and completed the automated test suite. The latest verified run passed **16 tests**.

[View the GitHub Actions run](https://github.com/sahanasri18/retailiq-ecommerce-business-intelligence/actions/runs/47529658926)

The dashboard also passed an automated Streamlit startup smoke test. A browser-based visual review and MySQL query execution are still pending.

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
