# RetailIQ Implementation Plan

## Phase 1 – Foundation
- [x] Define the business problem and target users
- [x] Define KPI formulas and dataset limitations
- [x] Create repository structure and dependency list
- [x] Add reproducible sample-data generator
- [ ] Run generator and verify generated tables and relationships

## Phase 2 – SQL analytics
- [x] Create normalized MySQL tables and constraints
- [x] Add CSV loading instructions
- [x] Write KPI, time-series, product, category and customer queries
- [ ] Execute schema and queries on MySQL 8 and validate outputs

## Phase 3 – Python analysis
- [x] Add Pandas CSV loading and data validation
- [x] Add null, duplicate, key-integrity and value checks
- [x] Calculate KPIs and exploratory summaries
- [x] Add automated tests
- [ ] Run tests and verify generated reports

## Phase 4 – Dashboard
- [x] Build date, category and location filters
- [x] Add revenue, order, customer, city and product views
- [x] Display KPI definitions and synthetic-data caveats
- [x] Design for a standard laptop and small dataset
- [ ] Run the dashboard and verify all filters and charts

## Phase 5 – Final review
- [ ] Run tests and verify setup from a clean environment
- [ ] Add screenshots and example insights
- [ ] Improve documentation and portfolio description
- [ ] Review for secrets, generated files and unsupported claims
