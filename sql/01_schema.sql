-- Retail sales star schema (SQLite)
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS stores;

CREATE TABLE stores (
    store_id    INTEGER PRIMARY KEY,
    store_name  TEXT NOT NULL,
    city        TEXT NOT NULL,
    opened_on   DATE
);

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    unit_price   REAL NOT NULL,
    unit_cost    REAL NOT NULL
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    gender      TEXT,
    age_group   TEXT,
    signup_date DATE
);

CREATE TABLE orders (
    order_id       INTEGER PRIMARY KEY,
    order_date     DATE NOT NULL,
    customer_id    INTEGER REFERENCES customers(customer_id),
    store_id       INTEGER REFERENCES stores(store_id),
    payment_method TEXT
);

CREATE TABLE order_items (
    order_id   INTEGER REFERENCES orders(order_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity   INTEGER NOT NULL,
    discount   REAL DEFAULT 0
);

CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_items_order ON order_items(order_id);

-- Reusable fact view: one row per order line with revenue and profit
DROP VIEW IF EXISTS v_sales;
CREATE VIEW v_sales AS
SELECT
    o.order_id,
    o.order_date,
    strftime('%Y-%m', o.order_date)                         AS year_month,
    o.customer_id,
    s.store_name,
    s.city,
    p.product_name,
    p.category,
    oi.quantity,
    ROUND(oi.quantity * p.unit_price * (1 - oi.discount), 2) AS revenue,
    ROUND(oi.quantity * (p.unit_price * (1 - oi.discount) - p.unit_cost), 2) AS profit
FROM order_items oi
JOIN orders   o ON o.order_id   = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN stores   s ON s.store_id   = o.store_id;
