# Dataset

RetailIQ starts with a synthetic e-commerce dataset generated locally by src/generate_data.py.

The generator creates six related CSV tables:
- customers.csv: customer identifiers, signup dates and locations
- products.csv: product catalogue, category and unit price
- orders.csv: order date, customer, status and order total
- order_items.csv: products, quantities and item prices per order
- payments.csv: payment method and payment amount
- reviews.csv: optional customer ratings

Run from the repository root:
    python src/generate_data.py

Output is saved to data/generated/. The default random seed makes the output reproducible.

This is simulated data for portfolio demonstration and testing. It is not evidence of actual business performance.