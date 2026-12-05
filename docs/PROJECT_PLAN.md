# RetailIQ Implementation Plan

## Phase 1 – Foundation
- [x] Define the business problem and target users
- [x] Define KPI formulas and dataset limitations
- [x] Create repository structure and dependency list
- [ ] Add reproducible sample-data generator
- [ ] Verify generated tables and relationships

## Phase 2 – SQL analytics
- Create normalized MySQL tables and constraints
- Add loading instructions
- Write KPI, time-series, product, category and customer queries
- Validate query outputs against known sample records

## Phase 3 – Python analysis
- Load and validate source tables with Pandas
- Check nulls, duplicates, key integrity and invalid values
- Calculate KPIs and exploratory summaries
- Add automated tests

## Phase 4 – Dashboard
- Build date, category and location filters
- Add sales, order, customer and product views
- Display KPI definitions and dataset caveats
- Keep the dashboard usable on a standard laptop

## Phase 5 – Final review
- Run tests and verify setup from a clean environment
- Add screenshots and example insights
- Improve documentation and portfolio description
- Review for secrets, generated files and unsupported claims