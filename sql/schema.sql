-- RetailIQ MySQL 8 schema
-- Synthetic portfolio dataset only. Run this file in MySQL 8.

CREATE DATABASE IF NOT EXISTS retailiq
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE retailiq;

CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(10) PRIMARY KEY,
    signup_date DATE NOT NULL,
    city VARCHAR(80) NOT NULL,
    state VARCHAR(80) NOT NULL,
    customer_segment VARCHAR(20) NOT NULL,
    CONSTRAINT chk_customer_segment
        CHECK (customer_segment IN ('New', 'Returning', 'Loyal')),
    INDEX idx_customers_location (state, city),
    INDEX idx_customers_segment (customer_segment)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(10) PRIMARY KEY,
    product_name VARCHAR(120) NOT NULL,
    category VARCHAR(60) NOT NULL,
    unit_price DECIMAL(12, 2) NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_product_price CHECK (unit_price >= 0),
    INDEX idx_products_category (category),
    INDEX idx_products_name (product_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(12) PRIMARY KEY,
    customer_id VARCHAR(10) NOT NULL,
    order_date DATE NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    order_total DECIMAL(14, 2) NOT NULL,
    CONSTRAINT chk_order_status
        CHECK (order_status IN ('Delivered', 'Cancelled', 'Returned', 'Processing')),
    CONSTRAINT chk_order_total CHECK (order_total >= 0),
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_orders_date_status (order_date, order_status),
    INDEX idx_orders_customer (customer_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS order_items (
    order_item_id VARCHAR(12) PRIMARY KEY,
    order_id VARCHAR(12) NOT NULL,
    product_id VARCHAR(10) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12, 2) NOT NULL,
    line_total DECIMAL(14, 2) NOT NULL,
    CONSTRAINT chk_item_quantity CHECK (quantity > 0),
    CONSTRAINT chk_item_unit_price CHECK (unit_price >= 0),
    CONSTRAINT chk_item_line_total CHECK (line_total >= 0),
    CONSTRAINT fk_items_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_items_product
        FOREIGN KEY (product_id) REFERENCES products(product_id),
    INDEX idx_items_product (product_id),
    INDEX idx_items_order_product (order_id, product_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS payments (
    payment_id VARCHAR(12) PRIMARY KEY,
    order_id VARCHAR(12) NOT NULL UNIQUE,
    payment_method VARCHAR(40) NOT NULL,
    payment_amount DECIMAL(14, 2) NOT NULL,
    CONSTRAINT chk_payment_amount CHECK (payment_amount >= 0),
    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
    INDEX idx_payments_method (payment_method)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS reviews (
    review_id VARCHAR(12) PRIMARY KEY,
    order_id VARCHAR(12) NOT NULL UNIQUE,
    rating TINYINT NOT NULL,
    review_date DATE NOT NULL,
    CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT fk_reviews_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
    INDEX idx_reviews_rating_date (rating, review_date)
) ENGINE=InnoDB;
