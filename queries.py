# queries.py
# Centralized SQL queries. Use named parameters for filtering where helpful.

# ---------- Basic selects (latest first) ----------
GET_ALL_CUSTOMERS = """
SELECT id, name, email, city, state, signup_date
FROM customers
ORDER BY
  CASE WHEN signup_date IS NULL THEN 1 ELSE 0 END,
  signup_date DESC,
  id DESC;
"""

GET_ALL_PRODUCTS = """
SELECT id, sku, name, category, price
FROM products
ORDER BY id DESC;
"""

GET_ALL_STORES = """
SELECT id, name, city, state, region
FROM stores
ORDER BY id DESC;
"""

GET_ALL_ORDER_ITEMS = """
SELECT id, order_id, product_id, quantity, unit_price
FROM order_items
ORDER BY id DESC;
"""

# ---------- Orders with optional filtering ----------
# If :customer_id IS NULL the condition is ignored; same for :store_id.
GET_ALL_ORDERS = """
SELECT id, customer_id, store_id, order_date, total_amount, status
FROM orders
WHERE (:customer_id IS NULL OR customer_id = :customer_id)
  AND (:store_id IS NULL OR store_id = :store_id)
ORDER BY
  CASE WHEN order_date IS NULL THEN 1 ELSE 0 END,
  order_date DESC,
  id DESC;
"""

# ---------- Order-items with product metadata ----------
GET_ORDER_ITEMS_WITH_PRODUCT = """
SELECT
  oi.id AS id,
  oi.order_id AS order_id,
  oi.product_id AS product_id,
  p.name AS product_name,
  oi.quantity AS quantity,
  oi.unit_price AS unit_price
FROM order_items oi
LEFT JOIN products p ON p.id = oi.product_id
ORDER BY oi.id DESC;
"""

# ---------- Small analysis helpers (optional) ----------
GET_SUMMARY_COUNTS = """
SELECT
    (SELECT COUNT(*) FROM customers) AS total_customers,
    (SELECT COUNT(*) FROM products) AS total_products,
    (SELECT COUNT(*) FROM orders) AS total_orders,
    (SELECT COUNT(*) FROM order_items) AS total_order_items;
"""

GET_TOTAL_REVENUE = "SELECT COALESCE(SUM(total_amount),0) AS total_revenue FROM orders;"
