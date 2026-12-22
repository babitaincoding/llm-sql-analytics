DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS regions;

CREATE TABLE regions (
    region_id   INTEGER PRIMARY KEY,
    region_name TEXT NOT NULL
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    country     TEXT,
    region_id   INTEGER REFERENCES regions(region_id)
);

CREATE TABLE products (
    product_id   TEXT PRIMARY KEY,
    product_name TEXT
);

CREATE TABLE orders (
    order_id     TEXT PRIMARY KEY,
    customer_id  INTEGER REFERENCES customers(customer_id),
    country      TEXT,
    region_id    INTEGER REFERENCES regions(region_id),
    order_date   TEXT,
    is_cancelled INTEGER
);

CREATE TABLE order_items (
    item_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id   TEXT REFERENCES orders(order_id),
    product_id TEXT REFERENCES products(product_id),
    quantity   INTEGER,
    unit_price REAL
);