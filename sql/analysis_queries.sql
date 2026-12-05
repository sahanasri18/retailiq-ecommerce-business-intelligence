-- RetailIQ business analysis queries
-- MySQL 8. All revenue KPIs below use Delivered orders unless noted.

USE retailiq;

-- 1. Executive KPI summary
SELECT
    COUNT(*) AS total_orders,
    SUM(order_status = 'Delivered') AS delivered_orders,
    SUM(order_status = 'Cancelled') AS cancelled_orders,
    ROUND(SUM(CASE WHEN order_status = 'Delivered' THEN order_total ELSE 0 END), 2)
        AS completed_revenue,
    ROUND(
        SUM(CASE WHEN order_status = 'Delivered' THEN order_total ELSE 0 END)
        / NULLIF(SUM(order_status = 'Delivered'), 0), 2
    ) AS average_order_value,
    ROUND(100.0 * SUM(order_status = 'Cancelled') / NULLIF(COUNT(*), 0), 2)
        AS cancellation_rate_pct
FROM orders;

-- 2. Monthly revenue and delivered order count
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS order_month,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(order_total), 2) AS revenue
FROM orders
WHERE order_status = 'Delivered'
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY order_month;

-- 3. Revenue by product category
SELECT
    p.category,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS product_revenue
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Delivered'
GROUP BY p.category
ORDER BY product_revenue DESC;

-- 4. Top 10 products by delivered revenue
SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS product_revenue
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Delivered'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY product_revenue DESC
LIMIT 10;

-- 5. Top 10 customers by delivered spend
SELECT
    c.customer_id,
    c.city,
    c.state,
    COUNT(o.order_id) AS delivered_orders,
    ROUND(SUM(o.order_total), 2) AS customer_spend
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_status = 'Delivered'
GROUP BY c.customer_id, c.city, c.state
ORDER BY customer_spend DESC
LIMIT 10;

-- 6. Sales by customer location
SELECT
    c.state,
    c.city,
    COUNT(o.order_id) AS delivered_orders,
    ROUND(SUM(o.order_total), 2) AS revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_status = 'Delivered'
GROUP BY c.state, c.city
ORDER BY revenue DESC;

-- 7. Order status breakdown
SELECT
    order_status,
    COUNT(*) AS order_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;

-- 8. Payment method usage and associated order value
SELECT
    p.payment_method,
    COUNT(*) AS payment_count,
    ROUND(SUM(p.payment_amount), 2) AS payment_value,
    ROUND(AVG(p.payment_amount), 2) AS average_payment
FROM payments p
JOIN orders o ON o.order_id = p.order_id
WHERE o.order_status = 'Delivered'
GROUP BY p.payment_method
ORDER BY payment_value DESC;

-- 9. Monthly revenue with previous month and percentage change (window function)
WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS order_month,
        SUM(order_total) AS revenue
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
),
sales_with_previous AS (
    SELECT
        order_month,
        revenue,
        LAG(revenue) OVER (ORDER BY order_month) AS previous_month_revenue
    FROM monthly_sales
)
SELECT
    order_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(previous_month_revenue, 2) AS previous_month_revenue,
    ROUND(
        100.0 * (revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0), 2
    ) AS month_over_month_change_pct
FROM sales_with_previous
ORDER BY order_month;

-- 10. Review rating summary for delivered orders
SELECT
    r.rating,
    COUNT(*) AS review_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS review_share_pct
FROM reviews r
JOIN orders o ON o.order_id = r.order_id
WHERE o.order_status = 'Delivered'
GROUP BY r.rating
ORDER BY r.rating;

-- 11. Products with high sales volume (ranked with a window function)
WITH product_sales AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        SUM(oi.quantity) AS units_sold,
        SUM(oi.line_total) AS revenue
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'Delivered'
    GROUP BY p.product_id, p.product_name, p.category
)
SELECT
    product_id,
    product_name,
    category,
    units_sold,
    ROUND(revenue, 2) AS revenue,
    DENSE_RANK() OVER (ORDER BY revenue DESC) AS revenue_rank
FROM product_sales
ORDER BY revenue_rank, product_name;
