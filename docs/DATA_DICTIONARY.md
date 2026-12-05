# RetailIQ Data Dictionary

RetailIQ uses six related CSV tables. The generator creates synthetic records only; they do not represent real customers or transactions.

## Table overview

| Table | One row represents | Primary key |
|---|---|---|
| customers | One customer | customer_id |
| products | One product | product_id |
| orders | One customer order | order_id |
| order_items | One product line within an order | order_item_id |
| payments | One payment record for an order | payment_id |
| reviews | One review associated with an order | review_id |

## Columns

### customers

| Column | Meaning |
|---|---|
| customer_id | Unique customer identifier |
| signup_date | Date the customer registered |
| city | Customer city |
| state | Customer state |
| customer_segment | Generated segment: New, Returning or Loyal |

### products

| Column | Meaning |
|---|---|
| product_id | Unique product identifier |
| product_name | Product display name |
| category | Product category |
| unit_price | Current synthetic product price |
| active | Whether the product is marked active |

### orders

| Column | Meaning |
|---|---|
| order_id | Unique order identifier |
| customer_id | Customer who placed the order |
| order_date | Date the order was placed |
| order_status | Delivered, Cancelled, Returned or Processing |
| order_total | Sum of the order's item line totals |

### order_items

| Column | Meaning |
|---|---|
| order_item_id | Unique order-line identifier |
| order_id | Parent order |
| product_id | Product included in the order |
| quantity | Number of units in the line |
| unit_price | Price per unit recorded for this order line |
| line_total | quantity multiplied by unit_price |

### payments

| Column | Meaning |
|---|---|
| payment_id | Unique payment identifier |
| order_id | Order associated with the payment |
| payment_method | UPI, card, net banking or cash on delivery |
| payment_amount | Amount recorded for the order |

### reviews

| Column | Meaning |
|---|---|
| review_id | Unique review identifier |
| order_id | Order associated with the review |
| rating | Integer rating from 1 to 5 |
| review_date | Date the review was submitted |

## KPI definitions

- **Completed revenue:** Sum of order_total for Delivered orders only.
- **Completed orders:** Count of orders with Delivered status.
- **Average order value (AOV):** Completed revenue divided by completed orders; zero when there are no completed orders.
- **Cancellation rate:** Cancelled orders divided by all orders, multiplied by 100.
- **Units sold:** Sum of item quantities belonging to Delivered orders.
- **Unique customers:** Number of distinct customers represented in the orders table.

## Data-quality rules

The analysis pipeline checks required columns, primary-key uniqueness, null primary keys, foreign-key references, non-negative monetary values, positive quantities, order-line arithmetic, order totals, one payment per order, payment amounts and review-rating range.

Returned, Cancelled and Processing orders are excluded from completed revenue and delivered units sold.
