# RetailIQ Implementation Plan

## Phase 1 – Foundation
- [x] Define the business problem and target users
- [x] Define KPI formulas and dataset limitations
- [x] Create repository structure and dependency list
- [x] Add reproducible sample-data generator
- [x] Run generator and verify generated tables and relationships in CI

## Phase 2 – SQL analytics
- [x] Create normalized MySQL tables and constraints
- [x] Add CSV loading instructions
- [x] Write KPI, time-series, product, category and customer queries
- [x] Execute schema and load generated CSVs on MySQL 8 in GitHub Actions
- [x] Execute and validate all 11 SQL analysis queries against MySQL 8

## Phase 3 – Python analysis
- [x] Add Pandas CSV loading and data validation
- [x] Add null, duplicate, key-integrity and value checks
- [x] Calculate KPIs and exploratory summaries
- [x] Add automated tests
- [x] Run data generation, analysis and tests successfully in GitHub Actions

## Phase 4 – Dashboard
- [x] Build date, category and location filters
- [x] Add revenue, order, customer, city and product views
- [x] Display KPI definitions and synthetic-data caveats
- [x] Design for a standard laptop and small dataset
- [x] Verify dashboard startup with a Streamlit AppTest smoke test
- [ ] Manually review dashboard appearance in a browser and capture screenshots

## Phase 5 – Final review
- [x] Run tests and verify setup from a clean GitHub Actions environment
- [x] Execute and verify SQL against MySQL 8
- [ ] Add screenshots and example insights
- [ ] Complete final documentation and portfolio review
- [ ] Review for secrets, generated files and unsupported claims
