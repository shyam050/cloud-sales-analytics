-- Cloud Sales Analytics Platform — MySQL Schema
-- Run this before loading data with scripts/load_data.py

CREATE DATABASE IF NOT EXISTS sales_analytics;
USE sales_analytics;

DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    INDEX idx_category (category)
) ENGINE=InnoDB;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    region VARCHAR(50) NOT NULL,
    city VARCHAR(100) NOT NULL,
    segment VARCHAR(50) NOT NULL,
    INDEX idx_region (region),
    INDEX idx_segment (segment)
) ENGINE=InnoDB;

CREATE TABLE sales (
    sale_id INT PRIMARY KEY,
    sale_date DATE NOT NULL,
    product_id INT NOT NULL,
    customer_id INT NOT NULL,
    quantity INT NOT NULL,
    discount_pct DECIMAL(5, 2) NOT NULL DEFAULT 0,
    revenue DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_sale_date (sale_date),
    INDEX idx_product (product_id),
    INDEX idx_customer (customer_id)
) ENGINE=InnoDB;

-- Dedicated read-only app user (used by the Flask API; principle of least privilege)
-- Run separately, replacing the password, after schema creation:
-- CREATE USER 'sales_app'@'%' IDENTIFIED BY 'CHANGE_ME';
-- GRANT SELECT, INSERT, UPDATE, DELETE ON sales_analytics.* TO 'sales_app'@'%';
-- FLUSH PRIVILEGES;
