# RetailIQ – Business Requirements

## Purpose
Build a complete BI workflow for a fictional online retailer, converting order-level data into useful sales, product and customer insights.

## Intended users
- E-commerce business owner
- Sales or operations analyst
- Category or product manager

## Core questions
1. What are total sales, completed orders and average order value?
2. How does revenue change by month?
3. Which products and categories lead or lag?
4. Which customers have the highest spend in the sample?
5. Which locations contribute the most orders and revenue?
6. What share of orders are cancelled?
7. Which payment methods are used most often?

## KPI definitions
| KPI | Definition |
|---|---|
| Gross order value | Sum of order totals for all orders |
| Completed revenue | Sum of order totals for delivered orders |
| Completed orders | Count of orders with delivered status |
| Average order value | Completed revenue divided by completed orders |
| Cancellation rate | Cancelled orders divided by all orders |
| Units sold | Sum of item quantities for delivered orders |
| Customer spend | Delivered order totals grouped by customer |

KPI definitions must be implemented consistently in SQL and Python. The dashboard must identify the status filter used.

## Functional requirements
- Generate or load related customer, product, order, item, payment and review data.
- Store core entities in a relational MySQL schema.
- Validate keys, dates, quantities, prices and relationships.
- Provide reusable SQL queries for the defined KPIs.
- Present trends and rankings in an interactive dashboard.
- Allow date, category and location filters where supported by the data.

## Non-functional requirements
- Reproducible sample data with a fixed random seed.
- No paid API or cloud service dependency.
- Clear setup instructions and environment-variable handling.
- No real personal or payment information.
- Readable code and documented assumptions.

## Dataset limitations
The data is synthetic. It is suitable for demonstrating an analytical workflow, not for claiming real market trends, customer behaviour or business outcomes.