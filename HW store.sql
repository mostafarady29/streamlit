-- 1. إنشاء قاعدة البيانات وتفعيلها
CREATE DATABASE IF NOT EXISTS hardware_store;
USE hardware_store;

-- 2. تنظيف الجداول القديمة لضمان بناء الهيكل الجديد صح
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
SET FOREIGN_KEY_CHECKS = 1;

-- 3. إنشاء جدول الأقسام (CPUs, GPUs, Accessories, etc.)
CREATE TABLE categories (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL
);

-- 4. إنشاء جدول المنتجات (المنتج مرتبط بقسمه وجواه خانة الملحقات)
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category_id INT,
    price DECIMAL(10, 2),
    stock INT,
    accessories VARCHAR(255) DEFAULT 'None',
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- 5. إنشاء جدول العملاء (بيانات العميل)
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    city VARCHAR(50) DEFAULT 'Cairo'
);

-- 6. إنشاء جدول الطلبات (الربط بين العميل والمنتج)
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    product_id INT,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    quantity INT DEFAULT 1,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- ---------------------------------------------------------
-- إدخال البيانات (Data Population)
-- ---------------------------------------------------------

-- إدخال الأقسام
INSERT INTO categories (category_id, category_name) VALUES 
(1, 'CPUs'), (2, 'GPUs'), (3, 'Storage'), (4, 'Accessories');

-- إدخال المنتجات داخل أقسامها
INSERT INTO products (product_name, category_id, price, stock, accessories) VALUES
('Intel Core i9-14900K', 1, 28500.00, 10, 'Thermal Paste included'),
('AMD Ryzen 7 7800X3D', 1, 19500.00, 15, 'AMD Case Badge'),
('NVIDIA RTX 4090 Founders', 2, 98000.00, 5, '16-pin Adapter, Support Bracket'),
('Logitech G502 Hero Mouse', 4, 2400.00, 40, 'Weights kit, USB Dongle'),
('HyperX Cloud II Headset', 4, 4100.00, 30, 'Detachable Mic, Mesh Bag'),
('Samsung 990 Pro 1TB', 3, 5400.00, 40, 'Manual, Software License');

-- إدخال عملاء تجريبيين
INSERT INTO customers (customer_name, phone, city) VALUES 
('Ahmed Ali', '01012345678', 'Alexandria'),
('Sara Mohamed', '01298765432', 'Cairo');

-- تسجيل عمليات شراء (Orders)
INSERT INTO orders (customer_id, product_id, quantity) VALUES 
(1, 3, 1), -- أحمد اشترى كارت شاشة
(2, 4, 1), -- سارة اشترت ماوس
(2, 5, 1); -- سارة اشترت سماعة

-- ---------------------------------------------------------
-- استعلامات العرض (النتائج المترابطة)
-- ---------------------------------------------------------

-- عرض كل قسم والمنتجات اللي جواه
SELECT c.category_name AS 'القسم', p.product_name AS 'المنتج', p.accessories AS 'الملحقات'
FROM categories c
JOIN products p ON c.category_id = p.category_id;

-- عرض الفواتير (العملاء ومشترياتهم)
SELECT 
    cust.customer_name AS 'العميل',
    prod.product_name AS 'اشترى منتج',
    prod.price AS 'السعر',
    ord.order_date AS 'التاريخ'
FROM orders ord
JOIN customers cust ON ord.customer_id = cust.customer_id
JOIN products prod ON ord.product_id = prod.product_id;