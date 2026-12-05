# SQL layer – Phase 2

RetailIQ uses MySQL 8 with six related tables.

## Create the database

Run schema.sql in MySQL Workbench or the MySQL command line:

    mysql -u your_user -p < sql/schema.sql

The schema creates the retailiq database and its tables:
- customers
- products
- orders
- order_items
- payments
- reviews

Primary keys, foreign keys, indexes and basic CHECK constraints protect data quality.

## Load the generated CSV data

First generate the files using the Python instructions in the root README. Then import the CSV files in this order so referenced records already exist:

1. customers.csv
2. products.csv
3. orders.csv
4. order_items.csv
5. payments.csv
6. reviews.csv

In MySQL Workbench, use **Table Data Import Wizard** for each CSV and select the matching existing table. Confirm column order and types before importing. Do not create duplicate tables through the wizard.

For command-line imports, MySQL must allow LOCAL INFILE and the client must enable it. The exact file path depends on where you cloned the repository. Avoid enabling server-wide file import settings just for this project.

## Run the analysis

Open analysis_queries.sql in MySQL Workbench and execute the statements. It includes:
- Executive KPIs and cancellation rate
- Monthly revenue
- Category and product performance
- Customer and location rankings
- Order status and payment breakdowns
- Month-over-month revenue change using LAG()
- Product ranking using DENSE_RANK()

## KPI rule

Revenue, average order value, units sold, customer spend and payment analysis filter to Delivered orders. Cancellation rate uses cancelled orders divided by all orders. The dashboard and Python analysis must use the same definitions.

## Important limitation

The dataset is synthetic and intended for learning and portfolio demonstration. Do not describe its outputs as actual company results.
