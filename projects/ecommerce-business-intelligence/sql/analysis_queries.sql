-- Run after loading source CSVs into ecommerce.stg_* tables.
SET search_path TO ecommerce;

-- 1. Monthly delivered order revenue (item value + freight).
SELECT DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
       COUNT(DISTINCT o.order_id) AS delivered_orders,
       ROUND(SUM(i.price + i.freight_value), 2) AS gross_order_value,
       ROUND(SUM(i.price + i.freight_value) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS average_order_value
FROM stg_orders o
JOIN stg_order_items i USING (order_id)
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY 1;

-- 2. Order status distribution.
SELECT order_status, COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_orders
FROM stg_orders
GROUP BY order_status
ORDER BY orders DESC;

-- 3. Average delivery duration and late delivery rate.
SELECT COUNT(*) AS delivered_orders,
       ROUND(AVG(EXTRACT(EPOCH FROM (order_delivered_customer_date - order_purchase_timestamp)) / 86400.0)::numeric, 2) AS avg_delivery_days,
       ROUND(100.0 * COUNT(*) FILTER (
           WHERE order_delivered_customer_date > order_estimated_delivery_date
       ) / NULLIF(COUNT(*), 0), 2) AS late_delivery_pct
FROM stg_orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL;

-- 4. Top product categories by item value.
SELECT COALESCE(p.product_category_name, 'Unknown') AS category,
       COUNT(DISTINCT i.order_id) AS orders,
       ROUND(SUM(i.price + i.freight_value), 2) AS gross_order_value
FROM stg_order_items i
LEFT JOIN stg_products p USING (product_id)
JOIN stg_orders o USING (order_id)
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY gross_order_value DESC
LIMIT 15;

-- 5. Repeat-customer rate (customer_unique_id, not customer_id).
WITH customer_orders AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count
    FROM stg_orders o
    JOIN stg_customers c USING (customer_id)
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE order_count > 1) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE order_count > 1) / NULLIF(COUNT(*), 0), 2) AS repeat_customer_pct
FROM customer_orders;

-- 6. Average order value by customer state.
WITH order_value AS (
    SELECT o.order_id, c.customer_state, SUM(i.price + i.freight_value) AS value
    FROM stg_orders o
    JOIN stg_customers c USING (customer_id)
    JOIN stg_order_items i USING (order_id)
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id, c.customer_state
)
SELECT customer_state, COUNT(*) AS orders,
       ROUND(AVG(value), 2) AS avg_order_value,
       ROUND(SUM(value), 2) AS gross_order_value
FROM order_value
GROUP BY customer_state
ORDER BY gross_order_value DESC;
