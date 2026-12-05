# RetailIQ – E-Commerce Business Intelligence System

RetailIQ is an end-to-end business intelligence project that turns e-commerce transaction data into decision-ready insights. It demonstrates practical SQL, Python, data cleaning, KPI design and dashboard development.

## Business questions
- How are revenue and order volume changing over time?
- Which products and categories contribute the most revenue?
- What is the average order value?
- Which customers generate the most value?
- Which cities contribute the most sales?
- How do cancellations affect performance?

## Technology
- Database: MySQL 8
- Analysis: Python 3.11 and Pandas
- Visualisation: Plotly and Streamlit
- Testing: pytest

The project uses reproducible synthetic data. No paid APIs or private customer data are required.

## Project phases
| Phase | Scope | Status |
|---|---|---|
| 1 | Project foundation, data model and sample data | In progress |
| 2 | MySQL schema and SQL business analysis | Planned |
| 3 | Python data validation and exploratory analysis | Planned |
| 4 | Interactive BI dashboard | Planned |
| 5 | Tests, documentation and final review | Planned |

## Quick start
    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python src/generate_data.py

Generated CSV files are written to data/generated/.

## Repository structure
    data/                 Dataset instructions and generated CSV output
    docs/                 Business requirements and project plan
    sql/                  MySQL schema and analysis queries (Phase 2)
    src/                  Data generation and analysis code
    tests/                Automated tests
    requirements.txt      Python dependencies

## Data and privacy
The initial dataset is synthetic. It contains no real customer information. Metrics produced from it are demonstration results only and must not be presented as actual company performance.

## Current status
Phase 1 establishes the business scope, project structure and reproducible data-generation process. Later phases add the database layer, tested analysis and dashboard.