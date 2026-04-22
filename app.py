import streamlit as st
import pandas as pd
import sqlite3
import os

# --- Database Setup ---
DB_NAME = "hardware_store.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Check if tables exist
    cursor.execute("SELECT count(name) FROM sqlite_master WHERE type='table' AND name='categories'")
    if cursor.fetchone()[0] == 0:
        st.info("Initializing database with data from HW store.sql equivalent...")
        # Create categories
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                category_id INTEGER PRIMARY KEY,
                category_name TEXT NOT NULL
            )
        ''')
        # Create products
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category_id INTEGER,
                price REAL,
                stock INTEGER,
                accessories TEXT DEFAULT 'None',
                FOREIGN KEY (category_id) REFERENCES categories(category_id)
            )
        ''')
        # Create customers
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT,
                city TEXT DEFAULT 'Cairo'
            )
        ''')
        # Create orders
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                product_id INTEGER,
                order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                quantity INTEGER DEFAULT 1,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        ''')
        
        # Insert initial data
        cursor.executemany("INSERT INTO categories (category_id, category_name) VALUES (?, ?)", [
            (1, 'CPUs'), (2, 'GPUs'), (3, 'Storage'), (4, 'Accessories')
        ])
        
        cursor.executemany("INSERT INTO products (product_name, category_id, price, stock, accessories) VALUES (?, ?, ?, ?, ?)", [
            ('Intel Core i9-14900K', 1, 28500.00, 10, 'Thermal Paste included'),
            ('AMD Ryzen 7 7800X3D', 1, 19500.00, 15, 'AMD Case Badge'),
            ('NVIDIA RTX 4090 Founders', 2, 98000.00, 5, '16-pin Adapter, Support Bracket'),
            ('Logitech G502 Hero Mouse', 4, 2400.00, 40, 'Weights kit, USB Dongle'),
            ('HyperX Cloud II Headset', 4, 4100.00, 30, 'Detachable Mic, Mesh Bag'),
            ('Samsung 990 Pro 1TB', 3, 5400.00, 40, 'Manual, Software License')
        ])
        
        cursor.executemany("INSERT INTO customers (customer_name, phone, city) VALUES (?, ?, ?)", [
            ('Ahmed Ali', '01012345678', 'Alexandria'),
            ('Sara Mohamed', '01298765432', 'Cairo')
        ])
        
        cursor.executemany("INSERT INTO orders (customer_id, product_id, quantity) VALUES (?, ?, ?)", [
            (1, 3, 1),
            (2, 4, 1),
            (2, 5, 1)
        ])
        
        conn.commit()
    conn.close()

def execute_query(query, params=()):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def execute_modify(query, params=()):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    conn.close()

# --- Streamlit UI ---
st.set_page_config(page_title="Hardware Store Dashboard", layout="wide", page_icon="💻")

init_db()

st.title("💻 Hardware Store Management System")
st.markdown("واجهة تحكم لمعرض الهاردوير بناءً على ملف `HW store.sql`")

tabs = st.tabs(["📊 Dashboard / نظرة عامة", "📦 Products / المنتجات", "👥 Customers / العملاء", "🛒 Orders / الطلبات"])

# 1. Dashboard Tab
with tabs[0]:
    st.header("نظرة عامة على البيانات")
    
    col1, col2, col3 = st.columns(3)
    
    total_products = execute_query("SELECT COUNT(*) as count FROM products").iloc[0]['count']
    total_customers = execute_query("SELECT COUNT(*) as count FROM customers").iloc[0]['count']
    total_orders = execute_query("SELECT COUNT(*) as count FROM orders").iloc[0]['count']
    
    col1.metric("عدد المنتجات", total_products)
    col2.metric("عدد العملاء", total_customers)
    col3.metric("إجمالي الطلبات", total_orders)
    
    st.subheader("المنتجات حسب كل قسم")
    cat_prod = execute_query('''
        SELECT c.category_name AS 'القسم', p.product_name AS 'المنتج', p.accessories AS 'الملحقات', p.price AS 'السعر', p.stock AS 'المخزون'
        FROM categories c
        JOIN products p ON c.category_id = p.category_id;
    ''')
    st.dataframe(cat_prod, use_container_width=True)
    
    st.subheader("سجل الفواتير (آخر الطلبات)")
    orders_view = execute_query('''
        SELECT 
            ord.order_id AS 'رقم الطلب',
            cust.customer_name AS 'العميل',
            prod.product_name AS 'اشترى منتج',
            prod.price AS 'السعر للقطعة',
            ord.quantity AS 'الكمية',
            (prod.price * ord.quantity) AS 'الإجمالي',
            ord.order_date AS 'التاريخ'
        FROM orders ord
        JOIN customers cust ON ord.customer_id = cust.customer_id
        JOIN products prod ON ord.product_id = prod.product_id
        ORDER BY ord.order_date DESC;
    ''')
    st.dataframe(orders_view, use_container_width=True)

# 2. Products Tab
with tabs[1]:
    st.header("إدارة المنتجات")
    products_df = execute_query('''
        SELECT p.product_id, p.product_name, c.category_name, p.price, p.stock, p.accessories 
        FROM products p JOIN categories c ON p.category_id = c.category_id
    ''')
    st.dataframe(products_df, use_container_width=True)
    
    with st.expander("إضافة منتج جديد"):
        categories = execute_query("SELECT * FROM categories")
        cat_dict = dict(zip(categories['category_name'], categories['category_id']))
        
        with st.form("add_product_form"):
            p_name = st.text_input("اسم المنتج")
            p_cat = st.selectbox("القسم", options=list(cat_dict.keys()))
            p_price = st.number_input("السعر", min_value=0.0, format="%.2f")
            p_stock = st.number_input("الكمية (المخزون)", min_value=0, step=1)
            p_acc = st.text_input("الملحقات", value="None")
            
            p_submit = st.form_submit_button("إضافة المنتج")
            if p_submit and p_name:
                execute_modify(
                    "INSERT INTO products (product_name, category_id, price, stock, accessories) VALUES (?, ?, ?, ?, ?)",
                    (p_name, cat_dict[p_cat], p_price, p_stock, p_acc)
                )
                st.success("تم إضافة المنتج بنجاح!")
                st.rerun()

# 3. Customers Tab
with tabs[2]:
    st.header("إدارة العملاء")
    customers_df = execute_query("SELECT * FROM customers")
    st.dataframe(customers_df, use_container_width=True)
    
    with st.expander("إضافة عميل جديد"):
        with st.form("add_customer_form"):
            c_name = st.text_input("اسم العميل")
            c_phone = st.text_input("رقم الهاتف")
            c_city = st.text_input("المدينة", value="Cairo")
            
            c_submit = st.form_submit_button("إضافة العميل")
            if c_submit and c_name:
                execute_modify(
                    "INSERT INTO customers (customer_name, phone, city) VALUES (?, ?, ?)",
                    (c_name, c_phone, c_city)
                )
                st.success("تم إضافة العميل بنجاح!")
                st.rerun()

# 4. Orders Tab
with tabs[3]:
    st.header("تسجيل طلب جديد")
    
    customers_list = execute_query("SELECT customer_id, customer_name FROM customers")
    cust_dict = dict(zip(customers_list['customer_name'], customers_list['customer_id']))
    
    products_list = execute_query("SELECT product_id, product_name, price, stock FROM products WHERE stock > 0")
    prod_dict = dict(zip(products_list['product_name'], products_list['product_id']))
    
    if not prod_dict:
        st.warning("لا يوجد منتجات متاحة في المخزون!")
    else:
        with st.form("add_order_form"):
            o_cust = st.selectbox("العميل", options=list(cust_dict.keys()))
            o_prod = st.selectbox("المنتج", options=list(prod_dict.keys()))
            o_qty = st.number_input("الكمية", min_value=1, step=1)
            
            o_submit = st.form_submit_button("تسجيل الطلب")
            if o_submit:
                # Check stock details
                stock_data = execute_query("SELECT stock FROM products WHERE product_id=?", (prod_dict[o_prod],))
                current_stock = stock_data.iloc[0]['stock']
                
                if o_qty > current_stock:
                    st.error(f"الكمية المطلوبة أكبر من المخزون المتاح ({current_stock} فقط متاح)")
                else:
                    # Insert order
                    execute_modify(
                        "INSERT INTO orders (customer_id, product_id, quantity) VALUES (?, ?, ?)",
                        (cust_dict[o_cust], prod_dict[o_prod], o_qty)
                    )
                    # Update stock
                    execute_modify(
                        "UPDATE products SET stock = stock - ? WHERE product_id = ?",
                        (o_qty, prod_dict[o_prod])
                    )
                    st.success("تم تسجيل الطلب بنجاح وتحديث المخزون!")
                    st.rerun()
